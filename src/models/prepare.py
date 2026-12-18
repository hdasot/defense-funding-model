"""Build a development-only extract. No test labels enter the runner."""
from ..features.macro_pipeline import PLAN, DEST, CONFIG, CFG, ROOT, digest, pq, json, Path
from ..features.pipeline import ALLOW
from ..company import POS, NEG, deadline
from ..verify_company import require
from datetime import date

OUT=Path('artifacts/4a')


def folds(rows):
    result={}
    for year,n,m in [(2016,3091,1060),(2017,4081,1117),(2018,4825,1118),(0,4081,2235)]:
        t=date(year or 2017,1,1)
        tr=[i for i,r in enumerate(rows) if deadline(r['origin'],30)<t]
        va=[i for i,r in enumerate(rows) if t<=r['origin']<date(year+1 if year else 2019,1,1)]
        require((len(tr),len(va))==(n,m),'fold drift')
        result[str(year)]=[tr,va]
    return result


def prepare():
    OUT.mkdir(parents=True,exist_ok=True)
    stats=json.loads((ROOT/'summary.json').read_text())
    a=json.loads((DEST/'feature_manifest.json').read_text())
    bpath=sorted((DEST.parents[1]/'3b.1'/CFG['snapshot']).glob('*/manifest.json'))[-1]
    b=json.loads(bpath.read_text())
    require(a['config']==CONFIG and a['allowlist']==ALLOW and b['plan']==PLAN,'version drift')
    for folder,entries,key in [(ROOT,stats['tables'],'sha'),(DEST,a['files'],'sha256'),(bpath.parent,b['files'],'sha')]:
        for name,v in entries.items():
            require(digest(folder/(name+'.parquet'))==v[key],name)
    def read(k,folder=ROOT):
        return pq.read_table(folder/(k+'.parquet'))
    keys=read('keys',DEST).to_pylist()
    ids=read('company_identifiers').to_pylist()
    obs=read('company_observations').to_pylist()
    elig=read('modeling_eligibility').to_pylist()
    split=read('temporal_splits').to_pylist()
    join=read('join_keys',bpath.parent).to_pylist()
    require(sum(e['research'] and s['partition']=='test' for e,s in zip(elig,split))==1795,'reserved')
    ix=[i for i,k in enumerate(keys) if elig[i]['research'] and date(2011,1,1)<=k['origin']<date(2019,1,1)]
    rows=[]
    for i in ix:
        t=keys[i]['origin']
        require(all(x[i]['id']==i for x in (keys,ids,obs,elig,split,join)) and
                obs[i]['origin']==t and split[i]['partition']!='test' and
                split[i]['ready']==deadline(t,30),'alignment')
        rows.append(dict(id=i,origin=t,firm=ids[i]['firm'],branch=obs[i]['branch']))
    blocks=folds(rows)
    used=sorted(set(j for pair in blocks.values() for group in pair for j in group))
    rows=[rows[i] for i in used]
    ix=[ix[i] for i in used]
    blocks=folds(rows)
    for part,group in zip(('train','validation'),blocks['0']):
        require(all(split[ix[i]]['partition']==part for i in group),'partition')
    y=pq.read_table(ROOT/'company_outcomes.parquet',columns=['id','state','mature'],
                    filters=[('horizon','=',24),('id','in',ix)]).to_pylist()
    require(len(y)==len(ix) and all(v['mature'] and v['state'] in (POS,NEG) for v in y),'target')
    outcomes={v['id']:int(v['state']==POS) for v in y}
    for r in rows:
        r['y']=outcomes[r['id']]
    base=CONFIG['baseline']
    extra='i_n usd usd_12 mean_usd decay_ii_12 decay_usd_12 gap_median sd_usd inactive_q_share active_fy'.split()
    real=['real_usd','real_usd_12','real_mean','real_decay_12']
    macro=PLAN['compact']
    require(set(base+extra)<=set(sum(ALLOW.values(),[])) and set(real)<=set(PLAN['F7D'])
            and set(macro)<=set(PLAN['F7A']+PLAN['F7B']),'predictors')
    for slow in (0,1):
        indices=[join[i]['month_index'] for i in ix]
        national=read('national_'+str(slow),bpath.parent).select(macro).take(indices).to_pylist()
        require(read('dates_'+str(slow),bpath.parent).take(indices)['cutoff'].to_pylist()==[r['origin'] for r in rows],'calendar')
        for lag in ([0] if slow else CONFIG['delays']):
            meta=read(f'metadata_{lag}m',DEST).take(ix).to_pylist()
            x=read(f'retrospective_features_{lag}m',DEST).select(base+extra).take(ix).to_pylist()
            z=read(f'real_{lag}m_{slow}',bpath.parent).select(real).take(ix).to_pylist()
            for j,r in enumerate(rows):
                require(meta[j]['id']==r['id'],'delay')
                r['slow' if slow else str(lag)]=dict(cohort=meta[j]['visible_cohort'],**x[j],**z[j],**national[j])
    info=dict(rows=rows,blocks=blocks,base=base,extra=extra,real=real,macro=macro,
              hashes=[digest(f) for f in (ROOT/'summary.json',DEST/'feature_manifest.json',bpath)])
    (OUT/'dev.json').write_text(json.dumps(info,default=str,allow_nan=False))
    print(len(rows),[(k,len(t),len(v)) for k,(t,v) in blocks.items()])


if __name__=='__main__':
    prepare()

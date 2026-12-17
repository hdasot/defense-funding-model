"""Build versioned, label-free macro panels from local FRED exports."""
import json
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from argparse import ArgumentParser
import shutil
import pyarrow as pa
import pyarrow.parquet as pq
from .economy import CPI, SPEC, RELEASE, Calendar, available, adjusted, ingest, eom
from .pipeline import DEST, ROOT, CONFIG, CFG, SOURCE, digest, input_tables, peak, read_source
from .validation import correlations, profile, pc

RAW=Path('data/external/phase_3b')
PLAN=json.loads(Path('configs/macro.json').read_text())


def align(keys,meta,split,elig):
    if not len(keys)==len(meta)==len(split)==len(elig):
        raise ValueError('row mismatch')
    for i,(k,m,s,e) in enumerate(zip(keys,meta,split,elig)):
        if not i==k['id']==m['id']==s['id']==e['id']:
            raise ValueError('ordinal mismatch')
    return [i for i,s in enumerate(split) if s['partition'] in ('train','validation') and elig[i]['research']]


def describe(table,group):
    rows=[]
    for name in table.column_names:
        x=table[name]
        rec=profile(name,x.to_pylist(),group,0)
        rec.update(sd=pc.stddev(x,ddof=1).as_py(),avg=pc.mean(x).as_py())
        rows.append(rec)
    return rows


def run(folder):
    start=perf_counter()
    stamp=datetime.now(timezone.utc)
    sources={}
    values={}
    audit=[]
    for name in SPEC:
        file=folder/(name+'.csv')
        sha=digest(file)
        raw=RAW/'vintages'/sha/file.name
        raw.parent.mkdir(exist_ok=True,parents=True)
        if not raw.exists():
            shutil.copyfile(file,raw)
        if digest(raw)!=sha:
            raise ValueError('source mismatch')
        data=values[name]=ingest(raw,name)
        sources[name]=dict(hash=sha,rows=len(data),first=min(data),last=max(data),
                           missing=sum(v is None for v in data.values()))
        for d,v in data.items():
            pub=RELEASE.get(eom(d)) if name==CPI else None
            audit.append(dict(series=name,observation=d,period_end=eom(d) if name==CPI else d,
                              value=v,missing=v is None,units='1982-84=100' if name==CPI else 'percent',
                              publication=pub,available=available(name,d),slow=available(name,d,True),
                              evidence='BLS archive' if pub else 'lag assumption',
                              vintage=sha,ingested=stamp,revision='unknown latest export',proxy=True))
    out=DEST.parents[1]/PLAN['version']/CFG['snapshot']/stamp.strftime('%Y%m%dT%H%M%S%f')
    out.mkdir(parents=True)
    files={}
    def save(name,table):
        f=out/(name+'.parquet')
        pq.write_table(table,f,compression='zstd')
        if not pq.read_table(f).equals(table):
            raise ValueError(name)
        files[name]=dict(rows=len(table),bytes=f.stat().st_size,sha=digest(f))
    save('economic_calendar',pa.Table.from_pylist(audit))
    timing={'ingest':perf_counter()-start}
    begin=perf_counter()
    manifest=json.loads((DEST/'feature_manifest.json').read_text())
    for k,v in manifest['files'].items():
        if digest(DEST/(k+'.parquet'))!=v['sha256']:
            raise ValueError(k)
    keys=pq.read_table(DEST/'keys.parquet').to_pylist()
    times=sorted({k['origin'] for k in keys})
    positions={t:i for i,t in enumerate(times)}
    ix=[positions[k['origin']] for k in keys]
    panels=[]
    for slow in (False,True):
        cal=Calendar(values[CPI],values['DFF'],slow)
        rows,flags=zip(*(cal.features(t) for t in times))
        if list(rows[0])!=sum([PLAN[k] for k in ('F7A','F7B','F7C')],[]):
            raise ValueError('macro schema')
        panel=pa.Table.from_pylist(rows)
        save('national_'+str(int(slow)),panel)
        save('dates_'+str(int(slow)),pa.Table.from_pylist(flags))
        panels.append((cal,panel,flags))
    timing['monthly']=perf_counter()-begin
    begin=perf_counter()
    triggers=list(input_tables())
    if [(k['id'],k['origin']) for k in keys]!=[(i,t) for i,u,t,b,n in triggers]:
        raise ValueError('trigger alignment')
    if len(set((u,t) for i,u,t,b,n in triggers))!=len(keys):
        raise ValueError('duplicate company month')
    split=pq.read_table(ROOT/'temporal_splits.parquet').to_pylist()
    elig=pq.read_table(ROOT/'modeling_eligibility.parquet').to_pylist()
    save('join_keys',pa.table(dict(id=range(len(keys)),month_index=ix)))
    timing['join']=perf_counter()-begin
    begin=perf_counter()
    source=Path(SOURCE['raw'])/(CFG['snapshot']+'.csv')
    if digest(source)!=CFG['snapshot']:
        raise ValueError('award snapshot changed')
    events,_,conflicts,_=read_source(source)
    timing['index']=perf_counter()-begin
    real={}
    timing['real']=0
    for delay,slow in [(d,0) for d in CONFIG['delays']]+[(0,1)]:
        begin=perf_counter()
        meta=pq.read_table(DEST/f'metadata_{delay}m.parquet').to_pylist()
        dev=align(keys,meta,split,elig)
        cal,panel,flags=panels[slow]
        records=[]
        for i,u,t,b,n in triggers:
            cut=meta[i]['history_through']
            if cut!=eom(t,-1-delay):
                raise ValueError('wrong delay')
            records.append(adjusted(events.get(u,[]),t,cut,cal,flags[ix[i]]['cpi_period'],
                                    u in conflicts and conflicts[u]<=cut))
        label=f'{delay}m_{slow}'
        table=pa.Table.from_pylist(records)
        if table.column_names!=PLAN['F7D']:
            raise ValueError('funding schema')
        save('real_'+label,table)
        real[label]=table.take(dev)
        timing['real']+=perf_counter()-begin
    timing['generation']=perf_counter()-start
    months=sorted(set(ix[i] for i in dev))
    nominal=pq.read_table(DEST/'retrospective_features_0m.parquet',
                          columns=['month_sin','month_cos','trend_month']+PLAN['nominal']).take(dev)
    nat=[p.take([ix[i] for i in dev]) for _,p,_ in panels]
    broad=pa.table({k:t[k] for t in (nat[0],real['0m_0'],nominal) for k in t.column_names})
    quality=describe(broad,'development')
    pairs={'company':correlations(broad)}
    for j,(_,p,_) in enumerate(panels):
        unique=p.take(months)
        for k in nominal.column_names[:3]:
            unique=unique.append_column(k,nominal[k].take([ix_dev for ix_dev in
                [next(h for h,i in enumerate(dev) if ix[i]==m) for m in months]]))
        quality+=describe(unique,'months_'+str(j))
        pairs[str(j)]=correlations(unique)
    quality+=describe(nat[1],'slow')
    for label,table in real.items():
        quality+=describe(table,label)
    save('quality',pa.Table.from_pylist(quality))
    def changes(a,b):
        return {k:sum(x!=y for x,y in zip(a[k].to_pylist(),b[k].to_pylist())) for k in a.column_names}
    report=dict(plan=PLAN,stamp=stamp,sources=sources,files=files,timing=timing,
                rows=len(keys),development=len(dev),months=len(months),pairs=pairs,
                sensitivity=changes(nat[0],nat[1]),
                funding={k:changes(real['0m_0'],v) for k,v in real.items()},
                elapsed=perf_counter()-start,peak=peak(),rate=len(keys)/timing['generation'])
    (out/'manifest.json').write_text(json.dumps(report,default=str,indent=2))
    print(out,timing,report['peak'],report['elapsed'],report['rate'])


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--folder',type=Path,default=RAW)
    run(parser.parse_args().folder)

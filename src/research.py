"""Census summaries and blinded draws, no target column."""
from collections import defaultdict, Counter
from datetime import date
import csv
import json
import re
from .run_linkage import CFG, OUT, load, pq, save
from .sampling import blind, draw
from .temporal import window
from .linkage import gates
from .audit import limit


def run():
    rows=load()
    cross=pq.read_table(OUT/'crosswalk.parquet').to_pylist()
    pairs=pq.read_table(OUT/'evidence.parquet').to_pylist()
    by=defaultdict(list)
    names=defaultdict(set)
    starts=defaultdict(list)
    volume=Counter()
    groups=defaultdict(list)
    projects=[]
    frames={'project':[], 'pair':[]}
    for x in cross:
        if x['entity']:
            names[x['entity']].add(x['normalized'])
            if x['start'] and rows[x['id']]['Phase']=='Phase I':
                starts[x['entity']].append(x['start'])
                volume[x['entity'],x['fy']]+=1
    first={k:min(v) for k,v in starts.items()}
    for p in pairs:
        by[p['i']].append(p)
    for i,r in enumerate(rows):
        if r['Phase']!='Phase I':
            continue
        x=cross[i]
        ent=x['entity']
        fy=int(x['fy'])
        d=x['start']
        era='early' if fy<2004 else 'legacy' if fy<2011 else 'core' if fy<=2022 else 'recent'
        pool=by[i]
        live=[p for p in pool if p['horizon'] and p['horizon']<=36]
        status=next((s for s in ['strong','ambiguous','conflict','review','insufficient']
                     if any(p['status']==s for p in live)), 'outside/undated' if pool else 'none')
        missing=not (x['d'] or x['u'])
        conflict=x['status']=='conflict'
        busy=bool(ent and volume[ent,x['fy']]>=CFG['busy'])
        renamed=len(names[ent])>1 or any(p['track'] and p['normalized'] is False for p in pool)
        change=any(p['title'] is False and p['track'] for p in pool)
        diff=any(p['screen'] in ('A','B') for p in pool)
        item=dict(i=i,status=status,candidates=len(pool),within=len(live),missing=missing,
                  conflict=conflict,renamed=renamed,busy=busy,change=change,diff=diff,
                  late=any(p['horizon']==37 for p in pool))
        valid=not (d and x['start'] and r['end'] and r['end']<d)
        for h in (12,18,24,30,36):
            item['m'+str(h)]=window(d,h,date.fromisoformat(CFG['as_of']),reliable=valid)
        projects.append(item)
        frames['project'].append(dict(i=i,stratum=era+' '+status,status=status))
        for p in pool:
            frames['pair'].append(dict(i=i,j=p['j'],status=p['status'],
                stratum=era+' '+p['status']+' '+p['screen']))
        if not d or d>date(2022,12,31) or not valid:
            continue
        size=r['Number Employees'] or ''
        amt=float(r['Award Amount'])
        attrs=dict(year=fy,era=era,agency=r['Agency'],branch=r['Branch'],all='dated',
            size=('under50' if int(size)<50 else '50plus') if size.isdigit() else 'unknown',
            recipient=('first' if first[ent]==d else 'repeat') if ent else 'unknown',
            busy=busy,uei=bool(x['u']),duns=bool(x['d']),name_change=renamed,
            topic=bool(r['Topic Code']),title_change_signal=change,
            amount='under100k' if amt<100000 else '100-150k' if amt<=150000 else 'over150k',
            complete=bool(x['u'] and x['d'] and r['Topic Code'] and r['Contract'] and r['Solicitation Number'] and r['PI Name']))
        for key,val in attrs.items():
            groups[key,str(val)].append(item)
            if era=='core':
                groups['core_'+key,str(val)].append(item)
    save('projects',projects)
    with (OUT/'groups.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['axis','value','n','any36','strong','ambiguous','unresolved','no_id','id_conflict','counts'])
        for (axis,value),items in sorted(groups.items()):
            n=len(items)
            rate=lambda fn:round(100*sum(bool(fn(x)) for x in items)/n,2)
            line=[axis,value,n,rate(lambda x:x['within']),rate(lambda x:x['status']=='strong'),
                  rate(lambda x:x['status']=='ambiguous'),rate(lambda x:x['status']!='strong'),
                  rate(lambda x:x['missing']),rate(lambda x:x['conflict']),json.dumps(Counter(x['within'] for x in items))]
            writer.writerow(line)
    print('project',Counter(x['status'] for x in projects))
    for h in (12,18,24,30,36):
        print(h,Counter(x['m'+str(h)] for x in projects))
    for s in ('AB','A','B','neither'):
        z=[p for p in pairs if p['screen']==s]
        print(s,Counter(p['status'] for p in z))
    print('signals',Counter(k for p in pairs for k in ('track','contract','special') if p[k]))
    print('changed name/title, missing either side, late, late tracking, rescue',
          sum(p['normalized'] is False for p in pairs),sum(p['title'] is False for p in pairs),
          sum(p['u'] is None and p['d'] is None for p in pairs),
          sum(p['horizon']==37 for p in pairs),sum(p['horizon']==37 and bool(p['track']) for p in pairs),
          sum(p['methods']=='legacy_rescue' for p in pairs))
    print('relax',Counter(next(iter(fail)) for p in pairs if p['status'] in ('review','insufficient')
          and p['days'] and p['days']>0 and not p['invalid'] and not p['special'] and not p['contract']
          and (fail:=[k for k,v in gates(p).items() if not v]) and len(fail)==1))
    print('strong without tracking',sum(p['status']=='strong' and 'abstract_reference' in p['methods'] for p in pairs))
    project_index={x["i"]:x for x in projects}
    used=set()
    for kind,frame in frames.items():
        seed=CFG['seed']+int(kind=='pair')
        sample=draw([v for v in frame if v['status']=='strong'],CFG['strong_review'],seed)
        sample+=draw([v for v in frame if v['status']!='strong'],CFG['review']-len(sample),seed+10)
        import random
        random.Random(seed+20).shuffle(sample)
        used.update(v for x in sample for k,v in x.items() if k in ('i','j'))
        export(kind,sample,rows)
        print(kind,Counter(x['status'] for x in sample))
        print(Counter(k for x in sample for k in ('busy','diff','missing','renamed','change') if project_index[x['i']][k]))
    excluded=used | {p['i'] for p in pairs if p['j'] in used}
    for kind,frame in frames.items():
        eligible=[x for x in frame if x['i'] not in excluded]
        export('pilot_'+kind,draw(eligible,CFG['pilot'],CFG['seed']+2),rows)


def export(kind,sample,rows):
    for n,x in enumerate(sample):
        x['case']=kind+str(n)
    save(kind+'_key',sample)
    save(kind+'_blind',[blind(x,rows,x['case']) for x in sample])


if __name__=='__main__':
    run()

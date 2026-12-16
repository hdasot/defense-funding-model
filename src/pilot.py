"""2B development-only discovery diagnostics. No outcome labels."""
import json
import random
import time
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from .run_linkage import OUT, load, pq, CFG
from .sampling import blind
from .audit import norm, limit

DEST=Path('data/2b')
SEED=20261216


def read(name):
    return pq.read_table(OUT/(name+'.parquet')).to_pylist()


def protected(keys, pairs):
    hidden={v for x in keys for k,v in x.items() if k in ('i','j')}
    return hidden | {p['i'] for p in pairs if p['j'] in hidden}


def anchor(p,branch):
    if p['track'] or 'abstract_reference' in p['methods']:
        return True
    return bool(branch=='Army' and p['entity'] and p['branch'] and p['topic']
                and p['title'] and p['pi'] and p['solicitation'])


def competes(p):
    return bool(p['horizon'] and p['horizon']<=36 and not p['invalid'] and not p['conflict']
                and (p['track'] or 'abstract_reference' in p['methods'] or
                     (p['entity'] and (p['title'] or (p['topic'] and p['pi'])))))


def revise(p,branch,left,right):
    if p['status'] in ('conflict','contradicted','insufficient') or p['special'] or p['contract']:
        return p['status']
    if not competes(p):
        return 'review'
    if left>1 or right>1:
        return 'ambiguous'
    if (anchor(p,branch) and p['entity'] and p['branch'] and p['topic']
            and (p['title'] or p['pi'])):
        return 'strong'
    return 'review'


def select(buckets,seed=SEED):
    rng=random.Random(seed)
    chosen=[]
    seen=set()
    for group,n,items in buckets:
        candidates=list(items)
        rng.shuffle(candidates)
        # Prefer topic diversity within each stratum.
        candidates.sort(key=lambda x:x.get('priority',0))
        used=set()
        for repeat in (False,True):
            for item in candidates:
                if not n:
                    break
                ids={item[k] for k in ('i','j') if k in item}
                if ids & seen or (not repeat and item['topic'] in used):
                    continue
                chosen.append(dict(item,group=group))
                used.add(item['topic'])
                seen.update(ids)
                n-=1
        if n:
            raise ValueError(group)
    rng.shuffle(chosen)
    return chosen


def run():
    start=time.monotonic()
    DEST.mkdir(exist_ok=True)
    rows=load()
    pairs=read('evidence')
    projects=read('projects')
    cross=read('crosswalk')
    hidden=protected(read('project_key')+read('pair_key'),pairs)
    pairs=[p for p in pairs if p['i'] not in hidden and p['j'] not in hidden]
    idx={r['i']:r for r in projects if r['i'] not in hidden}
    core={i for i in idx if 2011<=int(rows[i]['Award Year'])<=2022 and rows[i]['start']
          and rows[i]['start']<=date(2022,12,31) and idx[i]['m36']!='unreliable'}
    print('development',len(idx),len(pairs),len(core))
    active=[p for p in pairs if p['i'] in core and p['horizon'] and p['horizon']<=36]
    # Recount baseline competition on exactly the same development graph.
    prior=[p for p in pairs if (p['days'] or 0)>0 and not p['conflict']]
    l0=Counter(p['i'] for p in prior)
    r0=Counter(p['j'] for p in prior)
    from .linkage import classify
    left=Counter(p['i'] for p in pairs if competes(p))
    right=Counter(p['j'] for p in pairs if competes(p))
    stats=defaultdict(Counter)
    pools=defaultdict(list)
    for i in sorted(core):
        r=rows[i]
        for key in group_keys(r,idx[i],cross[i]):
            stats[key]['projects']+=1
        if idx[i]['status']=='none':
            pools['none'].append(dict(i=i,topic=r['Topic Code'],baseline='none',
                priority=0 if not cross[i]['u'] or not cross[i]['d'] else 1))
    for p in active:
        i,j=p['i'],p['j']
        r,s=rows[i],rows[j]
        branch=r['Branch']
        old=p['status']
        control=classify(dict(p,out=l0[i],**{'in':r0[j]}))[0]
        new=revise(p,branch,left[i],right[j])
        for key in group_keys(r,idx[i],cross[i]):
            c=stats[key]
            c['edges']+=1
            c['control_'+control]+=1
            c['old_'+old]+=1
            c['new_'+new]+=1
            c['old_comp']+=int(p['out']>1 or p['in']>1)
            c['new_comp']+=int(competes(p) and (left[i]>1 or right[j]>1))
            if p['screen'] in ('A','AB'):
                c['A']+=1
                c['track']+=int(bool(p['track']))
                c['missing']+=int(p['track'] is None)
        item=dict(i=i,j=j,baseline=old,alternative=new,topic=r['Topic Code'])
        if old=='strong' and branch in ('Air Force','Navy') and p['horizon']<=24:
            pools[branch].append(item)
        if branch=='Army' and p['screen']=='A':
            pools['Army'].append(item)
        if old=='ambiguous' and p['track']:
            pools['competition'].append(item)
        if p['track'] and (p['title'] is False or p['normalized'] is False):
            pools['change'].append(dict(item,priority=int(p['normalized'] is not False)))
    stats=dict(stats)
    for key in ('all','Army','Navy','Air Force','busy','other','id_gap'):
        print(key,dict(stats.get(key,{})))
    sample=select([(k,n,pools[k]) for k,n in [('Air Force',10),('Navy',10),('Army',10),
                ('competition',5),('change',5),('none',10)]])
    packets=[]
    for n,x in enumerate(sample,1):
        i=x['i']
        assert i not in hidden and x.get('j') not in hidden
        x.update(case=f'R{n:02}',busy=idx[i]['busy'],missing_id=not (cross[i]['u'] and cross[i]['d']))
        packets.append(blind(x,rows,x['case']))
    for name,data in [('key',sample),('blind',packets),('groups',stats)]:
        (DEST/(name+'.json')).write_text(json.dumps(data,indent=2))
    print('pilot',Counter(x['group'] for x in sample),sum(x['busy'] for x in sample),
          sum(x['missing_id'] for x in sample),len({x['topic'] for x in sample}))
    print('excluded graph',Counter(p['status'] for p in pairs))
    print('eligible quarters',len({(rows[i]['start'].year,(rows[i]['start'].month-1)//3) for i in core}))
    print('pilot range',min(rows[x['i']]['Award Year'] for x in sample),max(rows[x['i']]['Award Year'] for x in sample))
    print('company months',len({(cross[i]['entity'],rows[i]['start'].strftime('%Y-%m')) for i in core if cross[i]['entity']}))
    print('seconds',time.monotonic()-start)


def group_keys(r,p,x):
    return ('all',r['Branch'] or 'unreported',r['Award Year'],'busy' if p['busy'] else 'other',
            'id_gap' if not x['u'] or not x['d'] else 'both_ids')


if __name__=='__main__':
    run()

"""Extra checks on branch-specific anchors and observation selection."""
from collections import Counter
from .run_linkage import load, OUT, pq
from .linkage import gates


def run():
    rows=load()
    pairs=pq.read_table(OUT/'evidence.parquet').to_pylist()
    print('tracking name disagreements',sum(bool(p['track']) and p['normalized'] is False for p in pairs))
    print('strong timing',Counter(p['horizon'] for p in pairs if p['status']=='strong'))
    print('title flags',Counter(p['special'] for p in pairs if p['special']))
    print('source without topic',Counter(bool(r['start']) for r in rows if r['Phase']=='Phase I' and not r['Topic Code']))
    print('method-only',Counter(p['methods'] for p in pairs if ',' not in p['methods']))
    for branch in ['Army','Navy','Air Force']:
        subset=[p for p in pairs if rows[p['i']]['Branch']==branch and p['screen'] in ('A','AB')]
        print(branch,len(subset),sum(bool(p['track']) for p in subset),Counter(p['status'] for p in subset))
        core=[p for p in subset if 2011<=int(rows[p['i']]['Award Year'])<=2022]
        print('core A',branch,len(core),sum(bool(p['track']) for p in core),Counter(p['status'] for p in core))
    print('weak competitors removed')
    print('relax competition',sum(p['status']=='ambiguous' and all(gates(p).values()) for p in pairs))
    strict=[p for p in pairs if p['days'] and p['days']>0 and not p['conflict'] and
            (p['track'] or p['title'] or 'abstract_reference' in p['methods'])]
    left=Counter(p['i'] for p in strict)
    right=Counter(p['j'] for p in strict)
    print(sum(all(gates(p).values()) and left[p['i']]==right[p['j']]==1 and not p['special']
              and not p['contract'] and not p['invalid'] for p in strict))
    for ref in ('N68335-23-C-0174','FA8651-23-P-A010','FA8649-20-P-0105'):
        print(ref,[(rows[p['j']]['Contract'],p['status'],p['out'],p['in']) for p in pairs if rows[p['i']]['Contract']==ref and p['track']])
    from datetime import date
    dated=[p for p in pairs if p['horizon'] and p['horizon']<=36 and rows[p['i']]['start']<=date(2022,12,31)]
    print('comparable',len(dated),Counter(p['status'] for p in dated if p['screen']=='neither'))
    print('unique missing date pairs',sum(p['days'] is None for p in pairs))
    print('track simultaneous',sum(bool(p['track']) and p['days']==0 for p in pairs))
    print('special award ids',len({p['j'] for p in pairs if p['special']}))
    print('strong characterizations',Counter(p['title'] for p in pairs if p['status']=='strong'))
    for kind in ['project','pair']:
        sample=pq.read_table(OUT/(kind+'_key.parquet')).to_pylist()
        weights=[x['weight'] for x in sample]
        print(kind,len(sample),sum(weights),sum(weights)**2/sum(x*x for x in weights),
              len({rows[x['i']]['Branch'] for x in sample}))


if __name__=='__main__':
    run()

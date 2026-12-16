"""Compare administrative formats and search other awards outside the graph."""
from collections import Counter
import re
import json
from .pilot import read, load, protected, DEST, norm
from .identity import name


def run():
    rows=load()
    pairs=read('evidence')
    blocked=protected(read('project_key')+read('pair_key'),pairs)
    formats=Counter()
    for p in pairs:
        i,j=p['i'],p['j']
        a,b=rows[i],rows[j]
        if i in blocked or j in blocked:
            continue
        if p['screen'] in ('A','AB') and a['Branch']=='Army' and 2011<=int(a['Award Year'])<=2022:
            formats[bool(re.fullmatch('A2-[0-9]+',b['Agency Tracking Number'] or '')),
                    bool((a['Agency Tracking Number'] or '').startswith(a['Topic Code'] or ''))]+=1
    print('Army II A2 and I topic prefix',formats)
    for x in json.loads((DEST/'key.json').read_text()):
        if x['group']!='none':
            continue
        a=rows[x['i']]
        def overlap(r):
            words=lambda s:set(re.findall('[a-z0-9]+',(s or '').lower()))
            t,u=words(a['Award Title']),words(r['Award Title'])
            return len(t&u)/max(len(t|u),1)
        others=[r for j,r in enumerate(rows) if j not in blocked and r['Phase']=='Phase II' and
                (not r['start'] or r['start']>a['start']) and
                (any(r[k] and r[k]==a[k] for k in ('UEI','Duns','Topic Code','PI Name'))
                 or name(r['Company'])==name(a['Company']) or norm(a['Contract']) and norm(a['Contract']) in norm(r['Abstract']))]
        print(x['case'],len(others),[(r['Contract'],round(overlap(r),2),r['Company']==a['Company'],
              r['Topic Code']==a['Topic Code']) for r in sorted(others,key=overlap,reverse=True)[:3]])


if __name__=='__main__':
    run()

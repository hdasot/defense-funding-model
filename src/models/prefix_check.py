"""Verify the winning firm's history panel using censored source prefixes."""
from .fit import *
from ..features.pipeline import SOURCE,CFG,CONFIG,DEST,read_source,compute,input_tables,digest
from ..features.history import through
from ..company import eom
from datetime import date


def run():
    file=Path(SOURCE['raw'])/(CFG['snapshot']+'.csv')
    assert digest(file)==CFG['snapshot']
    data,doubt,conflict,_=read_source(file)
    d=json.loads((ROOT/'dev.json').read_text())
    dev={r['id']:r for r in d['rows']}
    assert len(dev)==8120
    checked=0
    for i,u,t,b,n in input_tables():
        if i not in dev: continue
        assert t.year<=2018 and dev[i]['firm']==u and str(t)==dev[i]['origin']
        end=eom(t,-1)
        kw={k:v[u] for k,v in [('doubt',doubt),('conflict',conflict)] if v.get(u,date.max)<=end}
        x,c,cut=compute(t,through(data.get(u,[]),end),b,n,0,CONFIG,**kw)
        flat={k:v for g in x.values() for k,v in g.items()}
        assert cut==end and c==dev[i]['0']['cohort']
        for key in d['base']+d['extra']:
            assert flat[key]==dev[i]['0'][key],(i,key)
        checked+=1
    assert checked==len(dev)
    print(checked,'rows verified')


if __name__=='__main__':
    run()

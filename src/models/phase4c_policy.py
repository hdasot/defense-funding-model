"""Reuse the 4B screening simulation and cache each completed model."""
from .phase4c import *


def run():
    docs=source()
    ids=D['blocks']['0'][1]
    rows=[R[i] for i in ids]
    assert max(r['origin'] for r in rows)<'2019'
    ev={r['id']:r['event_offsets'] for r in
        pq.read_table(PROC/'company_outcomes.parquet',columns=['id','event_offsets'],
                      filters=[('id','in',[r['id'] for r in rows]),('horizon','=',24)]).to_pylist()}
    events=[ev[r['id']] for r in rows]
    assert all(bool(e)==bool(r['y']) for e,r in zip(events,rows))
    for n in CORE | CHECK:
        target=RUN/f'{n}-policy.json'
        path=RUN/f'0-{n}.json'
        if target.exists():
            assert json.loads(target.read_text())['source']==digest(path)
            continue
        if not path.exists(): raise FileNotFoundError(path)
        p=json.loads(path.read_text())['p']
        save(target,dict(source=digest(path),results=policy(rows,docs,ids,p,events)))
        print(n,flush=True)


if __name__=='__main__':
    run()


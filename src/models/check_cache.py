"""Read-only validation, including structural inspection without unpickling."""
from .bench import *
from ..features.pipeline import DEST, digest
import pickletools


def check():
    out=ROOT/(ROOT/'current').read_text().strip()
    file=ROOT/'dev.json'
    d=json.loads(file.read_text())
    meta=json.loads((out/'manifest.json').read_text())
    assert meta['hash']==hashlib.sha256(file.read_bytes()+(Path(__file__).parent/'fit.py').read_bytes()+sklearn.__version__.encode()).hexdigest()
    assert meta['inputs']==d['hashes'] and not list(out.rglob('*.tmp'))
    assert max(r['origin'] for r in d['rows'])<'2019'
    for path in out.rglob('*.json'):
        json.loads(path.read_text())
    a=json.loads((out/'evaluation/summary.json').read_text())
    bench=json.loads((out/'bench.json').read_text())
    assert len(a)==112 and len(list(out.rglob('*.pkl')))==133
    for path in out.rglob('*.pkl'):
        raw=path.read_bytes()
        assert list(pickletools.genops(raw))[-1][2]==len(raw)-1 and NOTICE.encode() in raw
        m=json.loads(path.with_suffix('.json').read_text())
        p=np.array(m['predictions'])
        assert np.all((p>=0)&(p<=1))
        if 'tag' not in m:
            assert len(p)==m['test']
            continue
        tr,va=[[d['rows'][i] for i in ids] for ids in d['blocks'][m['fold']]]
        assert len(raw)==m['size'] and len(tr)==m['train'] and len(p)==len(va)
        assert set(m['cols'])<=set(d['base']+d['extra']+d['real']+d['macro'])
        np.testing.assert_allclose(load(m,tr,va)(va),p,atol=1e-10)
        loss=np.average((p-[r['y'] for r in va])**2,weights=weights([r['firm'] for r in va]))
        assert abs(loss-a[path.stem]['all']['brier'])<1e-10
    for v in bench['models'].values():
        assert a[v['tag']]['ok'] and all(0<x<=y<=z for x,y,z in v['ms'].values())
    print('Verified',len(a),'primary predictions, 133 model streams,',len(bench['models']),'benchmarks')


if __name__=='__main__':
    check()

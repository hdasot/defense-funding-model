"""Chronological raw-event reference bank, separate from labeled development data."""
from .research import *
from . import appropriations as gov

PROTOCOL = Path('configs/phase4c.md')
AWARDS = Path(SOURCE['output'])/CFG['snapshot']/'awards.parquet'
KEYS = DEST/'keys.parquet'
IDS = PROC/'company_identifiers.parquet'
INPUTS = [PROTOCOL, DEV, KEYS, IDS, OUT/'manifest.json', Path(__file__), Path(gov.__file__),
          *gov.FILES,gov.CPI,Path('src/features/research.py')]
VERSION = hashlib.sha256(''.join(map(digest, INPUTS)).encode()).hexdigest()[:16]
BANK = Path('artifacts/4c')/VERSION
BANK.mkdir(exist_ok=True,parents=True)


def save(path,data):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,default=lambda v:v.item(),allow_nan=False))
    tmp.replace(path)


def month(t):
    return 12*t.year+t.month


def eligible(age,firm,own,lag):
    return (age>lag) & (firm!=own)


def summarize(age,firms,branch,price,hits,valid,amount,has_text,lag):
    mask = valid & (age>lag)
    same = mask & branch
    sim = hits[mask & (hits>0)]
    dense = mask & (hits>=.2)
    def best(h):
        return hits[h].max() if h.any() and hits[h].max()>0 else None
    def position(h):
        v = price[h]
        return [len(v), (v<=amount).mean() if len(v)>=10 else None,
                amount-np.median(v) if len(v)>=10 else None]
    def growth(h):
        a,b = h & (age<=12),h & (age>12) & (age<=24)
        return [(a.sum()/b.sum()-1), (price[a].sum()/price[b].sum()-1)] if min(a.sum(),b.sum())>=10 and price[b].sum()>0 else [None,None]
    windows = [position(same & (age<=n)) for n in (12,24,36)]
    top = min(10,len(sim))
    return dict(sim=[best(mask),np.partition(sim,-top)[-top:].mean() if top else None,best(same)],
                density=[dense.sum(),len(set(firms[dense])),dense[age<=12].sum()-dense[(age>12)&(age<=24)].sum()]
                if has_text and mask.any() else [None]*3, prices=[v[1] for v in windows],
                counts=[v[0] for v in windows],gap=windows[1][2],cross=best(mask & ~branch),
                area=position(dense & (age<=36)),activity=growth(same),technology=growth(dense),
                near=int((sim>=.9).sum()))


def build():
    if (BANK/'manifest.json').exists():
        verify()
        return
    start = clock()
    cpu = time.process_time()
    a,b,stats = gov.read()
    assert digest(AWARDS)==json.loads((PROC/'summary.json').read_text())['parquet_sha']
    assert all(digest(OUT/k)==v for k,v in json.loads((OUT/'manifest.json').read_text())['files'].items())
    save(BANK/'sources.json',[a,b,stats])
    docs = source()
    lookup = {r['id']:i for i,r in enumerate(R)}
    keys = sorted([(t,i) for i,t in zip(*[pq.read_table(KEYS)[k].to_pylist() for k in ('id','origin')])
                   if 2011<=t.year<=2018])
    meta = pq.read_table(IDS,columns=['id','firm','offsets']).take([i for t,i in keys]).to_pylist()
    offsets = sorted({k for r in meta for k in r['offsets']})
    cols='Company|PI Name|Contact Name|Contract|Agency Tracking Number|Duns|UEI|Award Title|Abstract|Topic Code|Branch|Solicitation Number|Award Amount|Phase|start'.split('|')
    awards = dict(zip(offsets,pq.read_table(AWARDS,columns=cols).take(offsets).to_pylist()))
    bank,branches,dates,raw,queries = [],[],[],[],defaultdict(list)
    for (t,i),r in zip(keys,meta):
        assert i==r['id']
        group = [awards[k] for k in r['offsets']]
        acts = [(v['Branch'] or 'Unreported',float(v['Award Amount'])) for v in group]
        if i in lookup:
            j = lookup[i]
            assert R[j]['firm']==r['firm'] and str(t)==R[j]['origin']
            d = docs[j]
            branch = R[j]['branch']
            queries[month(t)].append((j,len(bank)))
        else:
            d = aggregate(group,t)
            names = {k or 'Unreported' for k,v in acts}
            branch = next(iter(names)) if len(names)==1 else 'Multiple'
        branches.append(branch)
        dates.append(month(t))
        bank.append(d)
        raw.append(acts)
    tick = clock()
    hx = HashingVectorizer(n_features=2**18,alternate_sign=False,stop_words='english').transform([d['safe'] for d in bank])
    sparse.save_npz(BANK/'index.npz',hx)
    def codes(values):
        return np.unique(values,return_inverse=True)[1]
    firms = codes([r['firm'] for r in meta])
    safe,abstract = [codes([d[k] for d in bank]) for k in ('safe','abstract')]
    branches,dates = codes(branches),np.array(dates)
    prices = np.array([d['amount'] for d in bank])
    np.savez_compressed(BANK/'metadata.npz',dates=dates,branches=branches,prices=prices,firms=firms,
                        safe=safe,abstract=abstract,ids=[i for t,i in keys])
    index = clock()
    cpi = gov.deflator()
    rows = [None]*len(R)
    for m,ix in sorted(queries.items()):
        end = dates.searchsorted(m)
        scores = (hx[[i for j,i in ix]]@hx[:end].T).toarray()
        age = m-dates[:end]
        t = keys[ix[0][1]][0]
        p,p2,real = gov.proxy(b,t),gov.proxy(b,t,2),gov.proxy(b,t,index=cpi)
        cal = gov.timing(a,t)
        for (j,i),score in zip(ix,scores):
            valid = eligible(age,firms[:end],firms[i],0) & (safe[:end]!=safe[i]) & (hx.indptr[1:end+1]!=hx.indptr[:end])
            if bank[i]['abstract']:
                valid &= abstract[:end]!=abstract[i]
            own = np.flatnonzero(firms[:end]==firms[i])
            origin = [(k,1) for k in sorted({k for k,v in raw[i]})]
            histories = dict(origin=origin,count=[(k,1) for h in own for k,v in raw[h]],
                             value=[(k,v) for h in own for k,v in raw[h]],
                             recent=[(k,1) for h in own if age[h]<=24 for k,v in raw[h]])
            ex = {k:gov.exposure(p,v) for k,v in histories.items()}
            ex.update(real=gov.exposure(real,origin),two=gov.exposure(p2,origin))
            rows[j] = dict(cal=cal,ex=ex,budget=[p,p2,real],
                           peers={lag:summarize(age,firms[:end],branches[:end]==branches[i],prices[:end],
                                  score,valid,prices[i],bool(bank[i]['safe']),lag) for lag in (0,1,3,6)})
    assert all(rows)
    save(BANK/'features.json',rows)
    save(BANK/'manifest.json',dict(files={f.name:digest(f) for f in BANK.iterdir() if f.is_file()},
         inputs={str(f):digest(f) for f in INPUTS+[AWARDS]},mapping=gov.DEPT,n=len(bank),
         load=tick-start,index=index-tick,features=clock()-index,total=clock()-start,cpu=time.process_time()-cpu,peak=peak()))


def verify():
    for name,sha in json.loads((BANK/'manifest.json').read_text())['files'].items():
        assert digest(BANK/name)==sha


if __name__=='__main__':
    build()


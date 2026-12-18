"""Origin text, flags and strictly earlier training peer evidence."""
from ..models.fit import *
from ..features.pipeline import DEST,CFG,SOURCE,ROOT as PROC,pq,digest
from ..company import eom,deadline
from datetime import date
from collections import defaultdict
from sklearn.feature_extraction.text import HashingVectorizer,TfidfVectorizer
from scipy import sparse
import re,html,unicodedata

PLAN=json.loads(Path('configs/research.json').read_text())
DEV=ROOT/'dev.json'
D=json.loads(DEV.read_text())
R=D['rows']
OUT=Path('artifacts/4b')/hashlib.sha256((digest(DEV)+str(PLAN)+digest(Path(__file__))).encode()).hexdigest()[:16]
OUT.mkdir(parents=True,exist_ok=True)
PHASE=r'phase\s*(?:ii|2)\b'
STOP='inc llc corporation technologies technology systems research company corp university limited solutions group engineering labs'.split()


def clean(text,row,strict=True):
    s=html.unescape(unicodedata.normalize('NFKC',text or '')).lower()
    s=re.sub(r'<[^>]*>|https?://\S+|www\.\S+|\S+@\S+|(?:\d[- .()]*){8,}', ' ',s)
    for field in ['Company','PI Name','Contact Name','Contract','Agency Tracking Number','Duns','UEI']:
        v=(row.get(field) or '').lower().strip()
        if v: s=s.replace(v,' ')
        if strict and field in ('Company','PI Name','Contact Name'):
            for token in re.findall('[a-z]{3,}',v):
                if token not in STOP: s=re.sub(r'\b'+token+r'\b',' ',s)
    s=re.sub(r'\b(?=\w*[\d])[\w-]{9,}\b|(?:under this|the proposed) (?:sbir )?(?:project|effort)|small business innovation research',' ',s)
    return ' '.join(re.findall(r'\b\w+(?:[.-]\w+)*\b',s))


def flags(s,year):
    s=s.lower()
    return dict(outcome=bool(re.search(PHASE+r'.{0,55}(?:was awarded|has been awarded|completed|received funding)|(?:was awarded|received|completed).{0,35}'+PHASE,s)),
                later=any(int(x)>year for x in re.findall(r'\b20[0-9]{2}\b',s)),
                phase=bool(re.search(PHASE,s)),admin=bool(re.search(r'amendment|modification number|contract extension|not available|proprietary information',s)),
                plan=bool(re.search(r'\b(?:proposes?|will|intend|aims)\b',s)))


def aggregate(group,t):
    titles=[]; abstracts=[]; basic=[]; amounts=[]; topics=set(); branches=set(); sols=set()
    for a in group:
        if a['Phase']!='Phase I' or eom(a['start'])!=t: raise ValueError('trigger')
        titles.append(clean(a['Award Title'],a))
        abstracts.append(clean(a['Abstract'],a))
        basic.append(clean(a['Award Title']+' '+a['Abstract'],a,False))
        amounts.append(float(a['Award Amount']))
        for target,key in [(topics,'Topic Code'),(branches,'Branch'),(sols,'Solicitation Number')]:
            if a[key]: target.add(a[key])
    title=' '.join(sorted(set(titles))).strip()
    abstract=' '.join(sorted(set(abstracts))).strip()
    combined=(title+' '+abstract).strip()
    words=abstract.split()
    fl=flags(combined,t.year)
    risk=fl['admin'] or fl['later'] or fl['outcome']
    return dict(title=title,abstract=abstract,basic=' '.join(sorted(set(basic))),combined=combined,
                safe='' if risk else combined,flags=fl,topics=sorted(topics),sol=len(sols),
                amount=float(np.median(amounts)),structure=[len(group),len(topics),len(branches),len(sols),(9-t.month)%12],
                style=[len(title.split()),len(words),len(set(words))/max(1,len(words)),
                       sum(any(c.isdigit() for c in w) for w in words)/max(1,len(words)),int(not words)])


def source():
    cache=OUT/'text.json'
    if cache.exists(): return json.loads(cache.read_text())
    start=clock()
    meta=json.loads((PROC/'summary.json').read_text())
    src=Path(SOURCE['output'])/CFG['snapshot']/'awards.parquet'
    assert digest(src)==meta['parquet_sha'] and digest(Path(SOURCE['raw'])/(CFG['snapshot']+'.csv'))==CFG['snapshot']
    a=DEST/'feature_manifest.json'
    b=next(f for f in (DEST.parents[1]/'3b.1'/CFG['snapshot']).glob('*/manifest.json') if digest(f)==D['hashes'][2])
    assert [digest(PROC/'summary.json'),digest(a)]==D['hashes'][:2]
    for file,key in [(a,'sha256'),(b,'sha')]:
        for name,v in json.loads(file.read_text())['files'].items():
            assert digest(file.parent/(name+'.parquet'))==v[key]
    ids=[r['id'] for r in R]
    assert max(r['origin'] for r in R)<'2019'
    index=pq.read_table(PROC/'company_identifiers.parquet').take(ids).to_pylist()
    cols='Company|PI Name|Contact Name|Contract|Agency Tracking Number|Duns|UEI|Award Title|Abstract|Topic Code|Branch|Solicitation Number|Award Amount|Phase|start'.split('|')
    offsets=sorted({k for row in index for k in row['offsets']})
    awards=dict(zip(offsets,pq.read_table(src,columns=cols).take(offsets).to_pylist()))
    docs=[]
    for row,r in zip(index,R):
        assert row['firm']==r['firm'] and row['id']==r['id']
        docs.append(aggregate([awards[k] for k in row['offsets']],date.fromisoformat(r['origin'])))
    first={}
    for f,e,t in zip(pq.read_table(PROC/'company_identifiers.parquet')['firm'].to_pylist(),
                     pq.read_table(PROC/'modeling_eligibility.parquet')['research'].to_pylist(),
                     pq.read_table(DEST/'keys.parquet')['origin'].to_pylist()):
        if t.year<=2018 and e: first[f]=min(first.get(f,t),t)
    for x,r in zip(docs,R): x['first']=str(first[r['firm']])==r['origin']
    audit={}
    for k in ['train','validation']+sorted(set(r['origin'][:4] for r in R)):
        indices=D['blocks']['0'][int(k=='validation')] if len(k)>4 else [i for i,r in enumerate(R) if r['origin'].startswith(k)]
        g=[docs[i] for i in indices]
        audit[k]=dict(n=len(g),**{field:sum(not v[field] for v in g) for field in ['title','abstract','topics','sol']},
                      **{field:sum(v['flags'][field] for v in g) for field in g[0]['flags']},
                      words=np.percentile([v['style'][1] for v in g],[10,50,90]).tolist(),
                      identity=sum(v['basic']!=v['combined'] for v in g if v['structure'][0]==1),
                      nonascii=sum(not v['abstract'].isascii() for v in g),
                      **{'dup_'+s:sum(bool(v[s]) for v in g)-len({v[s] for v in g if v[s]}) for s in ['title','abstract']})
    audit['elapsed']=clock()-start
    (OUT/'audit.json').write_text(json.dumps(audit))
    cache.write_text(json.dumps(docs))
    return docs


def vector():
    return TfidfVectorizer(min_df=3,max_df=.95,sublinear_tf=True,ngram_range=(1,2),max_features=PLAN['terms'])


def external(i,j,docs,rows,lag=0):
    return (rows[j]['firm']!=rows[i]['firm'] and docs[j]['safe'] and
            docs[j]['safe']!=docs[i]['safe'] and
            (not docs[i]['abstract'] or docs[i]['abstract']!=docs[j]['abstract']) and
            eom(date.fromisoformat(rows[j]['origin']),lag)<date.fromisoformat(rows[i]['origin']))


def peer_features(docs,fold,lag=0):
    path=OUT/f'peers_{fold}_{lag}.json'
    if path.exists(): return json.loads(path.read_text())
    start=clock()
    train,val=D['blocks'][fold]
    # Fixed hashing has no corpus statistics. Index is grown in chronological batches.
    hx=HashingVectorizer(n_features=2**18,alternate_sign=False,stop_words='english')
    batches=defaultdict(list)
    for i in train+val: batches[R[i]['origin']].append(i)
    history=[]; train=set(train); res=[None]*len(R)
    dates=[date.fromisoformat(r['origin']) for r in R]
    ready=[deadline(t,30) for t in dates]
    mat=None
    for key,ix in sorted(batches.items()):
        t=date.fromisoformat(key)
        q=hx.transform([docs[i]['safe'] for i in ix])
        if history:
            scores=(q@mat.T).tocsr()
        for pos,i in enumerate(ix):
            sim={} if not history else dict(zip(scores[pos].indices,scores[pos].data))
            eligible=[(j,sim.get(k,0.)) for k,j in enumerate(history)
                      if (not lag or dates[j]<eom(t,-lag)) and R[j]['firm']!=R[i]['firm'] and docs[j]['safe'] and docs[j]['safe']!=docs[i]['safe']
                      and (not docs[i]['abstract'] or docs[i]['abstract']!=docs[j]['abstract'])]
            hits=[(j,s) for j,s in eligible if s>0]
            vals=sorted([s for j,s in hits],reverse=True)
            same=[s for j,s in hits if R[j]['branch']==R[i]['branch']]
            best=max(vals,default=None)
            simfeatures=[best,float(np.mean(vals[:10])) if vals else None,max(same,default=None)]
            dense=[j for j,s in hits if s>=.2]
            density=[len(dense),len({R[j]['firm'] for j in dense})] if docs[i]['safe'] and history else [None]*2
            recent,prior=eom(t,-12),eom(t,-24)
            momentum=sum(1 if dates[j]>=recent else -1 for j in dense if dates[j]>=prior)
            prices=[]
            for n in (12,24,36):
                low=eom(t,-n)
                p=[docs[j]['amount'] for j,s in eligible if dates[j]>=low and R[j]['branch']==R[i]['branch']]
                prices.append(sum(v<=docs[i]['amount'] for v in p)/len(p) if len(p)>=10 else None)
            mature={}
            for j,s in eligible:
                if ready[j]<t: mature.setdefault(R[j]['firm'],(j,s))
            pool=list(mature.values())
            nn=sorted([(s,j) for j,s in pool if s>0],reverse=True)[:10]
            rate=None
            if nn:
                prior_rate=sum(R[j]['y'] for j,s in pool)/len(pool)
                rate=(sum(R[j]['y'] for s,j in nn)+20*prior_rate)/(len(nn)+20)
            res[i]=dict(sim=simfeatures,density=density+[momentum if density[0]!=None else None],
                        prices=prices,peer=[rate,len(nn),len(pool)])
        add=[j for j in ix if j in train]
        if add:
            history.extend(add)
            mat=hx.transform([docs[j]['safe'] for j in history]) if mat is None else sparse.vstack([mat,q[[ix.index(j) for j in add]]],format='csr')
    sparse.save_npz(OUT/f'index_{fold}.npz',mat)
    output=dict(rows=res,seconds=clock()-start,order=history)
    path.write_text(json.dumps(output))
    return output


if __name__=='__main__':
    docs=source()
    print(OUT,flush=True)
    for fold in D['blocks']:
        print(fold,peer_features(docs,fold)['seconds'],flush=True)

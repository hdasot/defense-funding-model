"""Join only dated 2011-18 canonical keys. Keep experimental definitions separate."""
from .expansion_eval import *
from .temporal import cached
from ..features.dynamic_peers import IDS
from collections import Counter


def canonical():
    keys=pq.read_table(DEST/'keys.parquet',filters=[('origin','>=',date(2011,1,1)),('origin','<=',LAST)]).to_pylist()
    ids=[v['id'] for v in keys]
    assert all(2011<=v['origin'].year<=2018 for v in keys)
    def field(path,k,extra=()):
        result=pq.read_table(path,columns=['id',k],filters=[('id','in',ids),*extra]).to_pylist()
        return {v['id']:v[k] for v in result}
    firm=field(IDS,'firm')
    keep=field(PROC/'modeling_eligibility.parquet','research')
    cohort=field(DEST/'metadata_0m.parquet','visible_cohort')
    state=field(PROC/'company_outcomes.parquet','state',[('horizon','=',24)])
    result={}
    seen=set()
    for v in sorted(keys,key=lambda v:v['origin']):
        i=v['id']
        if keep[i]:
            assert state[i] in [POS,NEG]
            result[firm[i],str(v['origin'])]=(cohort[i],firm[i] not in seen,int(state[i]==POS))
            seen.add(firm[i])
    return result


def summary(rows):
    canon=canonical()
    modern={(r['firm'],r['origin']):r for r in rows if r['origin']>='2011'}
    shared=sorted(canon.keys()&modern.keys())
    def count(keys):return [len(keys),len({k[0] for k in keys})]
    retention=[count(canon),count(modern),count(shared)]
    changes=[]
    for period in ['all',*map(str,range(2011,2019))]:
        keys=[k for k in shared if period=='all' or k[1].startswith(period)]
        for width in ['canonical','84']:
            ref=[canon[k][0] if width=='canonical' else modern[k]['84']['cohort'] for k in keys]
            now=[modern[k]['36']['cohort'] for k in keys]
            lost=[k for k,b,c in zip(keys,ref,now) if b=='established' and c=='emerging']
            ix=[k for k,c in zip(keys,now) if c=='emerging']
            old={k for k,b in zip(keys,ref) if b=='emerging' and canon[k][1]}
            new={k for k in ix if modern[k]['first']}
            reset={k for k in ix if modern[k]['modern']}
            changes.append([period,width,*count(keys),ref.count('established'),ref.count('emerging'),
                len(ix),*count(lost),len(lost)/max(1,len(ix)),len(lost)/max(1,ref.count('established')),
                len(old),len(new),len(old-new),len(new-old),len(reset),len(old^reset),
                sum(canon[k][2] for k in keys),sum(modern[k]['y'] for k in keys),
                sum(canon[k][2]!=modern[k]['y'] for k in keys),sum(modern[k]['y'] for k in lost)])
    dist=[]
    for k in COLS:
        a,b=[np.array([modern[v][w][k] for v in shared],float) for w in ['36','84']]
        dist.append([k,*[q for x in [a,b] for q in [np.isnan(x).mean(),np.nanmean(x),*np.nanpercentile(x,[50,90])]],
                     np.mean(~np.isclose(a,b,equal_nan=True))])
    ranks=[]
    for year in ['2016','2017','2018']:
        vi=D['blocks'][year][1]
        p=cached(year)
        lookup={(R[i]['firm'],R[i]['origin']):j for j,i in enumerate(vi)}
        for mode in DRIVERS:
            rec=read(directory5()/f'{year}-{mode}.json')
            pairs=[(j,lookup[k],k) for j,i in enumerate(rec['vi']) if (k:=(rows[i]['firm'],rows[i]['origin'])) in lookup]
            for g in ['all','canonicalFirst']:
                sub=[v for v in pairs if g=='all' or canon[v[2]][0]=='emerging' and canon[v[2]][1]]
                for n in CANDIDATES[1:]:
                    a=np.array([rec['models'][n]['p'][j] for j,h,k in sub])
                    b=np.array([p[n][h] for j,h,k in sub])
                    ranks.append([year,mode,g,n,len(a),np.mean(abs(a-b)),spearmanr(a,b).statistic])
    return dict(retention=retention,changes=changes,features=dist,ranks=ranks)


def support(rows):
    stages=[('training','2007','2009-07'),('calibration','2012','2015'),('evaluation','2017-07','2019')]
    out=[]
    for group in ['all','emerging','discovery','established']:
        previous=set()
        for name,start,end in stages:
            a=np.array([r for r in rows if start<=r['origin']<end],object)
            b=a[indicators(a,'36')[group]]
            f=Counter(r['firm'] for r in b)
            t=[r['origin'] for r in b]
            y=sum(r['y'] for r in b)
            out.append([group,name,min(t),max(t),len(set(t)),len(b),len(f),y,len(b)-y,
                        sum(v>1 for v in f.values()),len(set(f)&previous),str(deadline(date.fromisoformat(max(t)),30))])
            previous.update(f)
    return out


if __name__=='__main__':
    rows=load()
    save(directory5()/'comparison.json',dict(**summary(rows),support=support(rows)))

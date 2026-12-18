"""Program, component and calibration feasibility diagnostics."""
from .shift import *


def get(k):
    return json.loads((ROOT5/(k+'.json')).read_text())['result']


def mature(origin,cut):
    return deadline(date.fromisoformat(origin),30)<date.fromisoformat(cut)


def counts(ix):
    y,f,t=arrays(ix)
    return [len(ix),len(set(f)),int(sum(y))]


def readiness():
    rows=[]
    for cut in ['2017-01-31','2018-01-31','2018-08-31','2018-09-30','2018-10-31','2018-11-30','2018-12-31']:
        earlier=np.concatenate([SETS[k] for k in YEARS])
        block=earlier[[mature(R[i]['origin'],cut) for i in earlier]]
        later=SETS[cut[:4]]
        later=later[[R[i]['origin']>=cut for i in later]]
        for label,ix in [('mature',block),('evaluation',later)]:
            em=[i for i in ix if cohort(i)]
            rows.append([cut,label,*counts(ix),*counts(em),*counts([i for i in em if DOC[i]['first']]),
                         len(set(arrays(block)[1])&set(arrays(later)[1]))])
    return rows


def focus():
    rec=get('raw')
    result=[]
    sens=[]
    for fold in YEARS:
        ix=SETS[fold]
        ix=ix[primary(ix,DOC)]
        af=np.array([R[i]['branch']=='Air Force' for i in ix])
        special=np.array(['AF183-005' in DOC[i]['topics'] for i in ix])
        codes=np.array([rec[i]['solicitation'] for i in ix])
        common={k for k,v in Counter(codes).items() if k!='NA' and v>=len(ix)*.2}
        sets={'Air Force':af} if fold!='2018' else {'AF183-005':special,'other AF':af&~special,'other DoD':~(af|special)}
        pr=cached(fold)
        dates=arrays(ix)[2]
        for n in MODELS+['M10','M25']:
            p=pr[n][primary(SETS[fold],DOC)]
            picks=np.zeros(len(p))
            for t in np.unique(dates):
                loc=dates==t
                s=p[loc]
                slots=int(np.ceil(len(s)/10))
                edge=np.sort(s)[-slots]
                picks[loc]=(s>edge)+(s==edge)*(slots-sum(s>edge))/sum(s==edge)
            for name,h in sets.items():
                g=ix[h]
                y=arrays(g)[0]
                result.append([fold,name,n,len(g),y.sum(),y.mean(),len(set(dates[h])),len({k for i in g for k in DOC[i]['topics']}),
                    *[np.nanmedian(np.array([rec[i][k] for i in g],float)) for k in ['amount','duration','words','similarity']],
                    *[np.mean([rec[i][k] for i in g]) for k in ['priorI','generic']],
                    *np.percentile(p[h],[10,50,90]),p[h].mean(),np.mean((p[h]-y)**2),picks[h].sum(),picks[h]@y])
            for name,keep in [('concentration',~np.isin(codes,list(common))),('topic',~special)]:
                if keep.all() or not keep.any(): continue
                g=score(ix[keep],p[keep])
                sens.append([fold,name,n,len(common),sum(keep),g['months'],g['brier'],g['lift'],g['precision10']])
    raw=pq.read_table(AWARDS,columns=['Company','UEI','Duns','start','end','Award Amount','Phase','Topic Code','Program','Agency'],
        filters=[('Topic Code','=','AF183-005'),('start','<',date(2019,1,1)),('Phase','=','Phase I')]).to_pylist()
    raw=[a for a in raw if a['Program']=='SBIR' and 'Defense' in a['Agency']]
    return dict(cohorts=result,sensitivity=sens,raw=[len(raw),len({a['Company'] for a in raw}),len({a['UEI'] for a in raw if a['UEI']})],
                eligible=[len({R[i]['firm'] for i in SETS['2018'] if 'AF183-005' in DOC[i]['topics']})])


def standardize():
    data=get('decomp')
    rows=[]
    for n in data['2017']:
        a,b=[data[y][n] for y in ['2017','2018']]
        def w(d,k):
            return d['by'][k]['n']/d['metrics']['n']
        groups=['Air Force','Army','Navy','Other']
        ratios=[w(a,k)/w(b,k) for k in groups]
        for metric in ['rate','brier','loss']:
            old,new=[z['metrics'][metric] for z in [a,b]]
            standard=sum(w(a,k)*b['by'][k][metric] for k in groups)
            rows.append([n,metric,old,new,standard,new-standard,standard-old,min(ratios),max(ratios)])
    return rows


if __name__=='__main__':
    timed('readiness',readiness)
    timed('program',focus)
    timed('standard',standardize)

"""Numerical features with explicit nulls and event-time lookbacks."""
from collections import Counter
from math import sin,cos,pi,log,log1p,sqrt,exp,fsum
from statistics import median
from datetime import date
from time import perf_counter
from ..company import eom,HISTORY,limit


def div(a,b):
    return a/b if b>0 else None


def weight(days,half):
    if days<0 or half<=0:
        raise ValueError('Invalid decay interval')
    return exp(-log(2)*days/(30.436875*half))


def entropy(counts):
    if any(n<0 for n in counts):
        raise ValueError('negative count')
    total=sum(counts)
    return -sum(n/total*log(n/total) for n in counts if n) if total else None


def quarter(t):
    return t.year*4+(t.month-1)//3


def calendar_features(t):
    m=t.month
    return dict(month_sin=sin(2*pi*m/12),month_cos=cos(2*pi*m/12),
                trend_month=(t.year-HISTORY.year)*12+m-1,fiscal_q=((m-10)%12)//3+1,
                fiscal_remaining=(9-m)%12)


def dispersion(values):
    if len(values)<2:
        return None
    mean=sum(values)/len(values)
    return sqrt(fsum((x-mean)**2 for x in values)/(len(values)-1))


def concentration(events,origin):
    known=[e for e in events if e.branch]
    counts=Counter(e.branch for e in known)
    dollars=Counter()
    for e in known:
        dollars[e.branch]+=e.usd
    result={'branch_n':len(counts) if known else None}
    for prefix,c in [('count',counts),('usd',dollars)]:
        total=sum(c.values())
        result[prefix+'_hhi']=sum((x/total)**2 for x in c.values()) if total else None
        result[prefix+'_maxshare']=max(c.values())/total if total else None
    result['origin_share']=div(sum(counts[b] for b in origin),len(known)) if origin else None
    result['origin_new']=int(bool(origin-set(counts))) if known and origin and len(known)==len(events) else None
    result['origin_usd']=sum(dollars[b] for b in origin) if known and origin else None
    return result


def visible_cohort(cut,events,uncertain):
    if any(e.phase=='ii' for e in events):
        return 'established'
    if uncertain or cut<limit(HISTORY,84):
        return 'unknown'
    return 'emerging'


def compute(t,events,origin,trigger_n,delay,cfg,doubt=date.max,conflict=date.max,timers=None):
    from .history import through
    if t!=eom(t) or delay<0:
        raise ValueError('Expected month-end and nonnegative delay')
    cut=eom(t,-1-delay)
    history=through(events,cut)
    bad=conflict<=cut
    cohort=visible_cohort(cut,history,doubt<=cut)
    if bad:
        history=[]
        cohort='unknown'
    start=perf_counter()
    families={}
    def finish(group,values):
        nonlocal start
        families[group]=values
        now=perf_counter()
        if timers is not None:
            timers[group]+=now-start
        start=now
    byphase={k:[e for e in history if e.phase==k] for k in ('i','ii','direct')}
    base=[e for e in history if e.phase!='direct']
    amounts=[e.usd for e in base]
    n=len(base)
    total=sum(amounts)
    phase2=sum(e.usd for e in byphase['ii'])
    f0=calendar_features(t)
    f0.update(trigger_n=trigger_n,prior_ii=None if cohort=='unknown' else int(cohort=='established'))
    finish('F0',f0)
    f1=dict(i_n=len(byphase['i']),ii_n=len(byphase['ii']),direct_n=len(byphase['direct']),
            n=n,usd=total,i_usd=total-phase2,ii_usd=phase2,mean_usd=div(total,n),
            median_usd=median(amounts) if n else None,min_usd=min(amounts,default=None),
            max_usd=max(amounts,default=None),ii_share=div(len(byphase['ii']),n),
            ii_usd_share=div(phase2,total),active_fy=len({e.day.year+(e.day.month>=10) for e in base}),
            active_months=len({(e.day.year,e.day.month) for e in base}),
            active_quarters=len({quarter(e.day) for e in base}))
    windows={}
    for w in cfg['windows']:
        boundary=eom(cut,-w)
        windows[w]=[e for e in base if e.day>boundary] if boundary>=eom(HISTORY,-1) else None
        z=windows[w]
        f1['n_'+str(w)]=len(z) if z is not None else None
        f1['usd_'+str(w)]=sum(e.usd for e in z) if z is not None else None
    finish('F1',f1)
    gaps=[(b.day-a.day).days for a,b in zip(base,base[1:])]
    span=(base[-1].day-base[0].day).days if n else None
    f2=dict(tenure_days=span,gap_mean=div(sum(gaps),len(gaps)),gap_median=median(gaps) if gaps else None,
            gap_sd=dispersion(gaps),gap_max=max(gaps,default=None))
    for key,seq in [('i',byphase['i']),('ii',byphase['ii']),('any',base)]:
        f2['last_'+key+'_days']=(t-seq[-1].day).days if seq else None
        if key!='i':
            f2['first_'+key+'_days']=(t-seq[0].day).days if seq else None
    for half in cfg['half_lives']:
        weights=[weight((t-e.day).days,half) for e in base]
        count=sum(weights)
        two=sum(w for e,w in zip(base,weights) if e.phase=='ii')
        for k,v in [('n',count),('ii',two),('i',sum(w for e,w in zip(base,weights) if e.phase=='i')),
                    ('usd',sum(w*e.usd for e,w in zip(base,weights)))]:
            f2[f'decay_{k}_{half}']=v
        if half==12:
            f2['decay_origin_usd_12']=sum(w*e.usd for e,w in zip(base,weights)
                                         if e.branch in origin) if origin else None
    for k in ('delta_n','delta_ii','delta_usd','delta_log_usd','recent_usd_share','annual_ratio',
              'accel_n','accel_usd','annual_n','annual_ii'):
        f2[k]=None
    if windows[24] is not None:
        a,b=f1['n_12'],f1['n_24']-f1['n_12']
        u,v=f1['usd_12'],f1['usd_24']-f1['usd_12']
        f2.update(delta_n=a-b,delta_ii=2*sum(e.phase=='ii' for e in windows[12])-sum(e.phase=='ii' for e in windows[24]),
                  delta_usd=u-v,delta_log_usd=log1p(u)-log1p(max(0,v)),recent_usd_share=div(u,total))
        if windows[36] is not None:
            f2.update(accel_n=a-2*b+f1['n_36']-f1['n_24'],accel_usd=u-2*v+f1['usd_36']-f1['usd_24'])
        if windows[60] is not None:
            f2.update(annual_ratio=div(a*4,f1['n_60']-a),annual_n=f1['n_60']/5,
                      annual_ii=sum(e.phase=='ii' for e in windows[60])/5)
    finish('F2',f2)
    sd=dispersion(amounts)
    f3=dict(sd_usd=sd,mad_usd=None,iqr_usd=None,cv_usd=None)
    if n>=2:
        f3['mad_usd']=median(abs(x-f1['median_usd']) for x in amounts)
    if n>=4:
        from statistics import quantiles
        qs=quantiles(amounts,method='inclusive')
        f3.update(iqr_usd=qs[2]-qs[0],cv_usd=div(sd,f1['mean_usd']))
    for k in ('i','ii'):
        f3[k+'_sd_usd']=dispersion([e.usd for e in byphase[k]])
    qend=quarter(cut)-int(cut.month%3!=0)
    complete=qend-7>=quarter(HISTORY)
    quarters=[0.0]*8
    occupied=set()
    for e in base:
        pos=qend-quarter(e.day)
        if 0<=pos<8:
            occupied.add(pos)
            quarters[pos]+=e.usd
    f3.update(quarter_sd_usd=dispersion(quarters) if complete else None,
              inactive_q_share=1-len(occupied)/8 if complete else None)
    finish('F3',f3)
    f4=concentration(base,origin)
    recent=concentration(windows[24] or [],origin)
    for key in ['count_hhi','usd_hhi']:
        f4[key+'_24']=recent[key]
    f4['hhi_shift']=recent['count_hhi']-f4['count_hhi'] if recent['count_hhi'] else None
    finish('F4',f4)
    if bad or cut<HISTORY:
        for group in ('F1','F2','F3','F4'):
            families[group]=dict.fromkeys(families[group])
    return families,cohort,cut

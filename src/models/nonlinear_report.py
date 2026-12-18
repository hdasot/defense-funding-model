"""Aggregate 5A research tables and SVG, excluding individual scores."""
from .nonlinear_eval import *
from .phase4c_report import table,fmt,FIG,REPORT
from sklearn.metrics import roc_curve,precision_recall_curve


def data(name):
    return json.loads((STORE/(name+'.json')).read_text())


def draw(file,title,subtitle,panels):
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 485"><title>{title}</title>',
         '<rect width="100%" height="100%" fill="#f8fafc"/><g font-family="Arial,sans-serif" fill="#173049">']
    def label(x,y,s,size=14,color='#173049'):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{s}</text>')
    label(25,34,title,24)
    label(25,60,'Retrospective development   /   '+subtitle,16)
    for j,(caption,series,limits) in enumerate(panels):
        x0=72+535*j
        label(x0,101,caption,18)
        low,high=limits
        for i in range(5):
            y=400-65*i
            label(x0-54,y+5,f'{low+(high-low)*i/4:.3f}')
            svg.append(f'<path d="M{x0} {y}h427" stroke="#d5dee6"/>')
        for i,(name,values) in enumerate(series.items()):
            color=['#07695e','#be521e','#3155aa','#92357a','#665523','#39778d','#556070'][i%7]
            label(x0+i*70,465,name,13,color)
            points=[]
            for k,(x,y) in enumerate(values):
                a=x0+427*x
                b=400-260*(y-low)/(high-low)
                points.append(f'{a:.2f},{b:.2f}')
                if len(values)<=15:
                    svg.append(f'<circle cx="{a}" cy="{b}" r="3" fill="{color}"/>')
            svg.append(f'<polyline points="{" ".join(points)}" stroke="{color}" stroke-width="2.2" fill="none"/>')
        for i in range(5): label(x0+106.75*i-6,429,str(i/4))
    (FIG/f'5a_{file}.svg').write_text('\n'.join(svg+['</g></svg>'])+'\n')


def bars(file,title,labels,panels):
    h=130+len(labels)*34
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 {h}"><title>{title}</title>',
         '<rect width="100%" height="100%" fill="#f8fafc"/><g font-family="Arial,sans-serif" font-size="15" fill="#183348">',
         f'<text x="24" y="34" font-size="23">{title}</text>',
         '<text x="24" y="61">Retrospective development   /   Fixed assessment 2017-18</text>']
    for i,label in enumerate(labels):
        svg.append(f'<text x="24" y="{121+i*34}">{label}</text>')
    for col,(caption,v) in enumerate(panels):
        x=165+col*450
        svg.append(f'<text x="{x}" y="92" font-weight="bold">{caption}</text>')
        neg=min(v)<0
        for i,z in enumerate(v):
            width=(155 if neg else 315)*z/max(map(abs,v))
            y=108+i*34
            color='#b54a25' if z<0 else ['#086960','#335ca0'][col]
            svg.append(f'<rect x="{x+155*neg+min(0,width)}" y="{y}" width="{abs(width)}" height="15" fill="{color}"/>')
            svg.append(f'<text x="{x+325}" y="{y+13}">{z:.4f}</text>')
    (FIG/f'5a_{file}.svg').write_text('\n'.join(svg+['</g></svg>'])+'\n')


def figures(s,annual,audit):
    ns=['M5','M10','Position']+NAMES
    def vals(k,g='primary'): return [s[n][g][k] for n in ns]
    bars('brier','Probability quality at first appearance',ns,[('Brier (lower is better)',vals('brier')),('Log loss (lower is better)',vals('loss'))])
    bars('screen','Monthly top tenth at first appearance',ns,[('Monthly precision',vals('precision10')),('Monthly lift',vals('lift'))])
    bars('groups','Company-balanced Brier by population',ns,[('Emerging',vals('brier','emerging')),('Established',vals('brier','established'))])
    bars('cost','Probability quality and single-row cost',NAMES,[('Brier',vals('brier')[-6:]),('Pipeline median ms',[audit[n]['1'][1][0] for n in NAMES])])
    families=list(audit['M20']['importance'])[:5]
    bars('importance','Brier increase after joint permutation',families,[(n,[audit[n]['importance'][k] for k in families]) for n in ['M20','M22']])
    def series(y): return list(zip(np.linspace(0,1,len(y)),y))
    draw('annual','Performance through time','0 = 2016, 0.5 = 2017, 1 = 2018',[
         (title,{n:series([a[n]['primary'][k] for a in annual]) for n in NAMES},bounds)
         for title,k,bounds in [('Brier','brier',(.18,.34)),('Top-decile lift','lift',(0,2.2))]])
    draw('reliability','Reliability by estimator','Horizontal predicted probability, vertical observed rate. Bin counts in tables.',[
        (title,{n:[(x,y) for count,x,y,w in s[n]['primary']['curve']] for n in subset}|{'Ideal':[(0,0),(1,1)]},(0,1))
        for title,subset in [('Forests and additive model',['M20','M21','M25']),('Boosting',NAMES[2:5])]])
    vi=D['blocks']['0'][1]
    j=primary(vi,DOC)
    y=arrays(vi)[0][j]
    p=predictions('0')
    selected=['M5','Position','M20','M22','M25']
    def curve(n,pr):
        a,b,_=(precision_recall_curve if pr else roc_curve)(y,p[n][j])
        return list(zip(b,a) if pr else zip(a,b))
    draw('roc','Discrimination at first appearance','465 companies, 219 positives',[
        (title,{n:curve(n,i) for n in selected},(0,1)) for i,title in enumerate(['ROC | false positive rate vs sensitivity','Recall vs precision'])])
    ice=np.array(audit['M20']['ice'])
    grid=audit['M20']['grid']
    def points(y):return list(zip(grid,y))
    smooth=audit['M25']['smooth']
    bounds=(min(map(min,smooth))-.02,max(map(max,smooth))+.02)
    draw('effects','24-month award percentile effects','Horizontal axis is position. Descriptive associations only.',[
         ('Forest probability and ICE quantiles',{'Mean':points(ice.mean(0)),'P10':points(np.quantile(ice,.1,axis=0)),'P90':points(np.quantile(ice,.9,axis=0))},(0,1)),
         ('GAM log-odds term and pointwise limits',dict(zip(['Term','Low','High'],map(points,smooth))),bounds)])


def clustered():
    vi=D['blocks']['0'][1]
    y,f,t=arrays(vi)
    scores=predictions('0')
    rows=[]
    for name,h in [('all',np.ones(len(y),bool)),('emerging',np.array([cohort(i) for i in vi]))]:
        firms,ix=np.unique(f[h],return_inverse=True)
        draws=np.random.default_rng(SEED).integers(len(firms),size=(2000,len(firms)))
        def losses(n):
            p=np.clip(scores[n][h],1e-12,1-1e-12)
            return [(p-y[h])**2,-np.log(np.where(y[h],p,1-p))]
        for n in NAMES:
            for metric,x,z in zip(['Brier','Loss'],losses(n),losses('M5')):
                d=np.bincount(ix,weights=x-z)/np.bincount(ix)
                rows.append([name,n,metric,len(firms),d.mean(),*np.percentile(d[draws].mean(1),[2.5,97.5])])
    return rows


def run():
    tables=['# Phase 5A | Retrospective development evidence','',
        'First-appearance estimates use fractional cutoff ties. Capture is pooled positive recall. Reach is selected rows divided by available rows. Simulation tables give distinct-company coverage separately. All rates are fractions. Missing estimates use a dash.']
    audit={n:data(f'audit-{n}-C') for n in NAMES}
    folds=[data('eval'+f) for f in FOLDS]
    s=folds[0]['scores']
    fields='n hits rate mean brier loss roc ap offset slope ece precision10 pooled capture lift slots reach lo hi extreme'.split()
    for fold,rec in zip(FOLDS,folds):
        table(tables,'First eligible emerging | '+fold,'Model '+' '.join(fields),
              [[n,*[v['primary'].get(k) for k in fields]] for n,v in rec['scores'].items()])
        def ci(v):return f'{v[0]:+.5f} [{v[1]:+.5f}, {v[2]:+.5f}]'
        table(tables,'Paired 95% differences | '+fold,'Contrast Brier TimeBrier Loss TimeLoss Precision Lift',
              [[n,*map(ci,v.values())] for n,v in rec['paired'].items()])
    table(tables,'Paired firm-cluster differences from M5','Group Model Metric Firms Delta Low High',clustered())
    table(tables,'Annual range | population SD over three years','Model WorstBrier SD MinLift SD',
          [[n,max(b),np.std(b),min(l),np.std(l)] for n in NAMES+['M5','M10']
           for b,l in [tuple([a['scores'][n]['primary'][k] for a in folds[1:]] for k in ['brier','lift'])]])
    table(tables,'Cohorts | obs uses row weights, train is in sample','Fold Model Group N Hits Rate Mean Brier Loss ROC AP Offset Slope ECE Precision Lift',
          [[fold,n,k,*[r.get(a) for a in fields[:11]+['precision10','lift']]] for fold,rec in zip(FOLDS,folds)
           for n,g in rec['scores'].items() for k,r in g.items() if k!='primary'])
    table(tables,'Fixed primary reliability | nonempty tenths','Model N Predicted Observed Mass',
          [[n,*v] for n,g in s.items() for v in g['primary']['curve']])
    def pol(n):
        if n=='Position':return json.loads((RUN/'Position-policy.json').read_text())['results']
        if n in ['M3','M5','M9','M10']:return json.loads((directory()/(n+'-policy.json')).read_text())
        return data(n+'-policy')
    table(tables,'100 seeded policy allocations | means','Model Policy Months Pool Slots Hits Firms Coverage Precision Lift Recall Pooled Repeat Top5 Max HHI Events Positives FirstEvents',
        [[n,k,*r] for n in REF+NAMES for k,r in pol(n).items()])
    table(tables,'Fit and storage | first use pays feature assembly','Job Inputs Width Features_s Fit_s CPU_s Wall_s Peak_MiB Bytes',
          [[key(job),*[a[k] for k in ['inputs','width','gen','fit','cpu','seconds','peak','size']]] for job in jobs() for a in [load5(job)]])
    table(tables,'Inference | milliseconds and median pipeline rows per second','Model Block Batch Est50 Est95 Est99 Pipe50 Pipe95 Pipe99 Rows/s',
          [[n,k,b,*a,*v,int(b*1000/v[0])] for k in 'CD' for n in (NAMES if k=='C' else NAMES[2:5])
           for b in [1,10,100,1000] for a,v in [data(f'audit-{n}-{k}')[str(b)]]])
    table(tables,'Permutation | Brier change','Model '+' '.join(audit['M20']['importance']),
          [[n,*r['importance'].values()] for n,r in audit.items()])
    table(tables,'Native diagnostics | original input columns only','Model Feature Importance',
          [[n,*v] for n,r in audit.items() for v in r['native']])
    table(tables,'XGBoost full company-balanced learning curve','Trees Training Validation',audit['M23']['learning'])
    (REPORT/'phase_5a_tables.md').write_text('\n'.join(tables)+'\n',encoding='utf8')
    figures(s,[r['scores'] for r in folds[1:]],audit)
    save(STORE/'manifest.json',dict(hash=HASH,versions=VERS,plan=digest(PLAN5),
        sources={str(p):digest(p) for p in Path('src/models').glob('nonlinear*.py')},
        files={p.name:digest(p) for p in STORE.iterdir() if p.name!='manifest.json'}))


if __name__=='__main__':
    run()

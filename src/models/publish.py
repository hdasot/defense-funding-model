"""Aggregate development exhibits, no firm identifiers."""
from .evaluate import *
from sklearn.metrics import roc_curve
from html import escape


def publish():
    d,out=setup()
    a=json.loads((out/'evaluation/summary.json').read_text())
    b=json.loads((out/'bench.json').read_text())
    bench=b['models']
    models={k:a[v['tag']] for k,v in bench.items()}
    names=['M0','M1','M1freq','M2','M3','M4','M5','M6']
    va=[d['rows'][i] for i in d['blocks']['0'][1]]
    y=np.array([r['y'] for r in va])
    f=np.array([r['firm'] for r in va])
    t=np.array([r['origin'] for r in va])
    w=weights(f)
    preds={n:np.array(json.loads((out/(models[n]['tag']+'.json')).read_text())['predictions']) for n in names}
    report=['# Development results | 2017-18','',
            'All main rows train on 4,081 origins and assess 2,235. Firm-weighted metrics except monthly top-decile lift. Fit and warm single-row latency in ms, batch throughput in rows/s, cumulative process peak in MiB and pipeline size in KiB. M1 uses experience, M1freq also uses II count. M2 is diagnostic.','',
            '|Model|Inputs|Fit weights|C / L1|Brier|Loss|ROC|AP|Slope|ECE|Emerging Brier|Lift|Fit ms|P50|P95|Rows/s|Peak|KiB|',
            '|'+'---|'*18]
    for n in names:
        m=models[n]
        u=m['all']
        g=bench[n]
        p,q,_=g['ms']['1']
        slope=round(u['slope'],3) if 'slope' in u else 'NA'
        report.append(f"|{n}|{len(m['cols']) or {'M0':0,'M1':1,'M1freq':2}.get(n)}|{'firm' if m['balanced'] else 'row'}|{m['C']+'/'+str(m['ratio']) if m['cols'] else '-'}|{u['brier']:.5f}|{u['loss']:.4f}|{u['roc']:.3f}|{u['ap']:.3f}|{slope}|{u['ece']:.3f}|{m['emerging']['brier']:.4f}|{u['lift']:.3f}|{1000*m['seconds']:.2f}|{p:.4f}|{q:.4f}|{g['throughput']:.0f}|{m['peak']:.0f}|{m['size']/1024:.2f}|")
    report+=['','## M5 sensitivity by population','','|Population|Rows|Hits|Brier|ROC|','|---|---|---|---|---|']
    for k,v in models['M5'].items():
        if isinstance(v,dict) and 'brier' in v:
            report.append(f"|{k}|{v['n']}|{v['hits']}|{v['brier']:.4f}|{v['roc']:.3f}|")
    report+=['','## Controlled additions and removals','','Equal-firm training, C = 0.1. Lift uses emerging monthly top deciles.','',
             '|Panel|Brier|Loss|Emerging Brier|Lift|Fit ms|','|---|---|---|---|---|---|']
    for m in a.values():
        if m['fold']==m['lag']=='0' and m['balanced'] and m['C']=='0.1' and m['ratio']==0:
            report.append(f"|{m['name']}|{m['all']['brier']:.5f}|{m['all']['loss']:.4f}|{m['emerging']['brier']:.4f}|{m['emerging']['lift']:.3f}|{1000*m['seconds']:.2f}|")
    report+=['','## M5 standardized effects','','A one-standard-deviation increase after preprocessing. Interpret jointly. The three annual columns use the prespecified rolling configuration.','',
             '|Input|Fixed beta|Odds ratio|2016|2017|2018|','|---|---|---|---|---|---|']
    for k,v in sorted(models['M5']['coef'].items(),key=lambda x:-abs(x[1])):
        report.append(f'|{k}|{v:.3f}|{np.exp(v):.3f}|'+''.join(f"{a[str(year)+'_0_M5_1_0.1_0.5']['coef'].get(k,0):.3f}|" for year in range(2016,2019)))
    report+=['',f"Fixed intercept {models['M5']['intercept']:.4f}."]
    # Persistence and concentration of repeated monthly picks.
    for label,j in [('all',np.ones(len(y),bool)),('emerging',np.array([r['0']['cohort']=='emerging' for r in va]))]:
        picks=[]
        for month in sorted(set(t)):
            ids=np.flatnonzero(j&(t==month))
            picks.extend(ids[np.argsort(-preds['M5'][ids])[:int(np.ceil(len(ids)/10))]])
        report+=['',f'M5 {label} top-decile concentration diagnostic, breaking ties by ordinal only for counting firms. {len(picks)} seats across {len(set(f[picks]))} firms, maximum {max(Counter(f[picks]).values())} appearances.']
    Path('reports/phase_4a_tables.md').write_text('\n'.join(report)+'\n')
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="1700" viewBox="0 0 1120 1700"><rect width="100%" height="100%" fill="#f1f5f8"/>']
    def text(x,y,s,size=14,color='#182f49'):
        svg.append(f'<text x="{x}" y="{y}" font-family="Segoe UI,Arial" font-size="{size}" fill="{color}">{escape(str(s))}</text>')
    text(36,45,'Defense funding | Development validation   2017–18',28)
    colors={'M1freq':'#99501d','M3':'#1463aa','M5':'#007567','M6':'#7846ad'}
    for i,(n,color) in enumerate(colors.items()): text(40+i*115,78,n,17,color)
    text(535,78,'Equal firm weights unless marked monthly • Research only')
    def card(i,title):
        x=28+i%2*540
        y=100+i//2*318
        svg.append(f'<rect x="{x}" y="{y}" width="522" height="304" rx="10" fill="white"/>')
        text(x+20,y+30,title,18)
        return x+55,y+250
    for j,title in enumerate(['Brier score   /   lower is better','ROC   /   true vs false positive rate','Precision vs recall','Calibration   /   observed vs predicted','Brier by history   /   emerging vs established','Monthly emerging lift   /   top share','M5   /   standardized coefficients','M5 Brier   /   historical delay in months','Brier vs warm latency (ms)','Brier vs serialized size (KiB)']):
        x,y0=card(j,title)
        if j in [0,4,6]:
            items=list(sorted(models['M5']['coef'].items(),key=lambda z:-abs(z[1])))[:8] if j==6 else [(n,models[n]['all']['brier']) for n in names]
            for i,(n,v) in enumerate(items):
                yy=y0-186+27*i
                text(x-35,yy,n,12)
                if j==4:
                    for h,k in enumerate(['emerging','established']):
                        val=models[n][k]['brier']
                        text(x+135+h*150,yy,f'{val:.4f}',15,['#1463aa','#007567'][h])
                    continue
                width=abs(v)*140 if j==6 else 245*v/.25
                xx=x+(213 if j==6 else 70)
                col=colors.get(n,'#456581') if j==0 else ('#99501d' if v<0 else '#007567')
                svg.append(f'<rect x="{xx}" y="{yy-11}" width="{width}" height="12" fill="{col}"/>')
                text(x+390,yy,f'{v:.4f}',12)
            continue
        lo,hi=(0,1) if j<5 else (0,2) if j==5 else (.20,.225)
        xmax={5:100,7:6,8:5,9:12}.get(j,1)
        def pos(a,b): return x+415*a/xmax,y0-195*(b-lo)/(hi-lo)
        for g in range(5):
            xx,yy=pos(xmax*g/4,lo+(hi-lo)*g/4)
            svg.append(f'<path d="M{x} {yy}h415" stroke="#dbe4eb"/>')
            text(x-46,yy+4,f'{lo+(hi-lo)*g/4:.3f}',11)
            text(xx-5,y0+20,f'{xmax*g/4:g}',12)
        if j in (1,3): svg.append(f'<path d="M{x} {y0}l415 -195" stroke="#8796a6" stroke-dasharray="5 5"/>')
        for n,color in colors.items():
            p=preds[n]
            m=models[n]
            if j==1: points=list(zip(*roc_curve(y,p,sample_weight=w)[:2]))
            if j==2:
                u,v,_=precision_recall_curve(y,p,sample_weight=w)
                points=list(zip(v,u))
            if j==3: points=[(a,b) for count,a,b,mass in json.loads((out/'evaluation'/(m['tag']+'.json')).read_text())['all']['curve']]
            if j==5:
                s=json.loads((out/'evaluation'/(m['tag']+'.json')).read_text())['emerging']['screens']
                points=[(100*k,np.mean([v[str(k)][1] for v in s.values() if v[str(k)][1]!=None])) for k in [.05,.1]]+[(100,1)]
            if j==7:
                if n!='M5': continue
                points=[(0,m['all']['brier'])]+[(int(k),v['brier']) for k,v in bench[n]['shift'].items() if k!='slow']
            if j>=8: points=[(bench[n]['ms']['1'][0] if j==8 else m['size']/1024,m['all']['brier'])]
            coords=[pos(a,b) for a,b in points]
            path=' '.join(f'{a:.1f},{b:.1f}' for a,b in coords)
            svg.append(f'<polyline points="{path}" stroke="{color}" stroke-width="2" fill="none"/>')
            if j>=3:
                for a,b in coords: svg.append(f'<circle cx="{a}" cy="{b}" r="4" fill="{color}"/>')
    Path('reports/figures/validation.svg').write_text(''.join(svg)+'</svg>',encoding='utf8')


if __name__=='__main__':
    publish()

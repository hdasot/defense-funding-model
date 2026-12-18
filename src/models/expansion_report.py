"""Only aggregate results are rendered. Never expose the observation cache."""
from .expansion_compare import *
from .nonlinear_eval import primary,DOC
from .phase4c_report import table,FIG,REPORT


def common(rows,root):
    path=root/'common.json'
    if path.exists():return read(path)
    output=[]
    for year in ['2016','2017','2018']:
        vi=D['blocks'][year][1]
        fixed=cached(year)
        for mode in ['canonical']+DRIVERS:
            if mode!='canonical':
                d=read(root/f'{year}-{mode}.json')
                ix={(rows[i]['firm'],rows[i]['origin']):j for j,i in enumerate(d['vi'])}
                order=[ix[R[i]['firm'],R[i]['origin']] for i in vi]
                assert all(rows[d['vi'][j]]['y']==R[i]['y'] for i,j in zip(vi,order))
            for n in CANDIDATES[1:]:
                p=fixed[n] if mode=='canonical' else np.array(d['models'][n]['p'])[order]
                for label,mask in [('first',primary(vi,DOC)),('emerging',[R[i]['0']['cohort']=='emerging' for i in vi])]:
                    a=[dict(R[i],first=DOC[i]['first']) for i,b in zip(vi,mask) if b]
                    g=scores(a,p[mask])
                    once=policies(a,p[mask])['once'] if label=='emerging' else None
                    output.append([year,mode,n,label,len(a),g['brier'],g['roc'],g['precision10'],g['lift'],
                                   *([once[i] for i in [4,5,6,7,9]] if once else [None]*5)])
    save(path,output)
    return output


def panels(key,title,labels,series):
    height=135+37*len(labels)
    elements=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 {height}"><title>{title}</title>',
              '<rect width="100%" height="100%" fill="#f8fafc"/><g font-family="Arial,sans-serif" fill="#153349" font-size="15">',
              f'<text x="24" y="33" font-weight="bold" font-size="23">{title}</text>',
              '<text x="24" y="59">Retrospective development   /   DoD SBIR   /   annual cohorts</text>']
    for i,k in enumerate(labels):
        elements.append(f'<text x="24" y="{124+37*i}">{k}</text>')
    for j,(caption,values,limit) in enumerate(series):
        x=134+450*j
        color=['#036c65','#355798'][j]
        elements.append(f'<text x="{x}" y="91" font-weight="bold">{caption}</text>')
        for i,v in enumerate(values):
            y=110+i*37
            elements.append(f'<rect x="{x}" y="{y}" width="319" height="16" fill="#e3ebf0"/>')
            elements.append(f'<rect x="{x}" y="{y}" width="{319*v/limit}" height="16" fill="{color}"/>')
            elements.append(f'<text x="{x+332}" y="{y+14}">{v:,.3f}</text>')
    (FIG/f'5b2_{key}.svg').write_text('\n'.join(elements+['</g></svg>'])+'\n')


def render():
    rows=load()
    root=directory5()
    c=read(root/'comparison.json')
    common_rows=common(rows,root)
    q=read(HOME/'quality.json')
    results=[read(root/f'evaluation{year}.json') for year in YEARS]
    g,p,windows,contrasts=[sum([r[k] for r in results],[]) for k in ['groups','picks','windows','contrasts']]
    lines=['# Historical expansion | Development tables','',
           'See [definitions](../docs/historical_coverage_methodology.md) and [comparability](../docs/lookback_comparability.md). Rates are fractions. Extended uses 2007 onward, recent and seven use 2011 onward. M1freq is the frequency baseline. Missing estimates are dashes.']
    table(lines,'Award-year quality | deduplicated counts','Year Phase Rows StandardII Firms Months NoUEI NoDuns Conflict MissingDate OtherBad ExactDup Reused P10 P50 P90 Blank NoTopic',
          [[v[k] for k in list(v)[:13]]+v['amount']+[v['blank'],v['noTopic']] for v in q])
    table(lines,'Composition | missing values grouped under NA','Year Phase Field Categories Largest Count Share Second Count Third Count',
          [[v['year'],v['phase'],k,len(v[k]),a,x,x/v['n'],b,y,d,z] for v in q for k in ['branches','sol']
           for (a,x),(b,y),(d,z) in [(Counter(v[k]).most_common(3)+[('-',0)]*3)[:3]]])
    table(lines,'Start-year research observations','Year Rows Firms FirstEmerging Positive Negative ExcludedOutcome',
          [[y,len(a),len({r['firm'] for r in a}),sum(indicators(a,'36')['discovery']),sum(r['y'] for r in a),
            sum(1-r['y'] for r in a),missing.get(str(y),0)] for missing in [read(HOME/'bank.json')['excluded']]
           for y in range(2007,2019) for a in [[r for r in rows if r['origin'][:4]==str(y)]]])
    table(lines,'Matched cohort changes | reset uses 2011 first clock',
        'Year Ref Shared Firms Established Emerging ShortEmerging LostRows LostFirms ShareShort ShareEstablished OldFirst NewFirst Removed Added ResetFirst ResetDiff OldHits NewHits Changed LostHits',c['changes'])
    table(lines,'Matched feature distributions | before estimator transforms',
          'Feature Null36 Mean36 Median36 P90_36 Null84 Mean84 Median84 P90_84 Changed',c['features'])
    table(lines,'Predictions versus canonical | matched keys','Year Mode Model Group N MAE Spearman',c['ranks'])
    table(lines,'Original annual eligibility and cohort definitions','Year Mode Model Group N Brier ROC Precision Lift OnceFirms Coverage PrecisionOnce LiftOnce PooledOnce',common_rows)
    table(lines,'Temporal cutoffs | intervening months excluded from fitting',
          'Year Mode TrainFrom TrainTo Rows Firms Hits EvaluationFrom EvaluationTo Rows',windows)
    table(lines,'Annual probability and exact fractional screening',
          'Year Mode Model Group N Firms Hits Rate Mean Brier Loss ROC AP CITL Slope Precision Pooled Capture Lift Slots',g)
    table(lines,'Seeded tie allocations | averages over up to 100 seeds',
          'Year Mode Model Group Policy Months Pool Slots Hits Firms Coverage Precision Lift Recall Pooled Repeat Top5 Max HHI',p)
    table(lines,'Paired contrasts on identical three-year groups | 95% limits',
          'Year Contrast Model Group N MAE Spearman Brier Low High Lift Low High',contrasts)
    summary=[]
    for group in ['discovery','emerging','established','all']:
        for n in CANDIDATES:
            a=[r for r in g if r[1:4]==['extended',n,group]]
            b,l=[[r[k] for r in a] for k in [9,18]]
            once=[r for r in p if r[1:5]==['extended',n,group,'once']]
            summary.append([group,n,np.mean(b),np.std(b),max(b),YEARS[np.argmax(b)],np.mean(l),np.std(l),
                min(l),YEARS[np.argmin(l)],sum(x<1-1e-10 for x in l),sum(x[-2]<a0[-2]-1e-10 for x,a0 in zip(a,[r for r in g if r[1:4]==['extended','M1freq',group]])),
                np.mean([r[11] for r in once]),np.mean([r[12] for r in once]),min(r[12] for r in once)])
    table(lines,'Annual stability | seven equal years','Group Model Brier SD WorstBrier Year MeanLift SD MinLift Year Below1 BelowM1 OncePrecision OnceLift MinOnce',summary)
    table(lines,'Future calibration support | counts only','Group Stage Start End Months Rows Firms Hits AssumedNoEvent RepeatedFirms PriorFirms LastReady',c['support'])
    table(lines,'Model timing | single-row milliseconds','Year Mode Model FitSeconds P50 P95 P99',
         [[y,mode,n,m['fit'],*m['ms']] for y,mode,*_ in windows for n,m in read(root/f'{y}-{mode}.json')['models'].items()])
    (REPORT/'phase_5b2_tables.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    panels('coverage','Historical identifier coverage',range(2004,2011),[(name,[1-v['noUEI']/v['n'] for v in q if v['phase']==k],1) for name,k in [('Phase I usable UEI share','i'),('Phase II usable UEI share','ii')]])
    panels('annual','First-appearance monthly lift | three-year history',YEARS,[(label,[r[18] for r in g if r[1:4]==['extended',n,'discovery']],2.2) for n,label in [('M20','Random Forest'),('M22','Histogram gradient boosting')]])
    panels('lookback','Short-window emerging rows previously established',range(2011,2019),
           [(label,[r[9] for r in c['changes'] if r[1]==k and r[0]!='all'],1) for label,k in [('Versus canonical','canonical'),('Versus strict 84 months','84')]])
    save(root/'manifest.json',dict(source={str(f):digest(f) for f in [*Path('src/models').glob('expansion*.py'),*Path('src/features').glob('early*.py'),PLANFILE]},
         files={str(f.relative_to(HOME)):digest(f) for f in [*HOME.glob('*.json'),*root.glob('*.json')] if f.name!='manifest.json'}))


if __name__=='__main__':
    render()

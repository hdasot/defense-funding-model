"""Render aggregate tables and figures only."""
from .phase4c import *
from html import escape

REPORT=Path('reports')
FIG=REPORT/'figures'


def read(name):
    return json.loads((RUN/(name+'.json')).read_text())


def fmt(v):
    if v is None: return '-'
    if isinstance(v,float): return f'{v:.5f}'.rstrip('0').rstrip('.')
    return str(v)


def table(lines,title,header,rows):
    fields=header.split()
    lines.extend(['','## '+title,'','|'+'|'.join(fields)+'|','|'+'---|'*len(fields)])
    for row in rows:
        assert len(row)==len(fields),row
        lines.append('|'+'|'.join(map(fmt,row))+'|')


def chart(name,title,subtitle,panels,labels):
    width=1050
    h=136+len(labels)*35
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {h}" role="img"><title>{escape(title)}</title>',
         '<rect width="100%" height="100%" fill="#f8fafc"/><g font-family="Arial,sans-serif" fill="#142e48">']
    def label(x,y,s,size=15,weight=400):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}">{escape(str(s))}</text>')
    label(24,33,title,23,700)
    label(24,59,subtitle)
    for j,s in enumerate(labels):
        label(24,121+j*35,s,15,600)
    for col,(caption,values) in enumerate(panels):
        x=195+col*420
        label(x,90,caption,15,700)
        limit=max(max(map(abs,values)),.00001)
        negative=min(values)<0
        zero=x+(150 if negative else 0)
        for j,v in enumerate(values):
            y=108+j*35
            w=(146 if negative else 295)*v/limit
            color='#aa4928' if v<0 else ('#096c68' if col==0 else '#34599a')
            out.append(f'<rect x="{min(zero,zero+w)}" y="{y}" width="{abs(w)}" height="15" fill="{color}"/>')
            label(x+308,y+13,fmt(round(float(v),4)))
            if negative: out.append(f'<path d="M{zero} {y-4}v23" stroke="#132f45"/>')
    out.append('</g></svg>')
    (FIG/f'4c_{name}.svg').write_text('\n'.join(out)+'\n')


def run():
    folds=read('analysis')['folds']
    base=folds['0']
    m=base['metrics']
    replay=read('replay')
    policies={}
    for n in m:
        policies[n]=read(n+'-policy')['results'] if n in CORE|CHECK else json.loads((directory()/(n+'-policy.json')).read_text())
    lines=['# Phase 4C | Development evidence','',
           'Shares use 0 to 1 units. Brier, log loss and calibration use equal company mass. Screening uses equal months. A dash means unavailable. Fixed diagnostics share the same 465 firms. Track B includes M15, National, DeptBudget, Lag2, Real, Count, Value, Recent and WithBudget.']
    fields='n hits mean rate brier loss roc ap offset slope ece precision10 lift'.split()
    for fold,a in folds.items():
        table(lines,'First eligible emerging | '+('fixed' if fold=='0' else fold),'Model '+' '.join(fields),
              [[n,*[v['primary'].get(k) for k in fields]] for n,v in a['metrics'].items()])
    table(lines,'Company-weighted sensitivity | Brier','Model '+' '.join(k+'('+str(q['n'])+')' for k,q in m['M5'].items()),
          [[n,*[v['brier'] for v in groups.values()]] for n,groups in m.items()])
    table(lines,'Reference coverage | available rows and median peer counts',
          'Fold Year Lag Rows P12 P24 P36 Similar Density Median12 Median24 Median36 Area ComponentGrowth TechGrowth Near',
          [[k,*r,*[None]*(15-len(r))] for k,v in folds.items() for r in v['coverage']])
    table(lines,'Exposure | mean mapped fraction conditional on any history',
          'Weight Available Mean FullyMapped FullyMappedPrimary',[[k,*v] for k,v in base['mapping'].items()])
    lines.extend(['','Differences subtract the second model. Cells give estimate [95% lower, upper]. Firm draws are paired on first appearances. Time columns and both screening metrics use circular three-month blocks.'])
    for fold,a in folds.items():
        def ci(x):
            return f'{x[0]:+.5f} [{x[1]:+.5f}, {x[2]:+.5f}]'
        table(lines,'Paired differences | '+fold,'Contrast Brier BrierTime Loss LossTime Precision Lift',
              [[k,*map(ci,v.values())] for k,v in a['comparisons'].items()])
    table(lines,'Compute | fixed validation','Model Train Inputs Fit_s CPU_s Wall_s Peak_MiB Bytes P50_ms P95_ms P99_ms Text50 Text95 Text99 Rows/s',
          [[n,r['train'],r['features'],r['fit'],r['cpu'],r['seconds'],r['peak'],r['size'],*r['ms'],*r.get('raw',[None]*3),r['batch']]
           for n in CORE|CHECK for r in [read('0-'+n)]])
    table(lines,'Replay | milliseconds for 1,000 rows and one raw origin',
          'Model Batch50 Batch95 Batch99 Raw50 Raw95 Raw99',
          [[n,*v,*replay['raw'].get(n,[None]*3)] for n,v in replay['batch'].items()])
    lines.extend(['','Policy simulations average 100 tie seeds. Group firms and observations precede policy filters. Pool and positives count remaining company-months. Coverage divides distinct selections by all group firms. Events count distinct subsequent awards among picks. FirstEvents counts distinct earliest awards. Max and HHI describe the distribution of selections.'])
    for group in ['emerging','all','established']:
        rows=[R[i] for i in D['blocks']['0'][1] if group=='all' or R[i]['0']['cohort']==group]
        table(lines,f"{group} screening | {len(set(r['firm'] for r in rows))} firms, {len(rows)} observations, {sum(r['y'] for r in rows)} positives",
              'Model Policy Months Pool Slots Hits Firms Coverage Precision Lift Recall Pooled Repeat Top5 Max HHI Events Positives FirstEvents',
              [[n,k,*p[group+'_'+k]] for n,p in policies.items() for k in POLICIES])
    (REPORT/'phase_4c_tables.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    names=['M5','M9','M10','M11',*CORE,'Position','NoTiming']
    def series(k): return [m[n]['primary'][k] for n in names]
    chart('first','First eligible emerging recipients','Fixed development | 465 firms, 219 events | M15 uses retrospective budgets',
          [('Brier score (lower is better)',series('brier')),('ROC area',series('roc'))],names)
    chart('reach','Emerging recipients selected once','2017-18 | monthly top tenth of remaining firms | coverage uses all emerging firms',
          [('Mean monthly lift',[policies[n]['emerging_once'][7] for n in names]),('Distinct firm coverage',[policies[n]['emerging_once'][5] for n in names])],names)
    chart('coverage','Component award percentile coverage','Fixed validation | 2,235 origins | at least ten comparable records',
          [(title,[sum(r[j] for r in base['coverage'] if r[1]==key) for j in [3,4,5]]) for title,key in [('Frozen','frozen'),('Dynamic','0')]],
          ['12 months','24 months','36 months'])
    contrasts=['M14-M5','M15-M5','M15-National','DeptBudget-Dept','M18-NoTiming','WithBudget-M18']
    chart('defense','Incremental funding context','First model minus second | retrospective except M14 and M18 timing comparisons',
          [(caption,[base['comparisons'][n][k][0] for n in contrasts]) for caption,k in [('Brier change (negative better)','brier'),('Lift change (positive better)','lift')]],contrasts)
    chart('calibration','Probability calibration','First appearance | observed rate 0.471 | slope target 1, mean error target 0',
          [('Mean predicted minus observed',[v-219/465 for v in series('mean')]),('Logistic calibration slope',series('slope'))],names)
    names=[*CORE,'Position','NoTiming']
    chart('cost','Screening performance and latency','Fixed development | cached model inputs | timing excludes historical bank construction',
          [('Monthly lift',series('lift')),('Median milliseconds per origin',[read('0-'+n)['ms'][0] for n in names])],names)


if __name__=='__main__':
    run()

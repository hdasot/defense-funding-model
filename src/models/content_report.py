"""Publish aggregate-only comparisons."""
from .content_eval import *


def run():
    dest=directory()
    def read(name): return json.loads((dest/(name+'.json')).read_text())
    a=read('eval0')
    lines=['# Research content | 2017–18 development validation','',
        'First eligible emerging companies. Intervals show paired Brier differences against M5 and calendar block lift. Negative differences favor the candidate. ROC and AP are discrimination metrics.','',
        '|Model|C|Brier|Difference 95%|Loss|ROC|AP|ECE|Precision %|Lift|Lift 95%|Rank correlation vs M5|Overlap %|',
        '|'+'---|'*13]
    for n,r in a.items():
        g=r['groups']['primary']
        lo,hi=r['brier_ci']
        l,h=r['lift_ci']
        rho=round(r['rho'],3) if r['rho']!=None else 'NA'
        lines.append(f"|{n}|{r['c']}|{g['brier']:.5f}|{lo:+.4f} to {hi:+.4f}|{g['loss']:.4f}|{g['roc']:.3f}|{g['ap']:.3f}|{g['ece']:.3f}|{100*g['precision10']:.1f}|{g['lift']:.3f}|{l:.2f} to {h:.2f}|{rho}|{100*r['overlap']:.1f}|")
    lines+=['','## Populations and Brier scores','','Hits are observed counts. Prevalence is equal-firm weighted. A firm can change history group.','',
        '|Subset|Rows|Firms|Hits|Prevalence %|M5|M7|M8|M10|M11|M12|M13|','|'+'---|'*12]
    for k,g in a['M5']['groups'].items():
        lines.append(f"|{k}|{g['n']}|{g['firms']}|{g['hits']}|{100*g['rate']:.1f}|"+''.join(f"{a[n]['groups'][k]['brier']:.4f}|" for n in ['M5','M7','M8','M10','M11','M12','M13']))
    lines+=['','## Rolling Brier | first eligible emerging','','|Year|N|Hits|M5|'+'|'.join(MAIN)+'|','|'+'---|'*11]
    for year in [2016,2017,2018]:
        annual=read('eval'+str(year))
        g=annual['M5']['groups']['primary']
        lines.append(f"|{year}|{g['n']}|{g['hits']}|"+''.join(f"{annual[n]['groups']['primary']['brier']:.4f}|" for n in ['M5']+MAIN))
    lines+=['','## Costs','','Fit = selected training milliseconds. P50/P95/P99 include raw text processing with precomputed structured and peer data, measured at C=1. Cached is scored-matrix P50. Batch throughput uses 1,000 precomputed rows. Size includes vectorizer and transformers. Process high water is cumulative.','',
           '|Model|Train|Hits|Fit ms|Raw P50|P95|P99|Cached ms|Rows/s|KiB|CPU s|Peak MiB|','|'+'---|'*12]
    for n in MAIN:
        m=read('model-0-'+n)
        b=next(v for v in m['models'] if v['c']==a[n]['c'])
        timing=m['timing']
        p,q,r=timing['text']
        size=b['size']+sum((dest/f"0_{m['pop']}_{k}.pkl").stat().st_size for k in m['keys']+(['safe'] if n=='M9' else []))
        lines.append(f"|{n}|{m['train']}|{m['hits']}|{b['fit']*1000:.1f}|{p:.3f}|{q:.3f}|{r:.3f}|{timing['one'][0]:.4f}|{1e6/timing['batch'][0]:.0f}|{size/1024:.1f}|{m['cpu']:.2f}|{m['peak']:.1f}|")
    lines+=['','## Screening simulations','','100 concrete tie allocations. Primary table above uses exact fractional ties. Pool and hits count eligible rows and positive candidates. Events counts distinct Phase II awards anywhere in selected windows. First events counts distinct earliest follow-ons. Top five and repeat are percentages of slots. Coverage uses all firms in the group.','']
    policies={n:read(n+'-policy') for n in ['M5','M3','M6']+MAIN}
    for group in ['emerging','all','established']:
        lines+=['### '+group.title(),'','|Model|Policy|Months|Pool|Hits|Slots|Selected hits|Firms|Coverage %|Monthly %|Lift|Recall %|Pooled %|Repeat %|Top five %|Max|HHI|Events|First events|','|'+'---|'*19]
        for n,v in policies.items():
            for k in POLICIES:
                m,o,s,h,u,c,p,l,r,w,rep,top,mx,hhi,ev,tot,fe=v[group+'_'+k]
                lines.append(f'|{n}|{k}|{m:.0f}|{o:.1f}|{tot:.1f}|{s:.1f}|{h:.1f}|{u:.1f}|{100*c:.1f}|{100*p:.1f}|{l:.3f}|{100*r:.1f}|{100*w:.1f}|{100*rep:.1f}|{100*top:.1f}|{mx:.1f}|{hhi:.4f}|{ev:.1f}|{fe:.1f}|')
        lines.append('')
    Path('reports/phase_4b_tables.md').write_text('\n'.join(lines),encoding='utf8')
    chart=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="670"><rect width="100%" height="100%" fill="#f6f8fb"/>']
    def label(x,y,t,size=16):
        chart.append(f'<text x="{x}" y="{y}" font-family="Segoe UI, sans-serif" font-size="{size}" fill="#142d45">{t}</text>')
    label(34,45,'First eligible emerging firms   /   2017–18 retrospective validation',26)
    label(34,79,'Lower Brier is better. Lift and precision use equal monthly weights. The reference line marks lift of one.')
    for x,title in [(34,'Model'),(165,'Brier'),(500,'Monthly lift'),(880,'Precision')]: label(x,132,title,19)
    chart.append('<path d="M650 145 V590" stroke="#9ba9b4" stroke-dasharray="4 4"/>')
    for j,n in enumerate(['M1freq','M3','M5']+MAIN):
        y=173+43*j
        g=a[n]['groups']['primary']
        label(34,y,n)
        for x,v,color in [(165,850*g['brier'],'#23649c'),(500,150*g['lift'],'#167a70')]:
            chart.append(f'<rect x="{x}" y="{y-14}" width="{v}" height="16" rx="3" fill="{color}"/>')
        label(410,y,round(g['brier'],4))
        label(800,y,round(g['lift'],2))
        label(880,y,f"{100*g['precision10']:.1f}%")
    label(34,630,'465 firms  •  24 months  •  Development estimates after tuning  •  No reserved test scores')
    Path('reports/figures/first_appearance.svg').write_text(''.join(chart)+'</svg>',encoding='utf8')


if __name__=='__main__':
    run()

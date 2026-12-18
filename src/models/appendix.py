"""Aggregate screening, timing and model-selection evidence."""
from .bench import *


def run():
    d,out=setup()
    a=json.loads((out/'evaluation/summary.json').read_text())
    b=json.loads((out/'bench.json').read_text())
    lines=['# Development appendix','',
           '2017-18 fixed validation. No reserved scores. Each screening period is a month. Precision and recall are averages over available periods. Recall equals cumulative gain. Lift uses same-period prevalence.','',
           '|Model|Group|K|Months|Precision|Lift|Recall|','|---|---|---|---|---|---|---|']
    core=['M0','M1','M1freq','M2','M3','M4','M5','M6']
    for n in core:
        tag=b['models'][n]['tag']
        rec=json.loads((out/'evaluation'/(tag+'.json')).read_text())
        for k in ['all','emerging','established']:
            for size in ['10','25','50','100','0.05','0.1']:
                valid=[v[size] for v in rec[k]['screens'].values() if size in v]
                vals='|'.join(f'{v:.3f}' for v in np.mean(valid,axis=0)) if valid else 'NA|NA|NA'
                lines.append(f'|{n}|{k}|{size}|{len(valid)}|{vals}|')
    lines+=['','## Warm timing by batch','','All percentiles in milliseconds for the entire batch. CPU and preprocessing in ms for selected fit. Search sums fixed primary fit times across weights and settings including failed attempts.','',
            '|Model|Batch|P50|P95|P99|CPU|Preprocessing|Search s|','|---|---|---|---|---|---|---|---|']
    for n in core:
        model=b['models'][n]
        m=a[model['tag']]
        total=sum(x['seconds'] for x in a.values() if x['name']==n and x['fold']==x['lag']=='0')
        for batch,(p,q,r) in model['ms'].items():
            lines.append(f"|{n}|{batch}|{p:.4f}|{q:.4f}|{r:.4f}|{1000*m['cpu']:.2f}|{1000*m['pre']:.2f}|{total:.4f}|")
    lines+=['','## Calibration and weights','','Best converged configuration per training weight by firm Brier. ECE and log loss use the indicated evaluation weights.','',
            '|Model|Train|C|L1|Evaluate|Brier|Loss|Mean|ECE|Intercept|Slope|','|---|---|---|---|---|---|---|---|---|---|---|']
    for n in core:
        for bal in (0,1):
            m=min((v for v in a.values() if v['fold']==v['lag']=='0' and v['name']==n and v['ok'] and v['balanced']==bal),key=lambda v:v['all']['brier'])
            for key in ['all','row']:
                vals='|'.join(f'{m[key][s]:.4f}' if s in m[key] else 'NA' for s in ['brier','loss','mean','ece','offset','slope'])
                lines.append(f"|{n}|{'firm' if bal else 'row'}|{m['C'] if m['cols'] else '-'}|{m['ratio']}|{'firm' if key=='all' else 'row'}|{vals}|")
    lines+=['','## Calibration bins','','Observed fractions use firm weights. Percentile limits condition on the bin and resample firms.','',
            '|Model|Lower edge|Rows|Firms|Predicted|Observed|95% low|95% high|','|---|---|---|---|---|---|---|---|']
    for n,entry in json.loads((out/'dependence.json').read_text()).items():
        rec=json.loads((out/'evaluation'/(b['models'][n]['tag']+'.json')).read_text())
        for (j,count,num,lo,hi),(_,p,y,_) in zip(entry['bin_intervals'],rec['all']['curve']):
            lines.append(f'|{n}|{j/10}|{count}|{num}|{p:.3f}|{y:.3f}|{lo:.3f}|{hi:.3f}|')
    Path('reports/phase_4a_appendix.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    run()

"""Development-only aggregate reporting. All visual data are numeric summaries."""
from .temporal_focus import *
from .phase4c_report import table,fmt,FIG,REPORT


def grid(file,title,headers,rows,heat=False):
    width=250+142*len(headers)
    height=116+38*len(rows)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}"><title>{title}</title>',
         '<rect width="100%" height="100%" fill="#f8fafc"/><g font-family="Arial,sans-serif" fill="#142f49" font-size="16">',
         f'<text x="20" y="32" font-size="22" font-weight="bold">{title}</text>',
         '<text x="20" y="59">Retrospective development research  /  darker cells indicate larger values within each column</text>']
    for j,h in enumerate(headers):
        x=224+142*j
        out.append(f'<text x="{x}" y="91" font-weight="bold">{h}</text>')
        vals=[r[j+1] for r in rows if r[j+1]!=None]
        for i,row in enumerate(rows):
            y=104+i*38
            if j==0:out.append(f'<text x="20" y="{y+22}">{row[0]}</text>')
            v=row[j+1]
            if v is None:continue
            strength=(v-min(vals))/(max(vals)-min(vals) or 1)
            color='#ad421b' if heat else '#05675f'
            ink='white' if strength>.55 else '#112e43'
            out.append(f'<rect x="{x}" y="{y}" width="135" height="33" rx="3" fill="{color}" opacity="{.08+.9*strength}"/>')
            out.append(f'<text x="{x+10}" y="{y+22}" fill="{ink}">{v:,.3f}</text>')
    (FIG/f'5b1_{file}.svg').write_text('\n'.join(out+['</g></svg>'])+'\n')


def run():
    lines=['# Phase 5B.1 | Retrospective development evidence','',
           '0 denotes fixed validation. Prefix t identifies the corresponding training pool. First means earliest eligible emerging. Positive and negative split only first appearances by recorded event. Rates are fractions. See [method](../docs/distribution_shift_methodology.md) and [training](../docs/temporal_training_strategies.md).']
    p=get('profiles')
    table(lines,'Profiles with clustered prevalence limits and feature means',
        'Period Group N Firms Rows/Firm Hits Rate Low High MedianUSD Missing '+' '.join(NUM)+' NoUEI NoDuns Generic Vocab',p['profiles'])
    prefix='Ref Later Group Feature Nref Nlater PSI FirmPSI PSI5 '
    table(lines,'Numeric drift',prefix+'MissRef MissLater KS W1 W1sd Ref10 Ref50 Ref90 Later10 Later50 Later90',
          [r for r in p['shifts'] if r[3] in NUM])
    table(lines,'Categorical drift',prefix+'JSD',[r for r in p['shifts'] if r[3] in CAT])
    table(lines,'Grouped domain validation and AUC drops','Ref Later Model Block Nref Nlater AUC BalancedAcc History Award Branch Text',get('domain'))
    prog=get('program')
    table(lines,'Program profiles and original monthly picks','Year Group Model N Hits Rate Months Topics Amount Days Words Similarity MeanI Generic P10 P50 P90 MeanP Brier Picks PickHits',prog['cohorts'])
    table(lines,'Exclusion and reranking','Year Rule Model LargeGroups Remaining Months Brier Lift Precision',prog['sensitivity'])
    table(lines,'Common component standardization','Model Metric Old New Standardized Mix Within MinRatio MaxRatio',get('standard'))
    d=get('decomp')
    fields='n hits rate mean brier loss roc ap offset slope ece precision10 pooled capture lift slots reach'.split()
    def values(r):return [r.get(k) for k in fields]
    table(lines,'Annual first appearances and component deletion','Year Model Scope '+' '.join(fields),
          [[y,n,k,*values(v)] for y in YEARS for n,q in d[y].items() for k,v in ({'all':q['metrics']}|q['by']).items()])
    table(lines,'Monthly influence','Model Month N Rate Slots Precision Lift Recall LiftWithout BrierWithout',
          [[n,*v] for y in YEARS for n,q in d[y].items() for v in q['monthly']])
    scores={y:get('scores'+y)|get('control'+y) for y in YEARS}
    table(lines,'Annual training and once-only emerging monitoring',
          'Year Model Rows Firms ESS FitSeconds OnceFirms OnceCoverage Precision Pooled Lift Recall',
          [[y,k,r['n'],r['firms'],r['ess'],r['seconds'],*[r['once'][i] for i in [4,5,6,9,7,8]]] for y,s in scores.items() for k,r in s.items()])
    table(lines,'Strategy probability and screening results','Year Model Group '+' '.join(fields),
          [[y,k,g,*values(r[g])] for y,s in scores.items() for k,r in s.items() for g in ['primary','all','obs','unseen']])
    table(lines,'Paired first-appearance change from expanding with conditional 95% limits',
          'Year Model Brier TimeBrier Loss TimeLoss Precision Lift',
          [[y,k,*[f'{v[0]:+.5f} [{v[1]:+.5f}, {v[2]:+.5f}]' for v in r['delta'].values()]] for y,s in scores.items() for k,r in s.items()])
    summary=[]
    for k in scores['2018']:
        vals=[s[k] for s in scores.values() if k in s]
        b,l=[[r['primary'][field] for r in vals] for field in ['brier','lift']]
        summary.append([k,len(b),np.mean(b),max(b),np.std(b),np.mean(l),min(l),np.std(l),np.mean([r['once'][7] for r in vals])])
    table(lines,'Across available years | compare only equal coverage','Model Years MeanBrier WorstBrier SD MeanLift WorstLift SD OnceLift',summary)
    table(lines,'Historical sensitivity pool before outcome checks','Year Awards Reliable UEI Duns Abstract Topic Branch OriginMonths Firms MedianUSD',get('early')['rows'])
    table(lines,'Calibration feasibility','Cutoff Role Rows Firms Hits Emerging Firms Hits First Firms Hits SharedFirms',get('readiness'))
    perf=[]
    for path in sorted(ROOT5.glob('*.json')):
        if '-' in path.name or path.stem=='manifest':continue
        v=json.loads(path.read_text())
        perf.append([path.stem,v['seconds'],v['cpu'],v['peak'],path.stat().st_size])
    table(lines,'Engineering checkpoints','Task Wall_s CPU_s PeakMiB Bytes',perf)
    (REPORT/'phase_5b1_tables.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    def drift(key,field=6):
        return [r[field] for r in p['shifts'] if r[2:4]==['first',key]]
    grid('shift','Distribution shifts from 2017 to 2018',['PSI','PSI five','KS','W1 / SD'],
         [[k,*[drift(k,i)[5] for i in [6,8,11,13]]] for k in ['amount','realAmount','words','similarity','p24','reference','duration']])
    grid('heat','Reference-based population stability index',['Train 16','Train 17','Train 18','16 to 17','17 to 18','16 to 18'],
         [[k,*drift(k)[1:]] for k in NUM+['branch','semantic']],True)
    groups=['Army','Navy','Air Force','Other']
    grid('mix','First appearances by component',['Firms',*groups],[[y,d[y]['M5']['metrics']['n'],*[d[y]['M5']['by'][g]['n'] for g in groups]] for y in YEARS])
    grid('domain','Out-of-fold period classification | ROC area',['History','Award','Component','Text','Combined','Calendar'],
         [[a+' to '+b+' '+model,*[r[6] for r in get('domain') if r[:3]==[a,b,model]]] for a,b in PAIRS for model in ['ridge','forest']])
    ns=['M3','M5','M10','M20','M22','M25']
    for file,field,title in [('annual','brier','Annual Brier score'),('lift','lift','Monthly screening lift')]:
        grid(file,title,['2016','2017','2018','Frozen 17','Frozen 18'],
            [[n,*[d[y][n]['metrics'][field] for y in YEARS],*[d[y]['fixed'+n]['metrics'][field] for y in YEARS[1:]]] for n in ns+['Position'] if n!='Position']+
            [['Position',None,None,None,*[d[y]['fixedPosition']['metrics'][field] for y in YEARS[1:]]]])
    grid('rates','Observed and predicted event rates',['Observed',*ns],[[y,d[y]['M5']['metrics']['rate'],*[d[y][n]['metrics']['mean'] for n in ns]] for y in YEARS])
    grid('rolling','Brier by mature training window',['Expand','24 months','36 months','48 months'],
         [[n+' '+y,*[s[n+'-'+k]['primary']['brier'] if n+'-'+k in s else None for k in STRATS[:4]]] for n in MODELS for y,s in scores.items()])
    grid('ess','Kish effective observations',['2016','2017','2018','Mean Brier','Mean lift'],
         [[k,*[s['M5-'+k]['ess'] for s in scores.values()],r[2],r[5]] for r in summary for k in [r[0][3:]] if r[0].startswith('M5-') and r[1]==3])
    grid('timeline','Maturity at each 2018 cutoff',['Mature','Positives','Later firms','Later hits'],
         [[r[0],r[8],r[10],v[8],v[10]] for r,v in zip(get('readiness')[2::2],get('readiness')[3::2])])
    save(ROOT5/'manifest.json',dict(inputs=HASH,source={str(f):digest(f) for k in ['temporal*','shift','domain'] for f in Path('src/models').glob(k+'.py')},
        files={f.name:digest(f) for f in ROOT5.glob('*.json') if f.stem!='manifest'}))


if __name__=='__main__':
    run()

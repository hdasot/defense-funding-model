"""Read-only integrity checks for the saved company research release."""
from collections import Counter
import json
from pathlib import Path
import pyarrow.parquet as pq
from .build_company import ROOT, SOURCE, CFG, digest
from .company import C, START, CAP, POS, NEG, UNK, CENS, EX, split, deadline, eom

EXPECTED = {
    'company_observations': 'id origin branch awards',
    'company_identifiers': 'id firm offsets',
    'company_cohorts': 'id cohort',
    'company_outcomes': ('id horizon end mature state reason issues first_date days months '
                         'first_usd count total_usd max_usd event_offsets'),
    'modeling_eligibility': 'id research production',
    'origin_audit': 'offset reason identity method ambiguous_name',
    'temporal_splits': 'id partition ready',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify():
    stats = json.loads((ROOT/'summary.json').read_text())
    sha = CFG['snapshot']
    require(stats['config'] == C and stats['source'] == sha, 'Configuration mismatch')
    require(digest(Path(SOURCE['raw'])/(sha+'.csv')) == sha, 'Raw snapshot mismatch')
    raw = Path(SOURCE['output'])/sha/'awards.parquet'
    require(digest(raw) == stats['parquet_sha'], 'Source Parquet mismatch')
    require(not list(ROOT.glob('*.part')), 'Partial files')
    require(set(EXPECTED) == set(stats['tables']), 'Missing output')
    tables = {}
    for name, fields in EXPECTED.items():
        path = ROOT/(name+'.parquet')
        meta = stats['tables'][name]
        require(digest(path) == meta['sha'], name+' hash')
        table = pq.read_table(path)
        require(table.num_rows == meta['rows'] and set(table.column_names) == set(fields.split()), name+' schema')
        tables[name] = table.to_pylist()
    obs = tables['company_observations']
    ids = tables['company_identifiers']
    keys = list(range(len(obs)))
    for name in EXPECTED.keys()-{'origin_audit','company_outcomes'}:
        require([row['id'] for row in tables[name]] == keys, name+' keys')
    require(len(set((x['firm'],o['origin']) for x,o in zip(ids,obs))) == len(obs),'Duplicate company months')
    audit = tables['origin_audit']
    require(Counter(x['reason'] for x in audit) == stats['flow'], 'Audit totals')
    require(sorted(k for x in ids for k in x['offsets']) ==
            sorted(x['offset'] for x in audit if x['reason']=='retained'), 'Origin reconciliation')
    source = pq.read_table(raw,columns=['Phase','start','Award Amount']).to_pylist()
    from decimal import Decimal
    require({r['offset'] for r in audit} == {i for i,r in enumerate(source) if r['Phase']=='Phase I'},'Phase I audit')
    for x,o in zip(ids,obs):
        require(len(x['offsets']) == o['awards'] and all(eom(source[i]['start']) == o['origin']
                for i in x['offsets']), 'Month membership')
    seen = set()
    counts = Counter()
    first = Counter()
    firms = set()
    for x in tables['company_outcomes']:
        i,h = x['id'],x['horizon']
        require(h in C['horizons'] and (i,h) not in seen,'Duplicate or unexpected horizon')
        seen.add((i,h))
        t = obs[i]['origin']
        end = deadline(t,h)
        mature = deadline(end,C['buffer']) <= CAP
        require(x['end']==end and mature==x['mature'], 'Maturity')
        hits = x['event_offsets']
        require(len(set(hits))==len(hits)==x['count'],'Event counts')
        require(all(source[k]['Phase']=='Phase II' and t<source[k]['start']<=min(CAP,end)
                    for k in hits),'Invalid outcome dates')
        amounts = [Decimal(source[k]['Award Amount']) for k in hits]
        require(sum(amounts)==x['total_usd'] and max(amounts,default=None)==x['max_usd'],'Totals')
        require(x['first_usd']==(amounts[0] if hits else None),'First amount')
        require(x['first_date']==min((source[k]['start'] for k in hits),default=None),'First date')
        expected = EX if t>CAP else POS if hits else CENS if not mature else UNK if x['issues'] else NEG
        require(x['state']==expected,'State inconsistency')
        if h != C['horizon']:
            continue
        allowed = t>=START and mature and expected in (POS,NEG)
        eligibility = tables['modeling_eligibility'][i]
        require(allowed==eligibility['research'] and not eligibility['production'],'Eligibility')
        partition = tables['temporal_splits'][i]
        require(split(t,h,C['buffer'])==partition['partition'] and
                partition['ready']==deadline(t,h+C['buffer']),'Partition mismatch')
        if allowed:
            firms.add(ids[i]['firm'])
            counts[expected]+=1
            if hits:
                first[hits[0]]+=1
    require(len(seen)==len(keys)*len(C['horizons']),'Missing horizons')
    require((counts[POS],counts[NEG],len(firms))==tuple(stats['valid'][k] for k in
            ('positive','negative','companies')), 'Population totals')
    print('Verified',len(tables),'tables,',len(seen),'outcomes,',counts,len(firms),'entities')
    print('Repeated first awards',sum(n>1 for n in first.values()),'of',len(first),'max reuse',max(first.values()))


if __name__=='__main__':
    verify()

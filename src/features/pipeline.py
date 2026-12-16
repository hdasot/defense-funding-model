"""Run from repository root with python -m src.features.pipeline."""
from collections import Counter,defaultdict
import json
import os
from pathlib import Path
import platform
import time
import sys
import pyarrow as pa
import pyarrow.parquet as pq
from ..build_company import ROOT, CFG, SOURCE, digest
from .history import read_source
from .math_features import compute

CONFIG=json.loads(Path('configs/features.json').read_text())
ALLOW={k:v.split() for k,v in json.loads(Path('configs/research_allowlist.json').read_text()).items()}
DEST=Path('data/features')/CONFIG['version']/CFG['snapshot']


def project(families,active):
    out={}
    for group in active:
        if group not in ALLOW or set(families[group])!=set(ALLOW[group]):
            raise ValueError('Unregistered feature family or field')
        for k in ALLOW[group]:
            if k in out:
                raise ValueError('Duplicate input')
            out[k]=families[group][k]
    return out


def save(name,table):
    path=DEST/(name+'.parquet')
    tmp=path.with_suffix('.part')
    pq.write_table(table,tmp,compression='zstd')
    if not pq.read_table(tmp).equals(table):
        raise ValueError(name)
    tmp.replace(path)
    return dict(rows=table.num_rows,size=path.stat().st_size,sha256=digest(path))


def input_tables():
    # Exclude cohort, retrospective eligibility, labels and split columns.
    obs=pq.read_table(ROOT/'company_observations.parquet').to_pylist()
    ids=pq.read_table(ROOT/'company_identifiers.parquet').to_pylist()
    branches=pq.read_table(Path(SOURCE['output'])/CFG['snapshot']/'awards.parquet',
                           columns=['Branch','start','Phase','UEI']).to_pylist()
    if len(obs)!=len(ids):
        raise ValueError('Input mismatch')
    for o,r in zip(obs,ids):
        trigger=[branches[i] for i in r['offsets']]
        if (r['id']!=o['id'] or len(trigger)!=o['awards'] or any(
            x['Phase']!='Phase I' or x['UEI'].upper()!=r['firm'] or
            x['start'].replace(day=1)!=o['origin'].replace(day=1) for x in trigger)):
            raise ValueError('Invalid trigger')
        yield o['id'],r['firm'],o['origin'],{x['Branch'] for x in trigger if x['Branch']},len(trigger)


def peak():
    if sys.platform=='win32':
        from ..benchmark import Memory,ctypes
        m=Memory()
        m.cb=ctypes.sizeof(m)
        if ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(m),m.cb):
            return round(m.peak/2**20,2)
    return None


def run():
    if CONFIG['operational'] or not set(CONFIG['baseline'])<=set(sum(ALLOW.values(),[])):
        raise ValueError('Invalid research configuration')
    begin=time.perf_counter()
    cpu=time.process_time()
    DEST.mkdir(parents=True,exist_ok=True)
    raw=Path(SOURCE['raw'])/(CFG['snapshot']+'.csv')
    if digest(raw)!=CFG['snapshot']:
        raise ValueError('Source digest changed')
    data,doubts,conflicts,quality=read_source(raw)
    triggers=list(input_tables())
    indexed=time.perf_counter()-begin
    timers=Counter()
    files={}
    runtimes={}
    files['keys']=save('keys',pa.Table.from_pylist([dict(id=i,origin=t) for i,u,t,b,n in triggers]))
    for lag in CONFIG['delays']:
        start=time.perf_counter()
        features=defaultdict(list)
        meta=[]
        for i,u,t,b,n in triggers:
            kw={k:v[u] for k,v in [('doubt',doubts),('conflict',conflicts)] if u in v}
            groups,experience,cut=compute(t,data.get(u,[]),b,n,lag,CONFIG,timers=timers,**kw)
            for k,v in project(groups,CONFIG['active']).items():
                features[k].append(v)
            meta.append(dict(id=i,history_through=cut,visible_cohort=experience,
                             trigger_assumed=lag==0))
        for name,table in [('retrospective_features',pa.table({k:pa.array(v,type=pa.float64()) for k,v in features.items()})),
                           ('metadata',pa.Table.from_pylist(meta))]:
            key=f'{name}_{lag}m'
            files[key]=save(key,table)
        runtimes[lag]=time.perf_counter()-start
        print(lag,len(meta),len(features),runtimes[lag],flush=True)
    elapsed=time.perf_counter()-begin
    info=dict(source_sha256=CFG['snapshot'],input_version=ROOT.parent.name,config=CONFIG,
              allowlist=ALLOW,files=files,rows=len(triggers),index_s=indexed,
              elapsed_s=elapsed,scenario_s=runtimes,family_s=timers,peak_mib=peak(),
              cpu_s=time.process_time()-cpu,platform=platform.platform(),python=sys.version,
              processor=platform.processor(),cores=os.cpu_count(),source_exclusions=quality,
              rate=len(triggers)*len(runtimes)/elapsed)
    tmp=DEST/'manifest.part'
    tmp.write_text(json.dumps(info,indent=2))
    tmp.replace(DEST/'feature_manifest.json')
    print(elapsed,info['peak_mib'],info['rate'])


if __name__=='__main__':
    run()

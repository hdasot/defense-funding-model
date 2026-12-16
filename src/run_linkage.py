"""Rebuild research outputs from the pinned Phase 1 snapshot."""
import hashlib
import json
import time
from pathlib import Path
from collections import Counter
import pyarrow as pa
import pyarrow.parquet as pq
from . import audit, tracking, linkage, identity

CFG = json.loads(Path('configs/linkage.json').read_text())
OUT = Path('data/linkage')


def load():
    return pq.read_table(Path(audit.CFG['output'])/CFG['snapshot']/'awards.parquet').to_pylist()


def save(name, rows):
    pq.write_table(pa.Table.from_pylist(rows), OUT/(name+'.parquet'), compression='zstd')


def run():
    clock = time.monotonic()
    OUT.mkdir(parents=True,exist_ok=True)
    with (Path(audit.CFG['raw'])/(CFG['snapshot']+'.csv')).open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=CFG['snapshot']:
            raise ValueError('snapshot mismatch')
    rows = load()
    a,b=set(),set()
    audit.candidates(rows,a)
    tracking.audit(rows,b)
    if (len(rows),len(a),len(b),len(a&b)) != (91639,10081,10227,7636):
        raise ValueError('Phase 1 regression')
    cross=list(identity.resolve(rows))
    save('crosswalk', cross)
    print(Counter(x['method'] for x in cross),len({x['entity'] for x in cross if x['entity']}))
    blocks,skip = linkage.discover(rows,cross,CFG['max_block'])
    print(len(blocks),skip,flush=True)
    for key in a|b:
        if key not in blocks:
            blocks[key].add('legacy_rescue')
    pairs=linkage.decide(list(linkage.evidence(rows,cross,blocks,CFG['version'])))
    for p in pairs:
        key=p['i'],p['j']
        p['screen']='AB' if key in a and key in b else 'A' if key in a else 'B' if key in b else 'neither'
    save('evidence',pairs)
    print(Counter(p['status'] for p in pairs))
    (OUT/'run.json').write_text(json.dumps(dict(config=CFG,source=audit.CFG,skipped=skip,
        elapsed=time.monotonic()-clock),indent=2))
    pit=Path('data/point_in_time')
    pit.mkdir(exist_ok=True)
    (pit/'allowlist.json').write_text('[]')


if __name__=='__main__':
    run()

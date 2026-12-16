"""Run from repository root. Preserve original bytes, including superseded snapshots."""
import csv
import hashlib
import json
import logging
import shutil
import urllib.request
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

CFG = json.loads(Path('configs/source.json').read_text())
REQUIRED = set('Company|Agency|Phase|Program|Proposal Award Date|Award Year|Branch|Award Title|Topic Code|Contract|Award Amount|UEI|Duns|Abstract|Agency Tracking Number|PI Name|Contract End Date|Solicitation Number'.split('|'))


def parse(value):
    try:
        return date.fromisoformat(value or '')
    except ValueError:
        return None


def load(stream):
    reader = csv.DictReader(stream, strict=True)
    fields = reader.fieldnames or []
    if len(set(fields)) != len(fields) or REQUIRED.difference(fields):
        raise ValueError(f'Unexpected header, missing {REQUIRED.difference(fields)}')
    agencies, phases, seen, rows = Counter(), Counter(), set(), []
    for raw in reader:
        if None in raw or None in raw.values():
            raise ValueError(f'Ragged row near line {reader.line_num}')
        row = {k: v.strip() or None for k, v in raw.items()}
        agencies[row['Agency']] += 1
        if (row['Agency'] or '').lower() not in CFG['agencies'] or row['Program'] != 'SBIR':
            continue
        phases[row['Phase']] += 1
        if row['Phase'] not in ('Phase I', 'Phase II'):
            continue
        key = tuple(row.values())
        if key in seen:
            continue
        seen.add(key)
        row['start'] = parse(row['Proposal Award Date'])
        row['end'] = parse(row['Contract End Date'])
        rows.append(row)
    return rows, agencies, phases


def ingest(local=None):
    import pyarrow as pa
    import pyarrow.parquet as pq
    raw, output = map(Path, (CFG['raw'], CFG['output']))
    for folder in (raw, output):
        folder.mkdir(parents=True, exist_ok=True)
    path = Path(local) if local else raw / 'incoming.part'
    if not local:
        with urllib.request.urlopen(CFG['url'], timeout=180) as response, path.open('wb') as out:
            shutil.copyfileobj(response, out)
            if response.length and response.length > 0:
                raise IOError('Short download')
    with path.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows, agencies, phases = load(f)
    if not all(phases[p] for p in ('Phase I', 'Phase II')):
        raise ValueError('Missing defense SBIR phase')
    archive = raw / (digest + '.csv')
    if not local:
        path.replace(archive)
    elif not archive.exists():
        shutil.copyfile(path, archive)
    folder = output / digest
    folder.mkdir(exist_ok=True)
    tmp = folder / 'awards.part'
    pq.write_table(pa.Table.from_pylist(rows), tmp, compression='zstd')
    if pq.read_metadata(tmp).num_rows != len(rows):
        raise IOError('Incomplete Parquet')
    tmp.replace(folder / 'awards.parquet')
    info = dict(source=CFG['url'], sha256=digest, processed=datetime.now(timezone.utc).isoformat(),
                total=agencies.total(), agencies=agencies, phases=phases, retained=len(rows))
    (folder / 'manifest.json').write_text(json.dumps(info, indent=2))
    logging.info('%s', info)
    return rows, folder, info


if __name__ == '__main__':
    import sys
    logging.basicConfig(level=logging.INFO)
    ingest(*sys.argv[1:])

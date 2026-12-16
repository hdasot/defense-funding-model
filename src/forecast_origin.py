"""Prospective intake only. No retrospective identifiers or model features."""
import json
import sqlite3
import zlib
from datetime import datetime
from pathlib import Path
from .ingest import CFG, parse
from .vintage import HOME
from .audit import ident


def intake(db):
    releases=db.execute('SELECT stamp FROM releases ORDER BY stamp').fetchall()
    if len(releases)<2:
        return []
    stamp=releases[-1][0]
    observed=datetime.fromisoformat(stamp)
    if observed.tzinfo is None:
        raise ValueError('Require a timestamp with timezone')
    results=[]
    # Only the current vintage payload is stored. Never query it as an earlier one.
    for key,blob in db.execute("""SELECT id,payload FROM records WHERE state='present'
                               AND first_seen=? AND last_seen=? ORDER BY id""",(stamp,stamp)):
        r=json.loads(zlib.decompress(blob))
        if (r['Agency'].strip().lower() not in CFG['agencies'] or r['Program']!='SBIR'
                or r['Phase'] not in ('Phase I','Phase II')):
            continue
        d=parse(r['Proposal Award Date'])
        results.append(dict(key=key,observed=stamp,proxy_start=str(d) if d else None,
                            phase=r['Phase'],screened_uei=dict(ident(r)).get('UEI'),
                            branch=r['Branch'],topic=r['Topic Code'],review_required=True))
    return results


def freeze():
    with sqlite3.connect((HOME/'ledger.sqlite').resolve().as_uri()+'?mode=ro',uri=True) as db:
        db.execute('BEGIN')
        rows=intake(db)
    if not rows:
        print('No incident candidates. Seed releases are excluded.')
        return
    folder=Path('data/point_in_time/intake')
    folder.mkdir(exist_ok=True,parents=True)
    file=folder/(rows[0]['observed'].replace(':','-')+'.json')
    with file.open('x') as f:
        json.dump(rows,f,indent=2)
    print(file)


if __name__=='__main__':
    freeze()

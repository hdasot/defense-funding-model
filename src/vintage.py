"""Append-only monthly observations. Run serially from the repository root."""
import argparse
import csv
import gzip
import hashlib
import json
import shutil
import sqlite3
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
from .ingest import CFG, REQUIRED

HOME=Path('data/vintages')
BOOT='2026-12-16'


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def key(row):
    # Require both natural keys. Exact tuple, no punctuation stripping.
    fields=('Agency','Program','Phase','Contract','Agency Tracking Number')
    parts=[row[k].strip() for k in fields]
    if not all(parts):
        return None
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()


def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as stream:
        reader=csv.DictReader(stream,strict=True)
        names=reader.fieldnames or []
        if not REQUIRED.issubset(names) or len(names)!=len(set(names)):
            raise ValueError('Invalid release schema')
        for row in reader:
            if None in row or None in row.values():
                raise ValueError('Truncated record')
            yield row


def register(db,path,stamp,source,archive):
    sha=digest(path)
    first=next(rows(path))
    schema=hashlib.sha256(json.dumps(list(first)).encode()).hexdigest()
    db.executescript("""
    CREATE TABLE IF NOT EXISTS releases(stamp TEXT PRIMARY KEY,sha TEXT,schema_id TEXT,
        source TEXT,archive TEXT,total INTEGER,unresolved INTEGER);
    CREATE TABLE IF NOT EXISTS records(id TEXT PRIMARY KEY,first_seen TEXT,last_seen TEXT,
        state TEXT,payload BLOB);
    CREATE TABLE IF NOT EXISTS changes(stamp TEXT,id TEXT,event TEXT,fields TEXT);
    """)
    prev=db.execute('SELECT stamp,schema_id,total FROM releases ORDER BY stamp DESC LIMIT 1').fetchone()
    if prev and (stamp<=prev[0] or schema!=prev[1]):
        raise ValueError('Non-increasing observation or schema change, review required')
    counts=Counter(key(r) for r in rows(path))
    if prev and counts.total()<0.95*prev[2]:
        raise ValueError('Unexpected volume decrease, review before registering')
    import zlib
    events=Counter()
    with db:
        old={k:(f,s,p) for k,f,s,p in db.execute('SELECT id,first_seen,state,payload FROM records')}
        def event(k,label,fields=()):
            events[label]+=1
            db.execute('INSERT INTO changes VALUES(?,?,?,?)',(stamp,k,label,json.dumps(fields)))
        for r in rows(path):
            k=key(r)
            if not k or counts[k]!=1:
                continue
            payload=zlib.compress(json.dumps(r,ensure_ascii=False).encode(),1)
            f,state,prior=old.pop(k,(stamp,None,None))
            if not state:
                event(k,'new')
            elif state!='present':
                event(k,'reappeared' if state=='absent' else 'resolved')
            if prior and prior!=payload:
                before=json.loads(zlib.decompress(prior))
                diff={field:[before[field],v] for field,v in r.items() if v!=before[field]}
                if diff:
                    event(k,'modified',diff)
            db.execute('INSERT OR REPLACE INTO records VALUES(?,?,?,?,?)',(k,f,stamp,'present',payload))
        for k,(_,state,_) in old.items():
            current='collision' if counts[k] else 'absent'
            if state!=current:
                event(k,'deleted' if current=='absent' else current)
                db.execute('UPDATE records SET state=? WHERE id=?',(current,k))
        unresolved=sum(v for k,v in counts.items() if not k or v>1)
        db.execute('INSERT INTO releases VALUES(?,?,?,?,?,?,?)',
                   (stamp,sha,schema,source,str(archive),counts.total(),unresolved))
    return sha,counts.total(),unresolved,events


def main():
    args=argparse.ArgumentParser()
    args.add_argument('mode',choices=['init','refresh'])
    args.add_argument('--file',type=Path)
    a=args.parse_args()
    HOME.mkdir(exist_ok=True,parents=True)
    with sqlite3.connect(HOME/'ledger.sqlite') as db:
        if a.mode=='init':
            pinned=json.loads(Path('configs/linkage.json').read_text())['snapshot']
            original=Path(CFG['raw'])/(pinned+'.csv')
            if digest(original)!=pinned:
                raise ValueError('Unverified seed')
            print(register(db,original,BOOT,CFG['url'],original))
            return
        if not db.execute('SELECT 1 FROM releases').fetchone():
            raise ValueError('Initialize first')
        path=a.file or HOME/'download.part'
        if not a.file:
            with urlopen(CFG['url'],timeout=180) as response,path.open('wb') as out:
                shutil.copyfileobj(response,out)
                if response.length:
                    raise IOError('Short download')
        stamp=datetime.now(timezone.utc).isoformat()
        sha=digest(path)
        prior=db.execute('SELECT archive FROM releases WHERE sha=?',(sha,)).fetchone()
        archive=Path(prior[0]) if prior else HOME/(sha+'.csv.gz')
        if not prior:
            tmp=HOME/'compress.part'
            with path.open('rb') as src,gzip.open(tmp,'wb',compresslevel=3) as dst:
                shutil.copyfileobj(src,dst)
            tmp.replace(archive)
        print(register(db,path,stamp,CFG['url'],archive))
        if not a.file:
            path.unlink()


if __name__=='__main__':
    main()

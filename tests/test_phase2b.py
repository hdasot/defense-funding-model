"""Synthetic checks and read-only local integrity tests."""
import csv
import json
from pathlib import Path
import sqlite3
import unittest
from src.vintage import key, register, digest, REQUIRED
from src.pilot import anchor, competes, revise, protected, select, DEST, read
from src.evidence import dedup, provenance, facing


def pair(**changes):
    return dict(dict(entity=True,branch=True,topic=True,title=True,pi=True,
                     solicitation=True,track=False,methods='title',invalid=False,
                     conflict=False,horizon=24,status='ambiguous',special=None,contract=False),**changes)


class Pilot(unittest.TestCase):
    def test_army(self):
        self.assertTrue(anchor(pair(),'Army'))
        self.assertFalse(anchor(pair(),'Navy'))
        self.assertFalse(anchor(pair(pi=None),'Army'))

    def test_competition(self):
        self.assertFalse(competes(pair(title=False,pi=False)))
        self.assertFalse(competes(pair(horizon=37)))
        self.assertEqual(revise(pair(),'Army',2,1),'ambiguous')
        self.assertEqual(revise(pair(),'Army',1,1),'strong')

    def test_unresolved(self):
        self.assertEqual(revise(pair(status='insufficient'),'Navy',0,0),'insufficient')
        self.assertEqual(revise(pair(special='extension'),'Army',1,1),'ambiguous')

    def test_same_source(self):
        self.assertEqual(provenance('https://www.sbir.gov/a'),'SBA')
        self.assertEqual(provenance('https://api.usaspending.gov/x'),provenance('https://sam.gov/y'))
        self.assertEqual(len(dedup(['https://x/a#1','https://x/a#2'])),1)

    def test_assignment(self):
        pools=[('a',2,[dict(i=i,topic=str(i)) for i in range(8)])]
        self.assertEqual(select(pools),select(pools))

    def test_guard(self):
        self.assertEqual(protected([dict(i=1,j=4)],[dict(i=2,j=4)]),{1,2,4})

    def test_blind(self):
        row={'case':'X','status':'strong','group':'secret','score':1}
        for k in ('Company','Award Title','Contract','Proposal Award Date','Topic Code'):
            row['i '+k]='A'
        self.assertFalse({'strong','secret',1}.intersection(facing(row,{})))

    def test_local(self):
        if not (DEST/'key.json').exists():
            self.skipTest('local review bundle absent')
        keys=json.loads((DEST/'key.json').read_text())
        blocked=protected(read('project_key')+read('pair_key'),read('evidence'))
        self.assertEqual(len(keys),50)
        self.assertTrue(all(x['i'] not in blocked and x.get('j') not in blocked for x in keys))
        for row in json.loads((DEST/'blind.json').read_text()):
            self.assertFalse({'baseline','alternative','group','status','methods'} & row.keys())


class Vintage(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        import uuid
        self.file=Path('tests')/(uuid.uuid4().hex+'.csv')
        self.addCleanup(self.file.unlink,missing_ok=True)
        self.addCleanup(self.db.close)

    def put(self,stamp,number='A',value='1'):
        with self.file.open('w',newline='') as f:
            w=csv.DictWriter(f,sorted(REQUIRED))
            w.writeheader()
            w.writerow({k:number if k=='Contract' else value if k=='Award Amount' else 'K' for k in REQUIRED})
        return register(self.db,self.file,stamp,'test',self.file)

    def test_hash(self):
        a=self.put('2026-01')[0]
        self.assertEqual(a,digest(self.file))
        self.assertNotEqual(a,self.put('2026-02',value='2')[0])

    def test_history(self):
        self.put('2026-01')
        self.assertEqual(self.put('2026-02',value='2')[3]['modified'],1)
        self.assertEqual(self.put('2026-03','B')[3]['deleted'],1)
        self.assertEqual(self.put('2026-04')[3]['reappeared'],1)
        self.assertEqual(self.db.execute("select first_seen,last_seen from records where state='present'").fetchone(),
                         ('2026-01','2026-04'))

    def test_backfill(self):
        self.put('2026-02')
        with self.assertRaises(ValueError):
            self.put('2026-01')

    def test_collision(self):
        self.assertIsNone(self.put('2026-01',number='')[3].get('new'))

    def test_key(self):
        row={k:'A' for k in REQUIRED}
        self.assertEqual(key(row),key(dict(row,Company='B')))
        self.assertNotEqual(key(row),key(dict(row,Contract='B')))

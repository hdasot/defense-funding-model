"""Synthetic examples are for tests only."""
from datetime import date
from decimal import Decimal
from unittest import TestCase
from src.company import (units,deadline,experience,prepare,outcome,split,eom,
                         POS,NEG,CENS,EX,UNK)
from src.forecast_origin import intake
from src.temporal import project
import sqlite3

T=date(2016,2,29)
D=date(2017,3,1)
U='ABCD1234EFGH'


def row(phase='Phase I',start=T,contract='ABC',title='Study',branch='Army',uei=U):
    return {'Phase':phase,'Company':'Demo','start':start,'end':None,'Contract':contract,
            'Award Amount':'50','Award Title':title,'Award Year':str(start.year),
            'UEI':uei,'Duns':'012345678','Branch':branch}


def hit(d=D,i=1):
    return (d,'C',Decimal(i),i)


class CompanyTests(TestCase):
    def test_month(self):
        src=[('a',date(2016,2,1),0,'Army'),('a',T,1,'Navy')]
        group=list(units(src))
        self.assertEqual(len(group),1)
        self.assertEqual((group[0]['origin'],group[0]['branch']),(T,'Multiple'))
        self.assertEqual(len(list(units(src,'award'))),2)

    def test_cross_branch(self):
        _,events,_,_=prepare([row(),row('Phase II',D,'B',branch='Navy')])
        self.assertEqual(outcome(T,events[U],[])['state'],POS)

    def test_direct(self):
        self.assertFalse(prepare([row('Phase II – Direct to Phase II')])[1])

    def test_reused_contract(self):
        _,events,doubts,_=prepare([row('Phase II',D),row('Phase II',D)])
        self.assertFalse(events[U])
        self.assertEqual(outcome(T,[],doubts[U])['state'],UNK)

    def test_sequential(self):
        _,events,doubts,_=prepare([row('Phase II',D,'C','Sequential Phase II'),
                                   row('Phase II',D,'D','Contract modification')])
        self.assertEqual(len(events[U]),1)
        self.assertTrue(doubts[U])

    def test_conflict(self):
        self.assertFalse(prepare([row(),row(uei='JKLA1234BCDE')])[0])

    def test_rename(self):
        second=dict(row('Phase II',D),Company='Renamed')
        self.assertTrue(prepare([row(),second])[1][U])

    def test_lookback(self):
        self.assertEqual(experience(date(2007,1,1),[],[]),'unknown')
        self.assertEqual(experience(T,[],[]),'emerging')
        self.assertEqual(experience(T,[],[(T,T,'date')]),'unknown')

    def test_earlier(self):
        self.assertEqual(experience(T,[hit(T)],[]),'established')
        self.assertEqual(experience(T,[hit(D)],[]),'emerging')
        self.assertEqual(experience(T,[hit(T)],[],delay=3),'emerging')

    def test_same_month(self):
        self.assertEqual(outcome(T,[hit(date(2016,2,1)),hit(T)],[])['count'],0)

    def test_endpoint(self):
        self.assertEqual(deadline(T,24),date(2018,2,28))
        self.assertEqual(deadline(date(2018,2,28),24),T.replace(year=2020))
        self.assertEqual(outcome(T,[hit(date(2018,2,28)),hit(date(2018,3,1))],[])['count'],1)

    def test_buffer(self):
        cap=eom(T,24)
        self.assertEqual(outcome(T,[],[],24,0,cap)['state'],NEG)
        self.assertEqual(outcome(T,[],[],24,3,cap)['state'],CENS)
        self.assertEqual(outcome(T,[],[],24,6,eom(T,30))['state'],NEG)

    def test_no_coverage(self):
        self.assertEqual(outcome(T,[],[],coverage=False)['state'],UNK)
        self.assertEqual(outcome(T,[],[(D,D,'unresolved')])['state'],UNK)

    def test_partial(self):
        x=outcome(T,[hit()],[],cap=D)
        self.assertFalse(x['mature'])
        self.assertEqual(x['state'],POS)
        self.assertEqual(outcome(T,[],[],cap=date(2015,1,1))['state'],EX)

    def test_money(self):
        x=outcome(T,[hit(),hit(D,2)],[])
        self.assertEqual((x['first_usd'],x['total_usd'],x['max_usd'],x['count']),(1,3,2,2))

    def test_overlap(self):
        src=[('a',T,0,'Army'),('a',eom(T,4),1,'Army'),('a',eom(T,24),2,'Army')]
        self.assertEqual(len(list(units(src,'disjoint'))),2)
        self.assertEqual(len(list(units(src,'first'))),1)
        self.assertEqual(sum(outcome(x['origin'],[hit()],[])['count'] for x in units(src)),2)

    def test_split(self):
        self.assertEqual(split(date(2014,6,30)),'train')
        self.assertEqual(split(date(2014,7,31)),'purged')
        self.assertEqual(split(date(2018,12,31)),'validation')
        self.assertEqual(split(date(2021,6,30)),'purged')
        self.assertEqual(split(date(2021,7,31)),'test')

    def test_seed(self):
        with sqlite3.connect(':memory:') as db:
            db.executescript("create table releases(stamp text);insert into releases values('2026-12-16');")
            self.assertEqual(intake(db),[])

    def test_target_exclusion(self):
        for key in ['first_date','cohort','total_usd','state','firm']:
            with self.assertRaises(ValueError):
                project({key:(1,T,T)},D)

    def test_stable(self):
        src=[('a',T,1,'Navy'),('a',T,0,'Army')]
        self.assertEqual(list(units(src)),list(units(src[::-1])))

    def test_incident_release_only(self):
        import json
        import zlib
        with sqlite3.connect(':memory:') as db:
            db.executescript('CREATE TABLE releases(stamp TEXT);'
                             'CREATE TABLE records(id TEXT, payload BLOB, state TEXT, first_seen TEXT,last_seen TEXT);')
            seed, now='2026-12-16','2027-01-20T00:00:00+00:00'
            db.executemany('INSERT INTO releases VALUES(?)',[(seed,),(now,)])
            payload=zlib.compress(json.dumps({'Agency':'Department of Defense','Phase':'Phase I',
                'Program':'SBIR','UEI':U,'Duns':None,'Proposal Award Date':'2027-01-04',
                'Branch':'Army','Topic Code':'TEST','Contact Email':'excluded'}).encode())
            db.executemany('INSERT INTO records VALUES(?,?,?,?,?)',
                           [('seed',payload,'present',seed,now),('new',payload,'present',now,now),
                            ('collision',payload,'collision',now,now)])
            results=intake(db)
            self.assertEqual([x['key'] for x in results],['new'])
            self.assertNotIn('Contact Email',results[0])
            self.assertTrue(results[0]['review_required'])

    def test_reject_bad_state(self):
        from src.build_company import check
        record=dict(outcome(T,[],[]),firm='demo',origin=T)
        record['issues']='unresolved'
        with self.assertRaises(AssertionError):
            check([record])

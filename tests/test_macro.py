import unittest
from unittest.mock import Mock
from io import StringIO
from pathlib import Path
from datetime import date
from statistics import stdev
from src.features.economy import (Calendar, adjusted, ingest, available, CPI, BASE, DAY, eom)
from src.features.history import Event
from src.features.macro_pipeline import align, PLAN


class Macro(unittest.TestCase):
    def setUp(self):
        self.t=date(2020,3,31)
        self.p={eom(BASE,i):100+i for i in range(210)}
        self.r={date(2017,1,1)+i*DAY:float(i%5) for i in range(1500)}
        self.cal=Calendar(self.p,self.r)
        self.x,self.f=self.cal.features(self.t)

    def test_bad_files(self):
        path=Mock()
        for rows in ['bad,header','observation_date,DFF\n1954-07-01,1',
                     'observation_date,DFF\n1954-07-01,1\n1954-07-01,1',
                     'observation_date,DFF\n1954-07-02,1','observation_date,DFF\n1954-07-01,nan']:
            path.open.return_value=StringIO(rows)
            with self.assertRaises(ValueError):
                ingest(path,'DFF')

    def test_growth(self):
        self.assertAlmostEqual(self.x['inflation_yoy'],1200/281)
        self.assertAlmostEqual(self.x['inflation_mom'],100/292)
        self.assertAlmostEqual(self.x['inflation_delta_3'],1200/281-1200/278)
        self.assertAlmostEqual(self.x['inflation_sd_6'],stdev(1200/(281-i) for i in range(6)))

    def test_leap(self):
        feb=date(2020,2,29)
        self.assertEqual(self.f['complete_month'],feb)
        avg=sum(self.r[feb-i*DAY] for i in range(29))/29
        self.assertAlmostEqual(self.x['rate_month'],avg)
        self.assertAlmostEqual(self.x['rate_delta_1'],avg-self.cal.month[date(2020,1,31)])
        del self.r[feb]
        self.assertIsNone(Calendar(self.p,self.r).features(self.t)[0]['rate_month'])

    def test_real(self):
        y=self.x['inflation_yoy']
        self.assertAlmostEqual(self.x['real_rate'],self.x['rate_month']-y)
        self.assertAlmostEqual(self.x['real_fisher'],100*((1+self.x['rate_month']/100)/(1+y/100)-1))

    def test_funding(self):
        seq=[Event(BASE,'i',100,'A','a'),Event(eom(BASE,1),'ii',101,'B','b')]
        self.assertEqual(adjusted(seq,self.t,self.t,self.cal,self.t)['real_usd'],200)
        self.assertIsNone(adjusted(seq,self.t,self.t,self.cal,BASE)['real_usd'])
        self.assertEqual(adjusted(seq,self.t,BASE,self.cal,BASE)['real_usd'],100)

    def test_missing(self):
        self.p[date(2020,2,29)]=None
        x,f=Calendar(self.p,self.r).features(self.t)
        self.assertTrue(f['missing_index'])
        for k in ['inflation_mom','inflation_yoy','inflation_sd_12','real_rate']:
            self.assertIsNone(x[k])

    def test_direction(self):
        self.assertEqual(available(CPI,date(2017,12,1)),date(2018,1,12))
        self.assertEqual(self.f['dff_day'],self.t-7*DAY)
        self.assertEqual(Calendar(self.p,self.r,True).cutoff(self.t),(date(2020,1,31),self.t-14*DAY))

    def test_perturb(self):
        for slow in (False,True):
            old=Calendar(self.p,self.r,slow)
            for t in [date(2019,12,31),self.t]:
                p={k:999 if available(CPI,k,slow)>t else v for k,v in self.p.items()}
                r={k:999 if available('DFF',k,slow)>t else v for k,v in self.r.items()}
                self.assertEqual(old.features(t),Calendar(p,r,slow).features(t))

    def test_keys(self):
        keys=[dict(id=i) for i in range(3)]
        split=[dict(id=i,partition=x) for i,x in enumerate(['train','test','validation'])]
        elig=[dict(id=i,research=True) for i in range(3)]
        self.assertEqual(align(keys,keys,split,elig),[0,2])
        with self.assertRaises(ValueError):
            align(keys,keys[::-1],split,elig)
        with self.assertRaises(ValueError):
            align(keys,keys,split[:-1],elig)
        self.assertFalse(PLAN['operational'])

    @unittest.skipUnless(Path('data/external/phase_3b/DFF.csv').exists(),'local exports')
    def test_real_export_perturbation(self):
        folder=Path('data/external/phase_3b')
        p,r=[ingest(folder/(s+'.csv'),s) for s in (CPI,'DFF')]
        self.assertIsNone(p[date(2025,10,1)])
        for slow in (False,True):
            old=Calendar(p,r,slow)
            altered=Calendar(*[{k:999 if k>date(2023,3,31) else v for k,v in a.items()}
                               for a in (p,r)],slow)
            for i in [*range(42),*range(72,96)]:
                t=eom(date(2011,1,31),i)
                self.assertEqual(old.features(t),altered.features(t))
            self.assertIsNone(old.features(date(2025,12,31))[0]['inflation_mom'])

"""5B.2 boundary, identity, determinism and preservation checks."""
import unittest
from pathlib import Path
from collections import defaultdict
from datetime import date
import numpy as np


@unittest.skipUnless(Path('artifacts/4a/dev.json').exists(),'requires development cache')
class EarlyHistory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from src.features import early_history as eh
        from src.features.early_peers import span
        from src.models import expansion_eval as ev
        cls.m=eh
        cls.ev=ev
        cls.span=staticmethod(span)

    def test_window(self):
        self.assertEqual(self.m.window(date(2007,1,31),36),(date(2003,12,31),date(2006,12,31)))
        self.assertEqual(self.m.window(date(2012,3,31),84),(date(2005,2,28),date(2012,2,29)))

    def test_incomplete(self):
        with self.assertRaises(ValueError):self.m.window(date(2010,12,31),84)
        with self.assertRaises(ValueError):self.m.window(date(2006,12,31),36)

    def test_reserved(self):
        with self.assertRaises(ValueError):self.m.window(date(2021,7,31),36)
        with self.assertRaises(ValueError):self.ev.partition([],2021,'extended')

    def event(self,d,phase='ii'):
        return self.m.Event(date.fromisoformat(d),phase,100,'Army','ABC')

    def history(self,events,width=36):
        return self.m.historical(date(2011,1,31),width,events,[],{'Army'},1)

    def test_reclassification(self):
        seq=[self.event('2007-12-31')]
        self.assertEqual(self.history(seq)['cohort'],'emerging')
        self.assertEqual(self.history(seq,84)['cohort'],'established')
        self.assertEqual(self.history([self.event('2008-01-01')])['cohort'],'established')

    def test_direct(self):
        v=self.history([self.event('2008-01-01','direct')])
        self.assertEqual((v['cohort'],v['ii_n'],v['direct_n']),('emerging',0,1))

    def test_future(self):
        e=[self.event('2008-02-29','i')]
        self.assertEqual(self.history(e),self.history(e+[self.event('2011-01-01'),self.event('2013-02-20')]))

    def test_peer_window(self):
        a=np.array([1,2,3,37,38,39])
        np.testing.assert_equal(a[self.span(a,38)],[2,3,37])

    def test_conflict_date(self):
        a=dict(UEI='ABCD1234EF56',Duns='123456780',start=date(2008,1,1),end=None,**{'Award Year':'2008'})
        b=dict(a,Duns='456712389',start=date(2008,8,1))
        self.assertEqual(self.m.conflict_dates([a]),{})
        self.assertEqual(self.m.conflict_dates([b,a])[a['UEI']],b['start'])

    def test_outcome(self):
        def label(d,reuse=None):
            return self.m.label(date(2010,1,31),'x',{'x':[(date.fromisoformat(d),'c',42,1)]},
                defaultdict(list),defaultdict(list),{'x':{}},reuse or {},{})
        self.assertEqual(label('2012-01-31'),1)
        self.assertEqual(label('2012-02-01'),0)
        self.assertEqual(label('2010-01-31'),0)
        self.assertIsNone(label('2011-01-31',{'c':date(2012,2,1)}))
        self.assertEqual(label('2011-01-31',{'c':date(2013,2,1)}),1)

    def test_unknown(self):
        t=date(2010,1,31)
        self.assertIsNone(self.m.label(t,'x',defaultdict(list),{'x':[(t,date(2010,2,1),'date')]},
                                       defaultdict(list),{'x':{}},{},{}))

    def test_eligibility(self):
        rows=[dict(first=True,**{'36':dict(cohort='emerging'),'84':dict(cohort='established')})]
        self.assertTrue(self.ev.indicators(rows,'36')['discovery'][0])
        self.assertFalse(self.ev.indicators(rows,'84')['discovery'][0])

    def test_separation(self):
        self.assertEqual(self.m.HOME.parts[:2],('artifacts','5b2'))
        self.assertNotIn(self.m.DEST,self.m.HOME.parents)
        self.assertLess(self.m.CAP,date(2021,7,1))

    def test_saved_folds(self):
        if not self.ev.FILE.exists(): self.skipTest('requires experiment cache')
        rows=self.ev.load()
        for year in self.ev.YEARS:
            ti,vi=self.ev.partition(rows,year,'extended')
            self.assertLess(self.m.deadline(date.fromisoformat(rows[ti[-1]]['origin']),30),date(year,1,31))
            self.assertEqual(self.ev.partition(rows,year,'extended'),(ti,vi))
            self.assertGreaterEqual(len({rows[i]['origin'] for i in ti}),24)
            self.assertFalse(set(ti)&set(vi))

    def test_determinism(self):
        rows=[dict(firm=str(i),origin='2012-01-31',first=True,y=i%2) for i in range(20)]
        scores=np.ones(20)*.5
        self.assertEqual(self.ev.policies(rows,scores),self.ev.policies(rows,scores))
        self.assertAlmostEqual(self.ev.calibration(np.array([0,1]),np.array([.5,.5]),np.ones(2)),0)

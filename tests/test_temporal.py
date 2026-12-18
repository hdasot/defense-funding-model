import unittest
from pathlib import Path
import numpy as np


@unittest.skipUnless(Path('artifacts/5a/diagnostic.json').exists(),'requires development cache')
class Temporal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from src.models import domain
        from src.models import temporal_focus
        cls.m,cls.f=domain,temporal_focus
        cls.age=np.arange(30)
        cls.firms=np.repeat(np.arange(10),3)
        cls.branch=np.array(['a']*6+['b']*24)

    def test_psi(self):
        a=np.array([0,0,1])
        b=np.array([0,1,1])
        self.assertEqual(self.m.psi(a,a,None,None),0)
        self.assertAlmostEqual(self.m.psi(a,b,None,None),.5*np.log(2.5/1.5))

    def test_js(self):
        a,b=np.eye(2)
        self.assertAlmostEqual(self.m.js(a,b),np.log(2))
        self.assertEqual(self.m.js(a,b),self.m.js(b,a))
        self.assertAlmostEqual(self.m.kl(a,np.array([.5,.5])),np.log(2))

    def test_distances(self):
        a=np.arange(4.)
        r=self.m.distances(a,a+2,None,None,False)
        self.assertEqual(r[7],.5)
        self.assertEqual(r[8],2)

    def test_edges(self):
        x=np.ones(8)
        a,b=self.m.hist(x,np.array([0.,1.,2.,np.nan]))
        self.assertEqual(len(set(b)),4)
        np.testing.assert_equal(a,self.m.hist(x,x*999)[0])

    def test_categories(self):
        a,b=self.m.hist(np.array(['NA','a']),np.array(['NA','new category']),cat=True)
        self.assertEqual(a[0],b[0])
        self.assertNotEqual(a[1],b[1])

    def test_domain(self):
        for a,b in self.m.folds(self.age%2,self.firms):
            self.assertFalse(set(self.firms[a])&set(self.firms[b]))

    def test_time_leakage(self):
        allowed={'priorI','priorII','priorUSD','recency','tenure','frequency','hhi','amount','p24',
                 'similarity','branch','words','semantic'}
        self.assertEqual(set(sum(self.m.FAMILIES.values(),[])),allowed)

    def policy(self,k):
        return self.m.strategy(self.age,self.firms,self.branch,k)

    def test_recency(self):
        h,w=self.policy('half12')
        self.assertAlmostEqual(w[12]/w[0],.5)
        self.assertAlmostEqual(w.mean(),1)

    def test_ess(self):
        self.assertEqual(self.m.ess(np.ones(10)),10)
        self.assertAlmostEqual(self.m.ess(np.array([2.,1.])),1.8)

    def test_rolling(self):
        h,w=self.policy('roll24')
        self.assertEqual(h.sum(),24)
        self.assertFalse(h[24])
        self.assertIsNone(self.policy('roll36'))

    def test_balanced(self):
        h,w=self.policy('component')
        self.assertAlmostEqual(w[:6].sum(),w[6:].sum())
        w=self.m.weights([1,2,2])
        self.assertAlmostEqual(w[0],sum(w[1:]))

    def test_calibration(self):
        self.assertFalse(self.f.mature('2016-01-31','2018-07-31'))
        self.assertTrue(self.f.mature('2016-01-31','2018-08-31'))
        self.assertEqual(self.f.readiness()[0][2],0)

    def test_sealed(self):
        for t,v in self.m.D['blocks'].values():
            self.m.check_split(t,v)
            self.assertLess(max(self.m.R[i]['origin'] for i in v),'2019')

    def test_perturbation(self):
        rows=[dict(origin='2012-01-31',firm=1),dict(origin='2013-01-31',firm=2),
              dict(origin='2018-12-31',firm=3)]
        def fit_inputs():
            a=[r for r in rows if self.f.mature(r['origin'],'2016-01-31')]
            return self.m.strategy(np.array([12,0]),np.array([r['firm'] for r in a]),np.array(['a','b']),'firm24')[1]
        w=fit_inputs()
        rows[-1].update(firm=1,y=1,amount=10000000)
        np.testing.assert_equal(w,fit_inputs())

    def test_bootstrap(self):
        y=np.arange(12)%2
        t=np.arange(12)
        g=self.m.calc(y,t,t,y*.8+.1)
        a=self.m.paired(y,t,y*.8+.1,y*.6+.2,g,g)
        self.assertEqual(a,self.m.paired(y,t,y*.8+.1,y*.6+.2,g,g))

    def test_screen(self):
        ix=self.m.SETS['2018']
        p=np.linspace(.1,.9,len(ix))
        v=self.m.once(ix,p)
        self.assertEqual(v[2],v[4])
        self.assertEqual(v[10],0)
        self.assertEqual(v,self.m.once(ix,p))

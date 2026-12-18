import unittest
from src.models.reliability import (stages,clip,adjust,calibrate,weights,bins,draws,
                                    blocks,deadline,date,json,np,estimate,logit,COLS)


class Reliability(unittest.TestCase):
    def setUp(self):
        self.rows=[dict(origin=t+'-30',firm=i,branch=str(i),extra=[],**{'36':dict.fromkeys(COLS,0)})
                   for i,t in enumerate(['2009-06','2011-04','2012-04','2018-04'])]
        self.p=np.linspace(.1,.9,100)
        self.y=np.tile([0,1],50)
        self.f=np.arange(100)

    def test_gap(self):
        self.assertEqual(stages(self.rows),[[0],[2],[3]])

    def test_maturity(self):
        self.assertLess(deadline(date(2014,12,31),30),date(2017,7,1))

    def test_sealed(self):
        with self.assertRaises(ValueError):stages(self.rows+[dict(origin='2021-07-31')])

    def test_scope(self):
        del self.rows[0]['36']
        with self.assertRaises(ValueError):stages(self.rows)

    def test_levels(self):
        _,x,z=blocks(self.rows,[0],[2],'36')
        self.assertEqual(z.shape[1],x.shape[1]+1)
        self.assertEqual(z[1,-1],0)

    def test_calibration_slice(self):
        y=np.r_[self.y,1]
        fit=lambda:calibrate(self.p,y[:100],self.f,np.ones(100),False)
        a=fit()
        y[-1]=0
        self.assertEqual(a,fit())
        self.assertAlmostEqual(adjust(self.p,a).mean(),.5)

    def test_boundaries(self):
        self.assertTrue(np.isfinite(logit(clip([0,1]))).all())

    def test_monotonic(self):
        self.assertTrue((np.diff(adjust(self.p,(-1,.4)))>0).all())

    def test_constant(self):
        self.assertIsNone(calibrate(self.p*0+.3,self.y,self.f,np.ones(100),True))

    def test_sparse(self):
        self.assertIsNone(calibrate(self.p,self.y,np.zeros(100),np.ones(100),False))

    def test_reversal(self):
        y=(self.p<.5).astype(int)
        y[::7]=1-y[::7]
        self.assertLess(estimate(logit(self.p),y,np.ones(100),True)[1],0)
        self.assertIsNone(calibrate(self.p,y,self.f,np.ones(100),True))

    def test_mass(self):
        a,b,c=weights(['a','a','b'])
        self.assertEqual(a+b,c)

    def test_fixed(self):
        np.testing.assert_array_equal(bins(np.array([0,.1,1]),np.ones(3),False),[0,1,9])

    def test_ties(self):
        self.assertEqual(len(set(bins(np.ones(30),np.ones(30),True))),1)

    def test_repeat(self):
        np.testing.assert_array_equal(draws(self.f),draws(self.f))

    def test_replay(self):
        ab=calibrate(self.p,self.y,self.f,np.ones(100),True)
        np.testing.assert_array_equal(adjust(self.p,ab),adjust(self.p,json.loads(json.dumps(ab))))

import unittest
from datetime import date
from src.models.bench import (np, train, design, weights, baseline, metrics, screen,
                              predict, cluster, pickle, ROOT, json, GRID)
from src.models.prepare import folds, deadline


class Models(unittest.TestCase):
    def test_schema(self):
        for k in ('firm','y','id','first_date','ready'):
            with self.assertRaises(ValueError):
                design([{k:1}],[k],['ii_n'])
        with self.assertRaises(ValueError):
            design([{'ii_n':1}],['ii_n']*2,['ii_n'])
        with self.assertRaises(KeyError):
            design([{}],['ii_n'],['ii_n'])

    def test_transform(self):
        a=design([{'ii_n':0,'delta_n':-4}],['ii_n','delta_n'],['ii_n','delta_n'])
        self.assertEqual(a.tolist(),[[0,-4]])

    def test_weights(self):
        np.testing.assert_allclose(weights(['x','x','y']),[.75,.75,1.5])

    def test_history(self):
        r=[dict(cohort=c,ii_n=0) for c in ['unknown','emerging','emerging']]
        y=np.array([0,1,1])
        model=baseline(r,y,np.ones(3),'M1')
        self.assertEqual(predict(model,r).tolist(),[0,1,1])
        self.assertAlmostEqual(predict(model,[dict(cohort='established')])[0],2/3)

    def test_metric(self):
        z=metrics(np.array([0,1]),np.array([.5,.5]),np.ones(2))
        self.assertEqual(z['brier'],.25)
        self.assertEqual(z['roc'],.5)
        self.assertNotIn('slope',z)

    def test_tie(self):
        z=screen(np.array([0,1,1]),np.ones(3),['x','x','b'],['t']*3)['t']
        self.assertEqual(z['n'],2)
        self.assertEqual(z['0.1'],[.5,1,.5])
        self.assertNotIn('10',z)

    def test_cluster(self):
        args=np.array([0,0,1]),[np.zeros(3)],np.array(['x','x','z'])
        draws=cluster(*args)
        np.testing.assert_array_equal(draws,cluster(*args))
        self.assertAlmostEqual(draws.mean(),.5,delta=.04)

    def test_preprocessing(self):
        x=np.array([[0.],[1.],[np.nan],[3.]])
        model,_,ok=train(x,np.array([0,1,0,1]),np.ones(4),.1,.5)
        self.assertTrue(ok)
        self.assertEqual(model[0].statistics_[0],1)
        self.assertEqual(model[-1].l1_ratio,.5)
        p=predict(model,x)
        self.assertTrue(((p>0)&(p<1)).all())
        predict(model,np.array([[1e9]]))
        np.testing.assert_array_equal(p,predict(pickle.loads(pickle.dumps(model)),x))

    @unittest.skipUnless((ROOT/'dev.json').exists(),'requires local extract')
    def test_isolation(self):
        d=json.loads((ROOT/'dev.json').read_text())
        rows=d['rows']
        for r in rows:
            r['origin']=date.fromisoformat(r['origin'])
        self.assertTrue(all(r['origin'].year<=2018 for r in rows))
        for tr,va in folds(rows).values():
            self.assertLess(max(deadline(rows[i]['origin'],30) for i in tr),min(rows[i]['origin'] for i in va))
        def experiment(future):
            records=rows+future
            tr,va=folds(records)['0']
            def xy(ix):
                return (design([records[i]['0'] for i in ix],d['base'],d['base']),
                        np.array([records[i]['y'] for i in ix]))
            x,y=xy(tr)
            z,v=xy(va)
            results=[]
            for c in GRID:
                m,_,_=train(x,y,np.ones(len(x)),c,0)
                p=predict(m,z)
                results.append((float(np.mean((p-v)**2)),c,m[0].statistics_.tobytes(),
                                m[1].scale_.tobytes(),m[-1].coef_.tobytes(),p.tobytes()))
            return min(results),results
        self.assertEqual(experiment([dict(origin=date(2022,1,31),y=0)]),
                         experiment([dict(origin=date(2022,1,31),y=1),dict(origin=date(2026,1,1),y=1)]))

    @unittest.skipUnless((ROOT/'dev.json').exists(),'requires local extract')
    def test_delay(self):
        d=json.loads((ROOT/'dev.json').read_text())
        for r in d['rows']:
            for l in ['1','3','6','slow']:
                self.assertEqual(r[l]['trigger_n'],r['0']['trigger_n'])
                self.assertEqual(r[l]['month_sin'],r['0']['month_sin'])
                self.assertEqual(set(r[l]),set(r['0']))

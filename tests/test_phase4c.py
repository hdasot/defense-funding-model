"""Synthetic boundary tests plus local development cache checks when present."""
import copy
import unittest
from datetime import date
from pathlib import Path
from src.features import appropriations as g


@unittest.skipUnless(all(p.exists() for p in g.FILES),'requires local 4C source files')
class FiscalTests(unittest.TestCase):
    def setUp(self):
        self.a,self.b,_=g.read()

    def test_october(self):
        self.assertEqual(g.fiscal(date(2018,9,30)),2018)
        self.assertEqual(g.fiscal(date(2018,10,1)),2019)

    def test_leap(self):
        self.assertAlmostEqual(g.timing(self.a,date(2016,4,1))['fraction'],78/366)

    def test_fy19(self):
        self.assertEqual(self.a[2019]['govwide_interim_cr_days'],'138')
        v=g.timing(self.a,date(2018,10,1))
        self.assertEqual((v['pending'],v['since']),(0,3))

    def test_fy25(self):
        self.assertEqual(g.timing(self.a,date(2025,3,14))['status'],'unknown')
        self.assertEqual(g.timing(self.a,date(2025,3,15))['status'],'full_year_CR')

    def test_fy26(self):
        self.assertFalse(self.a[2026]['govwide_interim_cr_days'])

    def test_units(self):
        self.assertEqual(g.millions(self.b[2003],'dod'),58103000000)
        self.assertEqual(int(self.b[2025]['law_army_rdte_usd']),14322031000)

    def test_cutoff(self):
        t=date(2017,1,31)
        before=g.timing(self.a,t)
        self.a[2017].update(defense_full_year_enacted='2017-08-01',days_after_fy_start='304')
        self.assertEqual(g.timing(self.a,t),before)
        self.assertEqual(before['pending'],122)
        self.assertIsNone(before['since'])

    def test_revision_gate(self):
        with self.assertRaises(ValueError):
            g.proxy(self.b,date(2017,1,31),track='A')
        for y in (2025,2026,2027):
            self.assertFalse(g.proxy(self.b,date(y,1,31)))

    def test_future_budget(self):
        t=date(2017,1,31)
        p=g.proxy(self.b,t)
        self.b[2017]['gb_dod_rdte_ba_million_usd']='1'
        self.assertEqual(p,g.proxy(self.b,t))
        self.assertEqual(g.proxy(self.b,t,2)['army']['reference'],2015)

    def test_mapping(self):
        p=g.proxy(self.b,date(2017,1,31))
        self.assertEqual(g.exposure(p,[('Army',1),('DARPA',3)]),(None,.25))
        self.assertEqual(g.exposure(p,[('Space Force',1)]),(None,0))
        self.assertAlmostEqual(g.exposure(p,[('Army',1),('Navy',1)])[0],
                               (p['army']['relative']+p['navy']['relative'])/2)


@unittest.skipUnless(Path('artifacts/4a/dev.json').exists() and all(p.exists() for p in g.FILES),'local development cache')
class PeerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from src.models import phase4c as model
        from src.features import dynamic_peers as peers
        cls.m,cls.d=model,peers

    def sample(self,ages,firm,price,text,lag=0):
        np=self.m.np
        ages,firm=np.array(ages),np.array(firm)
        h=self.d.eligible(ages,firm,1,lag)
        return self.d.summarize(ages,firm,firm>0,np.array(price),np.array(text),h,15,True,lag)

    def test_same_month_and_firm(self):
        self.assertEqual(self.sample([0,2],[2,1],[3,4],[.8,.7])['counts'],[0]*3)

    def test_delay(self):
        for k in [1,3,6]:
            v=self.sample([k,k+1],[2,3],[3,4],[.7,.2],k)
            self.assertEqual(v['sim'][0],.2)

    def test_update(self):
        self.assertIsNone(self.sample([0],[2],[3],[.7])['sim'][0])
        self.assertEqual(self.sample([1],[2],[3],[.7])['sim'][0],.7)

    def test_sparse(self):
        self.assertEqual(self.sample([1]*9,[2]*9,[3]*9,[.2]*9)['prices'],[None]*3)
        self.assertEqual(self.sample([1]*10,[2]*10,[3]*10,[.2]*10)['prices'],[1]*3)

    def test_future_award_text_prediction(self):
        m=self.m
        t=date(2017,1,31)
        a,b,_=g.read()
        def row(amount,text):
            v=self.sample([1,-2],[2,3],[1,amount],[.4,text])
            return [v['sim'][0],v['counts'][0],g.timing(a,t)['pending'],g.proxy(b,t)['dod']['growth']]
        before=row(1,.1)
        a[2017]['defense_full_year_enacted']='2017-07-01'
        b[2017]['gb_dod_rdte_ba_million_usd']='5'
        after=row(900,.99)
        self.assertEqual(before,after)
        clf=m.LogisticRegression().fit([[0]*4,[1]*4],[0,1])
        coef=clf.coef_.copy()
        m.np.testing.assert_array_equal(clf.predict_proba([before]),clf.predict_proba([after]))
        m.np.testing.assert_array_equal(clf.coef_,coef)

    def test_vocabulary(self):
        v=self.m.vector4c()
        v.fit(['laser in for will']*3+['radar']*3)
        vocab=copy.deepcopy(v.vocabulary_)
        idf=v.idf_.copy()
        v.transform(['futuretoken laser'])
        self.assertEqual(vocab,v.vocabulary_)
        self.assertEqual(set(vocab),{'laser','radar'})
        self.m.np.testing.assert_array_equal(v.idf_,idf)

    def test_anonymization(self):
        s=self.m.clean('Alpha LLC radar alice@example.org',{'Company':'Alpha LLC'})
        self.assertEqual(self.m.refine(s).strip(),'radar')

    def test_maturity(self):
        for ti,vi in self.m.D['blocks'].values():
            self.m.check_split(ti,vi)

    def test_isolation(self):
        self.assertLess(max(r['origin'] for r in self.m.R),'2019')
        rows=[{'origin':'2021-07-31','y':0}]
        def subset():
            return [r for r in self.m.R+rows if r['origin']<'2019']
        prior=subset()
        rows[0]['y']=1
        self.assertEqual(prior,subset())

    def test_family(self):
        for k,v in self.m.CORE.items():
            if k!='M15':
                self.assertFalse(set(v.split()) & {'N','origin','real','value','count','two','recent'})

    def test_policy(self):
        months={k:[(i,0,True,i) for i in range(20)] for k in range(3)}
        for policy in self.m.POLICIES:
            self.assertEqual(self.m.select(months,policy,416),self.m.select(months,policy,416))


    def test_actual_development_model_ignores_appended_reserved_labels(self):
        m=self.m
        path=m.RUN/'0-M14.json'
        if not path.exists():
            self.skipTest('requires fitted local artifacts')
        ti,vi=m.D['blocks']['0']
        meta=m.json.loads(path.read_text())
        assert m.digest(path.with_suffix('.pkl'))==meta['files']['0-M14.pkl']
        est=m.pickle.loads(path.with_suffix('.pkl').read_bytes())[-1]
        rows=m.R+[dict(origin='2021-07-31',y=0)]
        features=m.json.loads((self.d.BANK/'features.json').read_text())

        def forecast():
            cols=m.D['base']+m.D['extra']
            x=m.design([rows[i]['0'] for i in vi],cols,cols)
            z=[[features[i]['cal'][k] for k in ('pending','enacted','typical')] for i in vi]
            return est.predict_proba(m.np.hstack([x,z]))[:,1]
        before=forecast()
        rows[-1]['y']=1
        m.np.testing.assert_allclose(before,meta['p'])
        m.np.testing.assert_array_equal(before,forecast())

    def test_hashing_future_document_invariance(self):
        m=self.m
        def calculate(future):
            vec=m.HashingVectorizer(n_features=2**18,alternate_sign=False,stop_words='english')
            x=vec.transform(['laser sensor','laser wave',future])
            sim=(x[0]@x.T).toarray()[0]
            return self.sample([0,1,-1],[1,2,3],[10,15,50],sim)
        self.assertEqual(calculate('laser sensor'),calculate('engine material'))

    def test_timing_maturity_boundary(self):
        m=self.m
        self.assertFalse(m.deadline(date(2014,6,30),30)<date(2016,12,30))
        self.assertTrue(m.deadline(date(2014,6,30),30)<date(2017,1,31))

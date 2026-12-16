"""Synthetic unit fixtures only. No learned preprocessing or model training."""
from datetime import date
from math import log,sqrt
from unittest import TestCase
from src.features.history import Event,index
from src.features.math_features import compute,weight,entropy,dispersion,calendar_features
from src.features.pipeline import project,CONFIG,ALLOW
from src.features.validation import profile

T=date(2020,2,29)
U='ABCD1234EFGH'


def event(iso,usd=100,phase='i',branch='Army'):
    return Event(date.fromisoformat(iso),phase,usd,branch,'X')


def raw(day,u=U,d='012345678',phase='Phase I',amount='100',contract='A'):
    return {'Program':'SBIR','Agency':'Department of Defense','Phase':phase,
            'UEI':u,'Duns':d,'Proposal Award Date':day,'Award Year':day[:4],
            'Contract':contract,'Award Title':'Synthetic','Award Amount':amount,
            'Branch':'Army','Topic Code':'X'}


def values(events,lag=0,branches=None,**kw):
    fam,_,_=compute(T,sorted(events),{'Army'} if branches is None else branches,2,lag,CONFIG,**kw)
    return project(fam,CONFIG['active'])


class Features(TestCase):
    def test_month_separation(self):
        x=values([event('2020-01-31'),event('2020-02-01'),event('2020-02-29')])
        self.assertEqual((x['n'],x['trigger_n'],x['last_i_days']),(1,2,29))

    def test_lag(self):
        events=[event('2019-12-31'),event('2020-01-01',phase='ii')]
        self.assertEqual([values(events,L)['n'] for L in (0,1,3,6)],[2,1,0,0])
        self.assertEqual(values(events,1)['prior_ii'],0)

    def test_same_day(self):
        x=values([event('2018-03-01'),event('2018-03-01',phase='ii')])
        self.assertEqual((x['gap_mean'],x['gap_max'],x['tenure_days']),(0,0,0))
        self.assertIsNone(x['gap_sd'])

    def test_missing(self):
        x=values([])
        self.assertEqual(x['n'],0)
        for k in ('last_i_days','last_ii_days','count_hhi','cv_usd','mean_usd','annual_ratio'):
            self.assertIsNone(x[k])

    def test_single(self):
        x=values([event('2018-01-01')])
        self.assertIsNone(x['gap_mean'])
        self.assertIsNone(x['sd_usd'])

    def test_conflict(self):
        x=values([event('2017-01-01')],conflict=date(2018,1,1))
        self.assertIsNone(x['n'])
        self.assertIsNone(x['prior_ii'])

    def test_no_key(self):
        self.assertFalse(index([raw('2011-01-01',u='')])[0])

    def test_doubt(self):
        self.assertIsNone(values([],doubt=date(2017,1,1))['prior_ii'])
        self.assertEqual(values([event('2017-01-01',phase='ii')],doubt=date(2017,1,1))['prior_ii'],1)

    def test_left_edge(self):
        g,c,_=compute(date(2004,1,31),[],set(),1,0,CONFIG)
        self.assertEqual(c,'unknown')
        self.assertIsNone(g['F1']['n_6'])
        self.assertIsNone(g['F1']['n'])

    def test_rolling(self):
        x=values([event('2019-07-31'),event('2019-08-01'),event('2020-01-31')])
        self.assertEqual(x['n_6'],2)
        self.assertEqual(x['n_12'],3)

    def test_half(self):
        for h in CONFIG['half_lives']:
            self.assertAlmostEqual(weight(30.436875*h,h),.5)
        with self.assertRaises(ValueError):
            weight(-1,12)

    def test_decay(self):
        x=values([event('2020-01-31',phase='ii')])
        self.assertAlmostEqual(x['decay_usd_6'],100*weight(29,6))
        self.assertEqual(x['decay_i_6'],0)

    def test_momentum(self):
        x=values([event('2017-05-01',20),event('2018-05-01',30),event('2019-05-01',80)])
        self.assertEqual((x['delta_usd'],x['accel_usd'],x['delta_n']),(50,40,0))
        self.assertAlmostEqual(x['delta_log_usd'],log(81/31))

    def test_hhi(self):
        events=[event('2018-01-01'),event('2018-02-01',300,branch='Navy'),event('2018-03-01',branch='')]
        x=values(events,branches={'Army','Navy'})
        self.assertEqual((x['count_hhi'],x['usd_hhi'],x['origin_share']),(.5,.625,1))
        self.assertIsNone(x['origin_new'])

    def test_entropy_deferred(self):
        self.assertAlmostEqual(entropy([1,1,0]),log(2))
        self.assertIsNone(entropy([0,0]))
        self.assertNotIn('F5',CONFIG['active'])

    def test_variability(self):
        self.assertAlmostEqual(dispersion([1,3]),sqrt(2))
        self.assertIsNone(values([event('2019-01-01',0)]*4)['cv_usd'])
        x=values([event('2019-12-31',80)])
        self.assertAlmostEqual(x['quarter_sd_usd'],sqrt(800))
        self.assertEqual(x['inactive_q_share'],7/8)

    def test_fiscal(self):
        self.assertEqual(calendar_features(date(2022,9,30))['fiscal_remaining'],0)
        self.assertEqual(calendar_features(date(2022,10,31))['fiscal_q'],1)
        self.assertAlmostEqual(calendar_features(date(2022,3,31))['month_sin'],1)

    def test_project(self):
        f,_,_=compute(T,[],set(),1,0,CONFIG)
        self.assertEqual(list(project(f,['F0'])),ALLOW['F0'])
        f['F0']['state']='OBSERVED_POSITIVE'
        with self.assertRaises(ValueError):
            project(f,['F0'])
        self.assertFalse(CONFIG['operational'])

    def test_future_perturbations(self):
        initial=[raw('2018-01-01'),raw('2019-05-01',phase='Phase II',contract='B')]
        def generate(rows):
            data,doubt,conflicts,_=index(rows)
            return [values(data[U],lag,doubt=doubt.get(U,date.max),conflict=conflicts.get(U,date.max))
                    for lag in CONFIG['delays']]
        expected=generate(initial)
        for new in [raw('2020-03-01',amount='123456789'),raw('2024-01-01',phase='Phase II'),
                    raw('2021-02-01',d='987654322'),raw('2021-02-01',u='ZZZZ9876ABCD'),
                    raw('2023-04-01',phase='Phase II',contract='B',amount='987654321')]:
            self.assertEqual(expected,generate([new]+initial))

    def test_deterministic(self):
        rows=[raw('2017-02-01'),raw('2016-01-01',contract='X')]
        self.assertEqual(index(rows),index(reversed(rows)))

    def test_direct(self):
        data=index([raw('2019-05-01',phase='Phase II – Direct to Phase II')])[0]
        x=values(data[U])
        self.assertEqual((x['direct_n'],x['n'],x['ii_n']),(1,0,0))

    def test_invalid_math(self):
        with self.assertRaises(ValueError):
            profile('x',[float('inf')],'test',0)

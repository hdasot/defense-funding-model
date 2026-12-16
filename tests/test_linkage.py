"""Synthetic fixtures only, isolated from the research snapshot."""
from unittest import TestCase
from datetime import date
from src.identity import resolve,name
from src.linkage import discover,evidence,decide,compare
from src.sampling import draw,blind
from src.temporal import window,uncertainty,project,point_identity,limit

D=date(2020,2,29)
U='ABCD1234EFGH'
V='JKLM1234ABCD'
N='012345678'


def row(phase='Phase I',u=U,d=N,title='Water study',year=2021):
    return {'Company':'Example, Inc.', 'Phase':phase,'UEI':u,'Duns':d,'Award Title':title,
            'Agency Tracking Number':'TR1','Topic Code':'code','Branch':'Army',
            'PI Name':'Investigator','Solicitation Number':'S1','Contract':None,
            'Award Year':str(year),'start':D if phase=='Phase I' else date(year,3,1),
            'Proposal Award Date':D,'end':None,'Abstract':'study'}


def run(*others):
    rows=[row(),*others]
    cross=list(resolve(rows))
    blocks,_=discover(rows,cross,100)
    return decide(list(evidence(rows,cross,blocks,'test')))


class Linkage(TestCase):
    def test_name(self):
        self.assertEqual(name('ABC, Inc.'),name('a.b.c. LLC'))

    def test_invalid(self):
        x=list(resolve([row(u='BAD',d='123456789'),row()]))
        self.assertIsNone(x[0]['entity'])
        self.assertEqual(x[1]['entity'],U)

    def test_bridge(self):
        self.assertEqual(list(resolve([row(),row(u=None)]))[1]['entity'],U)

    def test_quarantine(self):
        xs=list(resolve([row(),row(u=V),row(u=None)]))
        self.assertTrue(all(x['entity'] is None for x in xs))

    def test_same_name(self):
        a,b=resolve([row(d=None),row(u=V,d=None)])
        self.assertNotEqual(a['entity'],b['entity'])

    def test_title_change_and_dedup(self):
        pairs=run(row('Phase II',title='New title'))
        self.assertEqual(len(pairs),1)
        self.assertFalse(pairs[0]['title'])
        self.assertTrue(pairs[0]['pi'])

    def test_competition(self):
        self.assertEqual([p['status'] for p in run(row('Phase II'),row('Phase II',year=2022))],
                         ['ambiguous','ambiguous'])

    def test_direct(self):
        self.assertFalse(run(row('Phase II – Direct to Phase II')))

    def test_sequential(self):
        self.assertEqual(run(row('Phase II',title='Sequential Phase II'))[0]['status'],'review')

    def test_missing(self):
        self.assertIsNone(compare(None,'B'))
        self.assertIs(compare('A','B'),False)

    def test_reverse(self):
        self.assertEqual(run(row('Phase II',year=2019))[0]['status'],'contradicted')

    def test_late(self):
        self.assertEqual(run(row('Phase II',year=2025))[0]['horizon'],37)

    def test_boundary(self):
        self.assertEqual(limit(D,12),date(2021,2,28))
        self.assertEqual(limit(date(2020,8,31),18),date(2022,2,28))
        self.assertEqual(window(D,24,limit(D,24),limit(D,24)),'sufficient')

    def test_censoring(self):
        self.assertEqual(window(D,24,D),'insufficient')
        self.assertEqual(window(D,24,limit(D,25)),'reporting uncertain')

    def test_unknown(self):
        for status in ['none','ambiguous','strong','conflict']:
            self.assertEqual(uncertainty(status,'sufficient'),'unknown')

    def test_pit(self):
        self.assertEqual(point_identity([(U,D,D),(V,D,limit(D,12)),(N,None,D)],D),{U})

    def test_excluded(self):
        for key in ['status','future_awards','UEI','title','end']:
            with self.assertRaises(ValueError):
                project({key:('v',D,D)},D)

    def test_draw(self):
        frame=[dict(i=i,stratum=str(i%2)) for i in range(10)]
        sample=draw(frame,4,10)
        self.assertEqual(sample,draw(frame,4,10))
        self.assertAlmostEqual(sum(x['weight'] for x in sample),10)
        self.assertNotIn('stratum',blind(sample[0],[row()]*10,'id'))

    def test_holdout(self):
        from src.run_linkage import OUT,pq
        if not (OUT/'project_key.parquet').exists():
            self.skipTest('No local review frames')
        def records(prefix):
            return {x[k] for kind in ('project','pair')
                    for x in pq.read_table(OUT/(prefix+kind+'_key.parquet')).to_pylist()
                    for k in ('i','j') if k in x}
        self.assertFalse(records('pilot_') & records(''))

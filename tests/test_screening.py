import unittest
from src.models.screening import select, evaluate_lists, POLICIES


class Screening(unittest.TestCase):
    def setUp(self):
        self.months={0:[('a',.9,False,0),('b',.6,True,1)],
                     11:[('a',.99,False,2),('c',.4,True,3)],
                     12:[('a',.99,False,4),('b',.8,False,5)]}

    def picks(self,rule):
        return [x[0] for x,y in select(self.months,rule,416)]

    def test_cooldown(self):
        self.assertEqual(self.picks('cooldown'),[0,3,4])

    def test_no_repeats(self):
        self.assertEqual(self.picks('once'),[0,3,5])

    def test_first(self):
        self.assertEqual(self.picks('first'),[0,3])
        self.assertEqual(self.picks('first-ever'),[1,3])

    def test_future(self):
        for rule in POLICIES:
            initial=select(self.months,rule,416)
            later=select({**self.months,13:[('c',1,False,6)]},rule,416)
            self.assertEqual(initial,later[:len(initial)])

    def test_denominators(self):
        data=[dict(firm=f,y=y) for f,y in zip('abac ab'.replace(' ',''),[1,0,1,1,0,1])]
        x=evaluate_lists(select(self.months,'monthly',416),data,3)
        self.assertEqual(x[:5],[3,6,3,2,1])
        self.assertAlmostEqual(x[6],2/3)
        self.assertAlmostEqual(x[7],1)
        self.assertAlmostEqual(x[8],.5)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            select({0:self.months[0]*2},'monthly',1)

    def test_ties(self):
        seq={0:[('x',.5,True,0),('y',.5,True,1)]}
        choices=[select(seq,'once',i)[0][0][0] for i in range(1000)]
        self.assertAlmostEqual(sum(choices)/1000,.5,delta=.05)

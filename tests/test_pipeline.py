import csv
import io
import unittest
from datetime import date

from src.ingest import load, parse, REQUIRED
from src.audit import limit, ident


class Pipeline(unittest.TestCase):
    # Minimal parser inputs only. No test rows enter the empirical analysis.
    def read(self, **changes):
        buf = io.StringIO()
        writer = csv.DictWriter(buf, sorted(REQUIRED))
        writer.writeheader()
        row = dict(Agency='Department of Defense', Program='SBIR', Phase='Phase I',
                   Company='  ', Abstract='a,\nb', Duns='012345678')
        row.update(changes)
        writer.writerows([row, row])
        buf.seek(0)
        return load(buf)[0]

    def test_loading(self):
        self.assertEqual(self.read()[0]['Abstract'], 'a,\nb')

    def test_duplicates(self):
        self.assertEqual(len(self.read()), 1)

    def test_missing(self):
        self.assertIsNone(self.read()[0]['Company'])

    def test_schema(self):
        with self.assertRaises(ValueError):
            load(io.StringIO('Agency,Phase\n'))

    def test_dates(self):
        self.assertIsNone(parse('2021-02-29'))
        self.assertEqual(limit(parse('2020-02-29'), 24), date(2022, 2, 28))

    def test_agency(self):
        self.assertFalse(self.read(Agency='NASA'))

    def test_program(self):
        self.assertFalse(self.read(Program='STTR'))

    def test_phase(self):
        self.assertTrue(self.read(Phase='Phase II'))
        self.assertFalse(self.read(Phase='Phase II - Direct to Phase II'))

    def test_identifier(self):
        self.assertEqual(list(ident(self.read()[0])), [('Duns','012345678')])
        self.assertFalse(list(ident(self.read(Duns='000000000')[0])))

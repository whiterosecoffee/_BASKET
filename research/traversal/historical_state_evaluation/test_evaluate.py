import unittest
from evaluate import compare

class EvaluationTests(unittest.TestCase):
    def row(self, ident="a", truth=True, baseline=True, candidate=True):
        return dict(episode_id=ident, truth=truth, baseline=baseline, candidate=candidate)
    def test_paired_gain(self):
        r=compare([self.row("a", True, False, True), self.row("b", False, True, False)])
        self.assertEqual(r["delta_tp"],1)
        self.assertEqual(r["baseline"]["precision"],0)
        self.assertEqual(r["candidate"]["recall"],1)
    def test_unequal_coverage(self):
        with self.assertRaises(ValueError): compare([self.row(candidate=False)])
    def test_duplicate(self):
        with self.assertRaises(ValueError): compare([self.row(),self.row()])
    def test_missing_label(self):
        with self.assertRaises(ValueError): compare([self.row(truth=None)])
    def test_numeric_boolean(self):
        with self.assertRaises(ValueError): compare([self.row(candidate=1)])
    def test_empty(self):
        with self.assertRaises(ValueError): compare([])
    def test_null_denominators(self):
        r=compare([self.row(truth=False,baseline=False,candidate=False)])
        self.assertIsNone(r["candidate"]["precision"])
        self.assertIsNone(r["candidate"]["recall"])

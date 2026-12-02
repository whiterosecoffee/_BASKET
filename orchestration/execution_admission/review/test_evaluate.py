import copy
import json
from pathlib import Path
import unittest
from evaluate import evaluate, compare, DIMENSIONS, GATES


def specimen():
    return {'name': 'synthetic', 'revision': 'a'*40,
            'dimensions': {k: {'score': 4, 'basis': 'synthetic test', 'evidence': ['fixture']} for k in DIMENSIONS},
            'gates': {k: {'status': 'unknown', 'evidence': [], 'revision': None} for k in GATES}}


class ReviewTests(unittest.TestCase):
    def test_perfect_score_cannot_override_gates(self):
        r = evaluate(specimen())
        self.assertEqual(r['assessed_score_100'], 100)
        self.assertEqual(len(r['blocking_gates']), 5)
        self.assertFalse(r['execution_authorized'])

    def test_unknowns_are_not_neutral_scores(self):
        c = specimen()
        for row in c['dimensions'].values(): row['score'] = None
        r = evaluate(c)
        self.assertIsNone(r['assessed_score_100'])
        self.assertEqual(r['whole_rubric_bounds_100'], [0, 100])

    def test_partial_coverage_bounds(self):
        c = specimen(); c['dimensions']['contract']['score'] = None
        r = evaluate(c)
        self.assertEqual(r['assessment_coverage_percent'], 85)
        self.assertEqual(r['whole_rubric_bounds_100'], [85, 100])

    def test_bad_scores_reject(self):
        for score in (True, -1, 5, 2.5, float('nan'), float('inf'), '4'):
            c = specimen(); c['dimensions']['contract']['score'] = score
            with self.assertRaises(ValueError): evaluate(c)

    def test_missing_dimension_rejects(self):
        c = specimen(); del c['dimensions']['privacy']
        with self.assertRaises(ValueError): evaluate(c)

    def test_score_needs_evidence(self):
        c = specimen(); c['dimensions']['privacy']['evidence'] = []
        with self.assertRaises(ValueError): evaluate(c)

    def test_gate_pass_requires_revision_and_evidence(self):
        for evidence, revision in (([], 'a'*40), (['fixture'], 'b'*40)):
            c = specimen(); c['gates']['atomic_lease'] = dict(status='pass', evidence=evidence, revision=revision)
            with self.assertRaises(ValueError): evaluate(c)

    def test_all_declared_passes_still_not_authority(self):
        c = specimen()
        for g in c['gates'].values(): g.update(status='pass', evidence=['fixture'], revision='a'*40)
        r = evaluate(c)
        self.assertTrue(r['declared_gates_complete'])
        self.assertFalse(r['evidence_authenticated'])
        self.assertFalse(r['execution_authorized'])

    def test_repeat_preserves_inputs_and_no_winner(self):
        c = specimen(); before = copy.deepcopy(c)
        self.assertEqual(compare([c]), compare([c]))
        self.assertEqual(c, before)
        self.assertIsNone(compare([c])['automatic_winner'])

    def test_duplicate_and_empty_comparison_reject(self):
        for candidates in ([], [specimen(), specimen()]):
            with self.assertRaises(ValueError): compare(candidates)

    def test_comparison_preserves_different_coverage_and_order(self):
        first = specimen(); first['name'] = 'partial'
        first['dimensions']['contract']['score'] = None
        second = specimen(); second['name'] = 'complete'
        r = compare([first, second])
        self.assertEqual([x['name'] for x in r['results']], ['partial','complete'])
        self.assertEqual([x['assessment_coverage_percent'] for x in r['results']], [85,100])
        self.assertIsNone(r['automatic_winner'])

    def test_checked_in_assessment(self):
        doc = json.loads((Path(__file__).parent/'assessment.json').read_text())
        result = compare(doc['candidates'])
        self.assertEqual(len(result['results']), 1)
        self.assertFalse(result['results'][0]['execution_authorized'])


if __name__ == '__main__': unittest.main()

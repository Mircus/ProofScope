from pathlib import Path
import unittest

from proofscope.analyze import analyze_trace
from proofscope.schema import read_trace

ROOT = Path(__file__).resolve().parents[1]


class AnalyzerTests(unittest.TestCase):
    def setUp(self):
        self.trace = read_trace(ROOT / 'examples/traces/chevalley_warning.trace.json')
        self.result = analyze_trace(self.trace)

    def test_concept_detection(self):
        ids = {concept['id'] for concept in self.result['concepts']}
        self.assertTrue({'counting', 'cancellation', 'degree', 'construction'}.issubset(ids))

    def test_no_fake_certification(self):
        self.assertEqual(self.result['verification']['status'], 'NOT_CHECKED')
        self.assertTrue(all(c['status'] == 'INTERPRETIVE' for c in self.result['concepts']))
        self.assertEqual(self.result['backbone_status'], 'HEURISTIC_SELECTION')

    def test_backbone_contains_conclusion(self):
        self.assertIn('s8', self.result['backbone_step_ids'])

    def test_step_depth(self):
        depths = {step['id']: step['depth'] for step in self.result['steps']}
        self.assertEqual(depths['s1'], 0)
        self.assertGreater(depths['s8'], depths['s2'])

    def test_questions_not_claims(self):
        self.assertTrue(self.result['questions'])
        self.assertTrue(all(q['status'] == 'OPEN_QUESTION' for q in self.result['questions']))


if __name__ == '__main__':
    unittest.main()

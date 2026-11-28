"""Regression checks tying committed examples to the current code and to the paper."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from proofscope.cli import main
from proofscope.scan import scan_lean

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / 'examples' / 'reports'


class CommittedReports(unittest.TestCase):
    """examples/reports must be exactly what the current code generates."""

    def _compare(self, argv: list[str], committed: Path) -> None:
        with TemporaryDirectory() as tmp:
            self.assertEqual(main([*argv, '-o', tmp]), 0)
            for suffix in ('json', 'md', 'dot', 'html'):
                fresh = (Path(tmp) / f'proofscope.{suffix}').read_bytes()
                stored = (committed / f'proofscope.{suffix}').read_bytes().replace(b'\r\n', b'\n')
                self.assertEqual(fresh, stored, f'{committed.name}/proofscope.{suffix} is stale')

    def test_chevalley_warning_report_current(self):
        self._compare(['demo'], REPORTS / 'chevalley_warning')

    def test_rotate_add_report_current(self):
        self._compare(['report', str(ROOT / 'examples/traces/rotate_add.trace.json')], REPORTS / 'rotate_add')

    def test_packaged_demo_trace_matches_example(self):
        packaged = ROOT / 'src/proofscope/data/chevalley_warning.trace.json'
        example = ROOT / 'examples/traces/chevalley_warning.trace.json'
        self.assertEqual(packaged.read_bytes().replace(b'\r\n', b'\n'),
                         example.read_bytes().replace(b'\r\n', b'\n'))


class PaperMicrocase(unittest.TestCase):
    """The paper's microcase listing is a real file; the scanner sees exactly its two tactics."""

    def test_swap_conjunction_scan(self):
        trace = scan_lean(ROOT / 'examples/lean/SwapConjunction.lean', 'swap_conjunction')
        self.assertEqual([s.label for s in trace.steps], ['intro', 'exact'])
        self.assertEqual(trace.provenance, 'heuristic-source-scan')
        # The scanner chains tactics in source order; it does not see the
        # conjunction-elimination substep inside the final term (paper, Sec. microcase).
        self.assertEqual(trace.steps[1].depends_on, ('s1',))
        self.assertEqual(trace.steps[1].role, 'conclusion')


if __name__ == '__main__':
    unittest.main()

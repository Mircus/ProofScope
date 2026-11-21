from pathlib import Path
import json
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from proofscope.cli import main
from proofscope.scan import scan_lean
from proofscope.verify import verify_file
from proofscope.analyze import analyze_trace
from proofscope.render import html_atlas, dot_graph
from proofscope.schema import read_trace

ROOT = Path(__file__).resolve().parents[1]


class UserFlows(unittest.TestCase):
    def test_demo_creates_four_outputs(self):
        with TemporaryDirectory() as tmp:
            self.assertEqual(main(['demo','-o',tmp]), 0)
            for suffix in ('html','md','json','dot'):
                self.assertTrue((Path(tmp)/f'proofscope.{suffix}').exists())
            report = json.loads((Path(tmp)/'proofscope.json').read_text(encoding='utf8'))
            self.assertEqual(report['provenance'], 'curated')

    def test_report_cli(self):
        with TemporaryDirectory() as tmp:
            self.assertEqual(main(['report',str(ROOT / 'examples/traces/rotate_add.trace.json'),'-o',tmp]), 0)
            report = json.loads((Path(tmp)/'proofscope.json').read_text(encoding='utf8'))
            self.assertIn('symmetry',{x['id'] for x in report['concepts']})

    def test_scan_clearly_heuristic(self):
        with TemporaryDirectory() as tmp:
            src = ROOT / 'examples/lean/RotateAdd.lean'
            self.assertEqual(main(['scan',str(src),'--theorem','rotate_add','-o',tmp]), 0)
            report = json.loads((Path(tmp)/'proofscope.json').read_text(encoding='utf8'))
            self.assertEqual(report['provenance'],'heuristic-source-scan')
            self.assertGreaterEqual(len(report['steps']),1)

    def test_check_unavailable_for_no_lean(self):
        with patch('proofscope.verify.shutil.which',return_value=None):
            result=verify_file(ROOT/'examples/lean/RotateAdd.lean',tool='lean')
            self.assertEqual(result['status'],'UNAVAILABLE')

    def test_check_blocks_holes(self):
        with TemporaryDirectory() as tmp:
            src=Path(tmp)/'Hole.lean'
            src.write_text('theorem fake : True := by sorry\n')
            with patch('proofscope.verify.shutil.which',return_value='/usr/bin/lean'):
                result=verify_file(src,tool='lean')
            self.assertEqual(result['status'],'UNTRUSTED_HOLES')

    def test_successful_mock_checker_scoped_to_file(self):
        with patch('proofscope.verify.shutil.which',return_value='/usr/bin/lean'):
            with patch('proofscope.verify.subprocess.run') as run:
                run.return_value.returncode=0
                run.return_value.stdout=''
                run.return_value.stderr=''
                result=verify_file(ROOT/'examples/lean/RotateAdd.lean',tool='lean')
        self.assertEqual(result['status'],'FILE_ACCEPTED_BY_LEAN')
        self.assertIn('complete Lean source file only',result['scope'])
        self.assertEqual(run.call_count,1)

    def test_html_escapes_embedded_script(self):
        trace=read_trace(ROOT/'examples/traces/rotate_add.trace.json')
        report=analyze_trace(trace)
        report['title']='</script><script>alert(1)</script>'
        rendered=html_atlas(report)
        self.assertNotIn('</script><script>alert(1)',rendered)
        self.assertIn('\\u003c/script\\u003e',rendered)

    def test_dot_valid_shape(self):
        trace=read_trace(ROOT/'examples/traces/rotate_add.trace.json')
        dot=dot_graph(analyze_trace(trace))
        self.assertIn('digraph ProofScope',dot)
        self.assertIn('"s1" -> "s2"',dot)


if __name__=='__main__':
    unittest.main()

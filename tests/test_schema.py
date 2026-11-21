import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from proofscope.schema import TraceError, parse_trace, read_trace, write_trace

ROOT = Path(__file__).resolve().parents[1]


class TraceSchemaTests(unittest.TestCase):
    def setUp(self):
        self.payload = json.loads((ROOT / 'examples/traces/chevalley_warning.trace.json').read_text(encoding='utf8'))

    def test_chevalley_valid(self):
        trace = parse_trace(self.payload)
        self.assertEqual(len(trace.steps), 8)
        self.assertEqual(trace.steps[-1].depends_on, ('s2', 's7'))

    def test_cycle_rejected(self):
        self.payload['steps'][0]['depends_on'] = ['s8']
        with self.assertRaisesRegex(TraceError, 'cyclic'):
            parse_trace(self.payload)

    def test_duplicate_id_rejected(self):
        self.payload['steps'][1]['id'] = self.payload['steps'][0]['id']
        with self.assertRaisesRegex(TraceError, 'duplicate step'):
            parse_trace(self.payload)

    def test_unknown_parent_rejected(self):
        self.payload['steps'][1]['depends_on'] = ['strange']
        with self.assertRaisesRegex(TraceError, 'unknown dependency'):
            parse_trace(self.payload)

    def test_self_dependency_rejected(self):
        self.payload['steps'][0]['depends_on'] = ['s1']
        with self.assertRaisesRegex(TraceError, 'self dependency'):
            parse_trace(self.payload)

    def test_invalid_evidence_rejected(self):
        self.payload['steps'][0]['evidence'] = {'file': 'x', 'line_start': True}
        with self.assertRaisesRegex(TraceError, 'invalid line range'):
            parse_trace(self.payload)

    def test_roundtrip(self):
        trace = parse_trace(self.payload)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'trace.json'
            write_trace(trace, path)
            self.assertEqual(read_trace(path).steps, trace.steps)

    def test_invalid_schema(self):
        self.payload['schema_version'] = 2
        with self.assertRaisesRegex(TraceError, 'schema_version'):
            parse_trace(self.payload)


if __name__ == '__main__':
    unittest.main()

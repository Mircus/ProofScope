"""ProofScope command-line application. Stdlib-only at runtime."""
from __future__ import annotations

import argparse
from pathlib import Path
import json
import shutil
import sys

from . import __version__
from .analyze import analyze_trace
from .render import write_outputs
from .scan import scan_lean
from .schema import TraceError, read_trace, write_trace
from .verify import verify_file


def _lean_location(trace) -> Path | None:
    if not trace.lean_file:
        return None
    path = Path(trace.lean_file)
    return path.resolve() if path.is_absolute() else (trace.trace_path.parent / path).resolve()


def _generate(trace, target: Path, verify: bool, checker: str) -> int:
    verification = None
    if verify:
        lean_path = _lean_location(trace)
        if lean_path is None:
            verification = {'status': 'UNAVAILABLE', 'scope': 'No Lean file is attached to this trace.'}
        else:
            verification = verify_file(lean_path, tool=checker)
    report = analyze_trace(trace, verification)
    written = write_outputs(report, target)
    for path in written:
        print(f'created: {path.resolve()}')
    print(f'Trust: source provenance={trace.provenance}; verification={report["verification"]["status"]}; concepts=INTERPRETIVE')
    return 0 if not verify or report['verification']['status'] == 'FILE_ACCEPTED_BY_LEAN' else 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog='proofscope', description='Interpret proof traces without confusing interpretations with verification.')
    parser.add_argument('--version', action='version', version=f'ProofScope {__version__}')
    sub = parser.add_subparsers(dest='command', required=True)

    p_demo = sub.add_parser('demo', help='Generate the curated Chevalley–Warning conceptual atlas')
    p_demo.add_argument('-o', '--out', default='out/demo')

    p_report = sub.add_parser('report', help='Produce Markdown, JSON, DOT and self-contained HTML from a trace JSON')
    p_report.add_argument('trace', type=Path)
    p_report.add_argument('-o', '--out', default='out/report')
    p_report.add_argument('--verify', action='store_true', help='Run Lean on associated source; NOT on the conceptual trace')
    p_report.add_argument('--checker', choices=['lean', 'lake'], default='lake')

    p_scan = sub.add_parser('scan', help='Heuristically scan a simple Lean theorem; no elaboration')
    p_scan.add_argument('source', type=Path)
    p_scan.add_argument('--theorem', required=True)
    p_scan.add_argument('-o', '--out', default='out/scan')
    p_scan.add_argument('--verify', action='store_true')
    p_scan.add_argument('--checker', choices=['lean', 'lake'], default='lake')

    p_check = sub.add_parser('check', help='Ask Lean to typecheck a file; checks complete source only')
    p_check.add_argument('source', type=Path)
    p_check.add_argument('--checker', choices=['lean', 'lake'], default='lake')
    p_check.add_argument('--timeout', type=int, default=90)

    sub.add_parser('doctor', help='Find optional Lean/Lake executables')
    args = parser.parse_args(argv)
    try:
        if args.command == 'doctor':
            print(f'ProofScope {__version__}; Python {sys.version.split()[0]}')
            for name in ('lean', 'lake', 'dot'):
                print(f'  {name:5} {shutil.which(name) or "NOT INSTALLED (optional)"}')
            return 0
        if args.command == 'check':
            result = verify_file(args.source, tool=args.checker, timeout=args.timeout)
            print(json.dumps(result, indent=2))
            return 0 if result['status'] == 'FILE_ACCEPTED_BY_LEAN' else 2
        if args.command == 'scan':
            trace = scan_lean(args.source, args.theorem)
            target = Path(args.out)
            target.mkdir(parents=True, exist_ok=True)
            write_trace(trace, target / 'scan.trace.json')
            return _generate(trace, target, args.verify, args.checker)
        if args.command == 'report':
            return _generate(read_trace(args.trace), Path(args.out), args.verify, args.checker)
        if args.command == 'demo':
            trace_path = Path(__file__).parent / 'data' / 'chevalley_warning.trace.json'
            return _generate(read_trace(trace_path), Path(args.out), False, 'lake')
    except (TraceError, OSError, ValueError) as exc:
        print(f'ProofScope error: {exc}', file=sys.stderr)
        return 2
    return 2


if __name__ == '__main__':
    raise SystemExit(main())

<div align="center">

<img src="assets/ProofScope-logo.png" alt="ProofScope Logo" width="350">

### From Formal Proofs to Mathematical Understanding

</div>
# 🔬 ProofScope

**From verified proofs to mathematical ideas.** A minimal, evidence-aware research prototype for extracting *candidate* mathematical mechanisms, explanatory backbones, and counterfactual questions from Lean-oriented proof traces.

> **ProofScope v0.1 is a working prototype, not an automatic mathematical understanding engine.** It runs a graph analysis over structured traces, highlights concepts with rules, generates reusable HTML/Markdown/DOT/JSON reports, and can invoke Lean to check an attached `.lean` source file. Its explanations and its trace edges are **not** certified by Lean. This distinction is fundamental.

![Status: research prototype](https://img.shields.io/badge/status-research%20prototype-indigo) ![Python >=3.11](https://img.shields.io/badge/python-%3E%3D3.11-blue) ![License MIT](https://img.shields.io/badge/license-MIT-green)

## The big idea

Lean establishes formal correctness. ProofScope is an experimental layer attempting to recover and explore **mathematical structure**: constructions, invariants, reductions, degree obstructions, cancellation, symmetry, and related proof strategies. It makes a strict distinction between:

| Status | Meaning |
| --- | --- |
| `FILE_ACCEPTED_BY_LEAN` | Lean accepted the **entire supplied source file**; says nothing about the interpretation. |
| `INTERPRETIVE` | Concept identified by human annotations or lexical rules; not a theorem. |
| `HEURISTIC_SELECTION` | Selected explanatory steps; not proof minimization. |
| `OPEN_QUESTION` | Hypothesis variation or possible research extension; not established. |
| `UNAVAILABLE` / `NOT_CHECKED` | Formal checker absent or not invoked. |

## In two minutes (Windows PowerShell)

Run these inside a downloaded and extracted `ProofScope` directory:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\proofscope.exe doctor
.\.venv\Scripts\proofscope.exe demo --out out\chevalley
Start-Process out\chevalley\proofscope.html
```

No OpenAI key, Mathlib checkout, paid API, GPU, or Lean installation is needed for the demo. The demo contains a **manually curated proof blueprint**, not a machine-extracted Chevalley–Warning proof.

For Linux/macOS:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/proofscope demo --out out/chevalley
# Open out/chevalley/proofscope.html in any browser
```

## Main commands

```bash
# Curated Chevalley–Warning conceptual atlas
proofscope demo -o out/chevalley

# Create reports from a structured proof trace
proofscope report examples/traces/rotate_add.trace.json -o out/rotation

# Ask Lean to check the associated file (Lean must be installed)
proofscope report examples/traces/rotate_add.trace.json --verify --checker lean -o out/checked

# Naive bootstrap from Lean source: recognizes a subset of single-line tactics
proofscope scan examples/lean/RotateAdd.lean --theorem rotate_add -o out/scan

# Verify a standalone Lean file: does not validate the interpretive trace
proofscope check examples/lean/RotateAdd.lean --checker lean

# Tool availability
proofscope doctor
```

`--verify` and `check` return exit code **2** if Lean is absent, if the source fails to typecheck, or if a conservative `sorry`/`admit` precheck blocks it. The checker runs as a local process and uses no network API.

### Report outputs

Each `report`, `scan`, or `demo` emits:

| Output | Purpose |
| --- | --- |
| `proofscope.html` | Standalone offline interactive proof atlas; searchable evidence and conceptual backbone. |
| `proofscope.md` | Research-friendly narrative, step list, and trust ledger. |
| `proofscope.dot` | Graphviz dependency graph (`dot -Tsvg proofscope.dot -o graph.svg`). |
| `proofscope.json` | Machine-readable report for future experiments and benchmarking. |

`scan` additionally writes `scan.trace.json`, a *syntactic sketch* with deliberately conservative provenance. A scan **does not reconstruct Lean's actual tactic state or DAG**.

## Architecture

```text
              Versioned proof trace (JSON)
                /                    \
     Curated proof blueprint      Lean source scanner
       (human authored)           (heuristic only)
                \                    /
                 +---- trace schema ----+
                         |
                proof-graph validation
                         |
           concept rules + backbone ranking
                         |
                research questions
                         |
       +----------+------+------+---------+
       |          |      |      |         |
     HTML        MD     DOT    JSON   optional Lean check
       |                                   |
     reader                         SOURCE-ONLY RESULT
```

**Important:** the proof graph in this MVP is supplied or approximated. There is no verified correspondence between Lean's elaborated proof and the graph. See [Architecture](docs/ARCHITECTURE.md) for the exact limits and the next research milestone.

## One interesting experiment

Chevalley–Warning says that, for polynomials over a finite field with sum of degrees less than the number of variables, the common-zero count is divisible by the field's characteristic. The provided conceptual atlas extracts the distinctive architecture:

1. A finite-field **zero indicator** encodes the set of solutions as a polynomial sum.
2. Power-sum cancellation annihilates low-degree monomials.
3. The **degree obstruction** forces global vanishing, hence characteristic-divisibility.

The example is **a curated mathematical explanation**, not a new formalization. It is intentionally useful despite the lack of a fully implemented Lean extractor.

## Repository map

```text
src/proofscope/
  cli.py          # CLI orchestration
  schema.py       # validated versioned DAG trace format
  scan.py         # deliberately limited Lean-source scanner
  analyze.py      # concepts, explanatory backbone, research questions
  verify.py       # explicit Lean-file checking boundary
  render.py       # HTML / Markdown / Graphviz / JSON
  data/           # packaged demo trace
examples/
  traces/         # curated illustrative proof DAGs
  lean/           # small Lean test theorem
  reports/        # generated example output
scripts/          # PowerShell installation & publication aids
docs/             # architecture, trust model, research roadmap
tests/            # stdlib unittest suite
.github/workflows/# Python CI (not Lean CI)
```

## Tests

```bash
python -m unittest discover -s tests -v
```

The Python tests run without Lean. `RotateAdd.lean` was authored for Lean 4 but **could not be compiled in this build environment because Lean/Lake are not installed**. Before promoting any checking result to `FILE_ACCEPTED_BY_LEAN`, run the provided `check` command on a machine with a Lean installation.

## Research roadmap

**v0.2 — Real Lean adapter**: Extract elaborated expression dependencies and local proof-state transitions with a Lean 4 module or LeanDojo/repl traces; stabilize an actual provenance mapping and integration tests.

**v0.3 — Certified lemma carving**: Synthesize intermediate conceptual lemmas; ensure each is separately checked and linked to the original theorem.

**v0.4 — Counterfactual experiments**: Formal hypothesis weakening, finite-model counterexamples, and assumption-necessity tests; distinguish proof dependence from logical necessity.

**v0.5 — Proof-to-proof transfer**: Contrast distinct proofs, measure mechanism reuse across problems, and run blinded evaluations with mathematicians.

## Collaborating

Contributions are welcome: Lean export prototypes, graph-theoretic segmentation, verified lemma extraction, mathematical case studies, counterexample generators, and evaluation studies. Read [CONTRIBUTING](CONTRIBUTING.md) and [Trust model](docs/TRUST_MODEL.md).

Designed as an open research artifact in the spirit of **Higher Math for the Impatient** and HoloMathics' experiments in AI-assisted mathematical discovery.

**License:** MIT.


# Contributing to ProofScope

ProofScope asks what makes a formal proof *understandable*, and tries to turn checked proofs into evidence-linked explanations. It is a research instrument, not a product. A sharp counterexample, a misleading-but-plausible explanation caught by a test, or a better definition can be worth more than a large feature.

## Where you can help

| Background | A good first contribution |
| --- | --- |
| Lean metaprogramming | Extract real declaration dependencies or tactic states for a small fixture (paper, Milestone A) |
| Mathematics | Write a curated trace for a proof you know well, with a counterexample showing which hypothesis matters |
| Proof theory, proof complexity | Compare a dependency DAG with a logical flow graph for the same small proof; state precisely what each records |
| Graph algorithms | Propose an episode-segmentation heuristic and a test showing where it fails |
| Python | Tighten the trace schema or the `sorry`/axiom precheck, with tests |
| Mathematics education, cognitive science | Design a small comprehension or transfer study (paper, Section 10) |
| Literature | Verify references, or point out related work the paper misses |

Read the [paper](Paper/main.pdf), the [trust model](docs/TRUST_MODEL.md), the [validation report](docs/VALIDATION.md) and the [TODO list](TODO.md) before proposing a substantial change. The repository is currently private; ask the maintainer for access. The MIT license does not by itself grant repository access.

## Proposing an idea

Open an issue (or contact the maintainer) stating the problem, the input artifacts and assumptions, the proposed claim or experiment, a small example, and a criterion for success. Label conjectures as conjectures. For a heuristic, say what it estimates and what it does not.

## Making a contribution

1. Create a focused branch, for example `extract/declaration-deps` or `case/chevalley-warning-mathlib`.
2. Keep the change small. Separate code, examples and documentation where practical.
3. Write small, falsifiable tests before expanding interpretation rules.
4. Run `python -m unittest discover -s tests -v`. If you change the analyzer or the renderer, regenerate the committed example reports (`proofscope demo -o examples/reports/chevalley_warning` and `proofscope report examples/traces/rotate_add.trace.json -o examples/reports/rotate_add`); the tests fail otherwise.
5. If you add a Lean file under `examples/lean`, check it with `proofscope check <file> --checker lean` (the toolchain is pinned there) and add it to the CI workflow.
6. The paper's LaTeX source is maintained outside this repository. To propose a change to the paper, open an issue citing the section of `Paper/main.pdf`.
7. Open a pull request with the rationale, the exact tests, and known limitations.

## Standards

- **Never present a checker result as validation of an explanation.** `FILE_ACCEPTED_BY_LEAN` concerns a source file, nothing more.
- **Never relabel provenance.** Curated traces stay `curated`; scanner output stays `heuristic-source-scan`.
- **Keep the trust labels honest.** New output must carry a status, and nothing interpretive may be marked as checked.
- **Do not introduce `sorry`, `admit` or custom axioms** in Lean examples.
- **Name the graph.** A metric on a dependency DAG, a logical flow graph and a conceptual graph are different things.
- **Treat comments and retrieved text as untrusted input**, especially for any language-model component.
- **Keep DPT-Lab independent.** Interoperation needs an explicit, optional interface and maintainer approval.
- Use AI tools if helpful, but review their claims, references and code yourself, and disclose material AI assistance.

## Review and credit

Review is based on soundness, honesty about uncertainty, reproducibility and scope. Criticize arguments, not people, and cite prior work. Substantial research contributions will be discussed with the maintainer for acknowledgment or authorship according to actual contribution. By submitting an accepted contribution you agree to license it under the repository's MIT license; do not submit material you lack permission to license.

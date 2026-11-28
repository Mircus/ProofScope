# ProofScope — Research TODOs

A backlog, not an authorization to build everything. Take one well-defined task at a time. The milestones refer to Section 12 of the [paper](Paper/main.pdf); the detailed engineering plan is in [docs/ROADMAP.md](docs/ROADMAP.md) and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## P0 — Release hygiene

- [x] Put the paper's PDF in the repository, built reproducibly (the LaTeX source was later withdrawn from the repository).
- [x] Check every prototype claim in the paper against the code ([docs/VALIDATION.md](docs/VALIDATION.md)).
- [x] Compile the Lean examples with a pinned toolchain; check them in CI.
- [x] Audit every reference; replace `leagent2026` by LeanDojo, remove `quanta2026rh`, restore the Explorable Proofs conference record ([docs/VALIDATION.md](docs/VALIDATION.md) §7).
- [x] `sutherland2026rh` confirmed by the author (page updated 27 November 2026).
- [ ] Record for DPT-Lab's next errata update: Carbone 1999 pages 1–67 (not 1–76); Carbone–Semmes 1999 is an IHES preprint (M/96/64, 1996), not *Colloquium Logicum*.
- [ ] Decide when the repository becomes public; until then the paper says "private, available on request".

## P1 — Milestone A: real extraction

- [ ] Export declaration dependencies from elaborated `Lean.Expr` values for `RotateAdd` and `SwapConjunction`; compare with `#print axioms` and manual inspection. **Good first task.**
- [ ] Capture before/after goals for tactic proofs (InfoTree, LeanDojo-v2 or another tracer); keep them separate from term dependencies.
- [ ] Implement the trust label `TRACE_OBSERVED` only once extraction exists; until then `external-trace` stays an unverified input label.
- [ ] Replace the lexical `sorry`/`admit` precheck with an axiom audit of the checked declaration (detect custom axioms and `sorryAx`).
- [ ] Verify evidence spans against the source bytes, or label them unverified in reports.

## P2 — Milestones B and C: sketches and lemma carving

- [ ] A deterministic episode splitter, with fixtures where it must fail gracefully.
- [ ] The deconstruct–reconstruct macro of the paper's microcase, detected from term structure rather than source text.
- [ ] Lemma carving on one Mathlib proof: propose an intermediate statement, check it in Lean, link it to the target; implement `KERNEL_CHECKED` for that link only.
- [ ] Report the Pareto frontier of candidate explanations instead of a single weighted score (paper, Section 9).

## P3 — Geometric proof complexity

- [ ] For one small sequent-calculus proof, build its dependency DAG and its logical flow graph by hand; document what each records and what a metric on each would mean.
- [ ] Measure the tree expansion of a shared proof DAG on a real extraction; compare with the duplication bounds of Carbone.
- [ ] Survey cut-introduction results (Hetzl et al.) for limits that apply to lemma carving.

## P4 — Milestones D and E: evaluation and scale

- [ ] Build the benchmark families of Appendix C, each with alternate proofs and a known counterexample.
- [ ] Design and pre-register a small blinded comprehension and transfer study.
- [ ] Pilot on a bounded dependency slice of a large formalization.
- [ ] Comparative benchmark on the original, readable and compact Lean editions of the GRH development (paper, §7.4): same five theorems, different source length, elaborated size and checking cost. Proposed only.

## Definition of done

A task is done when its claim, assumptions, example or counterexample, tests and limitations are committed. Code must pass the unit tests and the Lean checks. Interpretations, conjectures and empirical observations stay labelled as such. Tick a box only when the evidence is in the repository.

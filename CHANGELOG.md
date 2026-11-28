# Changelog

## Unreleased — paper v1.1 and validation (software version unchanged: 0.1.0)

- Paper v1.1 in `Paper/` (LaTeX source, bibliography, PDF) with a reproducible Docker build, `Paper/build.sh`.
- Paper: new sections on geometric proof complexity and on the companion project DPT-Lab; a table mapping proposed trust labels to the statuses v0.1 emits; corrected prototype status, microcase listing and references.
- `docs/VALIDATION.md`: every prototype claim in the paper checked against the code; reference audit.
- Fixed: committed example reports were stale (missing a trust note); regenerated, with regression tests.
- Fixed: reports and traces were written with CRLF on Windows; now LF on all platforms.
- Added `examples/lean/SwapConjunction.lean` (the paper's microcase) and `examples/lean/lean-toolchain` (Lean 4.19.0); CI now checks both Lean examples.
- Contributor guide and research TODO list rewritten.
- Bibliography audited entry by entry: `leagent2026` replaced by LeanDojo (NeurIPS 2023), `quanta2026rh` and the uncited `scopeledger2026` removed, Explorable Proofs (UIST 2026) restored, LeanAgent added, several page ranges and DOIs corrected.
- Related work: comparison table by primary purpose; the proposed contribution stated as a combination, with no novelty claimed for existing components.
- Paper: dated addendum (§7.4) on the readable and compact GRH editions of 25 November 2026, with Sutherland's measurements as an example of multidimensional proof complexity; the three editions proposed as a future benchmark.
- `LICENSE` copyright harmonised with DPT-Lab; `scripts/publish_github.ps1` (public repository creation via `gh`) removed.

## 0.1.0 — prototype

- Versioned and validated conceptual proof-DAG JSON format.
- Baseline concept labeling and explanatory-backbone ranking.
- Counterfactual research-question templates.
- HTML, Markdown, DOT, and JSON report generation.
- Conservative optional Lean source-file checker.
- Tiny Lean source scanner with explicit heuristic provenance.
- Chevalley–Warning annotated mathematical example and natural-number Lean theorem.
- Unit tests, docs, Windows publish helpers and GitHub Actions for Python tests.

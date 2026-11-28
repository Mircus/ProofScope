# Validation report: paper v1.1 against prototype v0.1

Date: 28 November 2026. Branch: `publication-v1.1`.

This report checks every claim the paper makes about the ProofScope code and examples against the repository, and records the reference audit done for v1.1. Implementation errors (the code or its committed outputs are wrong) are listed separately from weaknesses of the manuscript.

## 1. Environment

| Item | Value |
| --- | --- |
| Python | 3.11.9 (CI: 3.11 and 3.13) |
| Lean | 4.19.0, pinned by `examples/lean/lean-toolchain`; the examples were also accepted by 4.8.0 |
| TeX | Docker image `texlive/texlive:latest-medium` (TeX Live 2026), via `Paper/build.sh` |
| Graphviz | not installed; `.dot` outputs are not rendered by the tests |

## 2. Results

| Check | Command | Result |
| --- | --- | --- |
| Unit tests | `python -m unittest discover -s tests -v` | 25 tests pass (21 before; 4 regression tests added) |
| Demo | `proofscope demo -o out/demo` | 4 outputs written |
| Lean example 1 | `proofscope check examples/lean/RotateAdd.lean --checker lean` | `FILE_ACCEPTED_BY_LEAN`, exit code 0 |
| Lean example 2 (paper microcase) | `proofscope check examples/lean/SwapConjunction.lean --checker lean` | `FILE_ACCEPTED_BY_LEAN`, exit code 0 |
| `--checker lake` | same files | `FILE_ACCEPTED_BY_LEAN` (works without a Lake project) |
| Committed example reports | `tests/test_examples.py` | identical to freshly generated reports (after the fix in §4) |
| Paper build | `Paper/build.sh` | 26 pages; no LaTeX or BibTeX warnings, no undefined references, no overfull or underfull boxes |

`FILE_ACCEPTED_BY_LEAN` means only that Lean accepted the whole source file. It says nothing about the traces or interpretations, exactly as the paper and `docs/TRUST_MODEL.md` state.

## 3. Paper claims about the prototype

| Paper claim (v1.0 wording unless noted) | Code | Verdict |
| --- | --- | --- |
| Accepts a versioned structured trace and validates graph-like relationships | `schema.parse_trace`: schema version 1, unique ids, known and non-duplicate dependencies, no self-loops, acyclicity, at most 1000 steps | Accurate |
| Identifies candidate concepts through heuristics | `analyze._concepts`: curated tags plus lexical regex rules; every concept `INTERPRETIVE` | Accurate |
| Renders offline HTML, Markdown, JSON and Graphviz reports | `render.write_outputs`; HTML embeds data with `<`, `>`, `&` escaped and loads no remote code | Accurate. Graphviz output is a `.dot` file; rendering it needs Graphviz |
| Limited source scanner | `scan.scan_lean`: single-line `theorem/lemma ... := by` declarations and a fixed list of single-line tactics, chained in source order | Accurate |
| Can invoke Lean to check a supplied source file | `verify.verify_file` with `lean` or `lake env lean`, 90 s timeout | Accurate. A lexical precheck blocks `sorry`/`admit` only; custom axioms, `native_decide` and imported holes are not detected. v1.1 states this in Table 4 |
| Conceptual trace edges are not certified | `analyze` trust notes; `docs/ARCHITECTURE.md` | Accurate |
| "Tested without a Lean installation" (v1.0) | — | Outdated. Both Lean examples now check under Lean 4.19.0. v1.1 updates the paragraph |
| Prototype interface (`demo`, `report`, `scan`, `check` with `--out`) | `cli.main`: `-o/--out` on `demo`, `report`, `scan`; `check --checker` | Accurate |
| Microcase `swap_conjunction` is a "schematic fixture" (v1.0) | — | Now a real file, `examples/lean/SwapConjunction.lean`, accepted by Lean. The v1.0 listing printed `P /\\ Q` (a doubled backslash inside `lstlisting`); fixed to `P /\ Q`, which is valid Lean 4 |
| Trust labels of Table 1 (`KERNEL_CHECKED`, `STATEMENT_MATCHED`, `TRACE_OBSERVED`, ...) | v0.1 emits `FILE_ACCEPTED_BY_LEAN`, `INTERPRETIVE`, `HEURISTIC_SELECTION`, `OPEN_QUESTION`, `NOT_CHECKED`, `UNAVAILABLE`, `UNTRUSTED_HOLES`, `FAILED` | Table 1 is a proposal; it was never claimed as implemented, but the paper gave no mapping. v1.1 adds Table 4 |
| Data contract listing is "a future-oriented schema sketch rather than a claimed current API" | trace schema v1 is much smaller | Accurate as labelled |

## 4. Implementation errors found and fixed

1. **Stale committed reports.** `examples/reports/*/proofscope.{json,md,html}` lacked the trust note "Concept scores are uncalibrated ranking heuristics, not probabilities of mathematical correctness", which the current code emits. Regenerated. `tests/test_examples.py` now fails if they go stale again.
2. **Platform-dependent output.** On Windows, `write_outputs` and `write_trace` wrote CRLF line endings, so reports differed byte-for-byte between platforms. Both now write LF.
3. **No pinned Lean toolchain for the examples.** The paper insists on pinned toolchains, but `examples/lean` had none, so `proofscope check` used whatever Lean was active. Added `examples/lean/lean-toolchain` (Lean 4.19.0). `verify_file` runs Lean in the file's directory, so elan honours the pin.

No defects were found in trace validation, concept labelling, HTML escaping or the Lean invocation.

## 5. Manuscript weaknesses (v1.0) and how v1.1 handles them

| Issue | v1.1 |
| --- | --- |
| No mapping between the proposed trust labels and what the prototype emits | Table 4 added |
| Outdated "not tested with Lean" statement | Replaced with the actual checks |
| Microcase listing typo and "schematic" status | Fixed; real fixture; scanner behaviour on it is described and regression-tested |
| "The public project" — the repository is private (GitHub returns 404 without authentication) | Now "private and available on request" |
| Bold small caps for ProofScope in title and headings are not available in Latin Modern (font substitution warning) | Plain bold in those places |
| `cleveref` and the unused `multirow` are not in the medium TeX Live image | `multirow` removed (unused); the two `\cref` uses replaced by `\ref` |
| BibTeX style lowercased titles ("riemann hypothesis", "Rh lean proof", "Mathlib.fieldtheory...") | Titles brace-protected |
| No discussion of geometric proof complexity | New §8.1 (Statman, Buss, Carbone, Carbone–Semmes, Hughes, cut introduction, Arana–Stafford) |
| No relation to the companion project | New §9 and Table 3; independence stated explicitly |

The mathematics was re-checked line by line: Proposition 3.3 (certificate composition), Proposition 3.4 (NP-hardness by reduction from weighted set cover), the Chevalley–Warning proof (indicator polynomial, power sums, degree bound, characteristic) and the counterexample `f = X^(q-1) - 1` (zero set of size `q - 1`, not divisible by `p`; the degree hypothesis fails since `q - 1 >= 1 = n`). No errors were found.

## 6. Claims about DPT-Lab in §9

Each is checked against DPT-Lab v0.4 (`main` at `8252c9f`). They are stated in the paper as results about intuitionistic propositional natural deduction, not about Lean proofs.

| Paper statement | DPT-Lab source |
| --- | --- |
| Cost of `B` from `A -> B` and `A` is at most their sum plus the rule cost | `DPT.feasibleV_mp`, `DPT.attainable_mp` (`DPT/Spectra/Region.lean`); scalar case `DPT.min_mp` |
| A chain of `n` shared skeletons, each used twice, unfolds to `2^(n+1) - 1` nodes | `DPT/Expansion.lean`; regression probe `DPT.Probe.pn_cost : (pn n).cost + 1 = 2^(n+1)` |
| Cheapest attainable cost vectors form a unique finite antichain of Pareto-minimal profiles | `DPT.Classical.spectrum_basis` |
| Different monotone scalarisations can pick different points | `DPT/Spectra/Examples.lean`: profiles (2,10) and (7,3); ℓ¹ prefers one, the first coordinate the other |

## 7. Reference audit (v1.1)

Spot-checked by web search on 28 November 2026. Entries not listed were not checked individually.

| Reference | Finding | Action |
| --- | --- | --- |
| `alpoge2026`, `leanmathlib2026rh`, `riemannrev2026` | Sources exist and match the description | none |
| `sutherland2026rh` | Not checked directly; secondary sources describe Sutherland's checks as still in progress on 23 November | paper keeps the 21 November account and says so |
| `leandojov2` (arXiv 2611.09048) | Confirmed | none |
| `leanarchitect2026` (arXiv 2601.22554) | Confirmed; also published at ITP 2026, LIPIcs 382, paper 25 | venue added |
| `explorable2026` | Title was wrong; the arXiv title is "Making Written Theorems Explorable by Grounding Them in Formal Representations" and the system is "Explorable Theorems". The UIST venue and DOI could not be confirmed | title and system name corrected; unconfirmed venue and DOI removed |
| `leaninfotree` | URL pointed to a non-standard `leanprover.github.io/hex/` path | changed to the standard API documentation path |
| **`leagent2026`** (`github.com/leanprover/leagent`, `lean-extract`) | **Not found.** Searches return LeanAgent (lean-dojo) and other extraction tools, not this repository | **unchanged; the author must confirm or replace before submission** |
| **`quanta2026rh`** | **The cited title was not found**; the URL path looks unusual | **unchanged; the author must confirm or replace before submission** |
| `scopeledger2026` | In `refs.bib` but not cited | not checked |
| New geometric references | Bibliographic data taken from the DPT-Lab manuscript and checked against standard knowledge; `carbonesemmes1999` appeared in `Collegium Logicum` (DPT-Lab's bibliography says "Colloquium Logicum") | DPT-Lab is frozen; its entry is noted here, not changed |

## 8. Reproduce

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
proofscope check examples/lean/RotateAdd.lean --checker lean
proofscope check examples/lean/SwapConjunction.lean --checker lean
bash Paper/build.sh            # needs Docker; rebuilds Paper/main.pdf from the committed source
git diff --exit-code Paper/main.pdf
```

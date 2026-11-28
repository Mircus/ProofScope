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

### Repository changes (final pass)

- `LICENSE`: copyright notice harmonised with DPT-Lab, "Copyright (c) 2026 Mirco A. Mannucci and contributors"; the license text is otherwise identical to DPT-Lab's. The manuscript keeps the HoloMathics LLC affiliation.
- `scripts/publish_github.ps1` removed: it created a new **public** repository through `gh`. The repository exists and stays private; ordinary Git is sufficient. The Windows quickstart text file `scripts/START_HERE_POWERSHELL.txt` was later removed at the maintainer's request; `scripts/install_and_demo.ps1` and the README cover installation.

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
| Related work described an unverifiable tool (`leagent/lean-extract`) and did not separate ProofScope's contribution from existing systems | Rewritten around LeanDojo, LeanDojo-v2, LeanAgent, LeanArchitect, Explorable Proofs and ProofOptimizer; Table 2 lists each system's primary purpose; the contribution is stated as a five-part combination with no novelty claimed for any component |

The mathematics was re-checked line by line: Proposition 3.3 (certificate composition), Proposition 3.4 (NP-hardness by reduction from weighted set cover), the Chevalley–Warning proof (indicator polynomial, power sums, degree bound, characteristic) and the counterexample `f = X^(q-1) - 1` (zero set of size `q - 1`, not divisible by `p`; the degree hypothesis fails since `q - 1 >= 1 = n`). No errors were found.

## 6. Claims about DPT-Lab in §9

Each is checked against DPT-Lab v0.4 (`main` at `8252c9f`). They are stated in the paper as results about intuitionistic propositional natural deduction, not about Lean proofs.

| Paper statement | DPT-Lab source |
| --- | --- |
| Cost of `B` from `A -> B` and `A` is at most their sum plus the rule cost | `DPT.feasibleV_mp`, `DPT.attainable_mp` (`DPT/Spectra/Region.lean`); scalar case `DPT.min_mp` |
| A chain of `n` shared skeletons, each used twice, unfolds to `2^(n+1) - 1` nodes | `DPT/Expansion.lean`; regression probe `DPT.Probe.pn_cost : (pn n).cost + 1 = 2^(n+1)` |
| Cheapest attainable cost vectors form a unique finite antichain of Pareto-minimal profiles | `DPT.Classical.spectrum_basis` |
| Different monotone scalarisations can pick different points | `DPT/Spectra/Examples.lean`: profiles (2,10) and (7,3); ℓ¹ prefers one, the first coordinate the other |

## 7. Reference audit (final, v1.1)

All 43 entries of `Paper/refs.bib` were checked on 28 November 2026 against a primary source, publisher record, conference listing or bibliographic database. Every entry is cited, and every citation key resolves (checked by script and by the build, which fails on undefined citations).

Status key: **confirmed** — matched against the source given; **author-sourced** — taken from the author's own investigation, not independently confirmed here; **self** — the author's own work.

| Key | Status and source | Change in v1.1 |
| --- | --- | --- |
| `alpoge2026` | confirmed: announcement exists (Lean community post, `riemann-rev`, secondary reports) | none |
| `leanmathlib2026rh` | confirmed: Lean community blog post of 21 Nov 2026 | now also cited for the release (replaces Quanta) |
| `sutherland2026rh` | author-sourced: the author confirmed the page (last updated 27 Nov 2026, 17:27 UTC), including the five theorem statements and their scope; my searches did not index it, but secondary reports cite it | note updated (last updated 27 Nov) |
| `sernau2026grh` | confirmed: repository `lsernau/grh-lean` with readable and compact editions, released 25 Nov 2026 (secondary reports agree) | **added** (addendum §7.4) |
| `sutherland2026short` | author-sourced: `math.mit.edu/~drew/shortgrh/`, source of the line counts (299,902 / 76,149), export sizes (4.49 GB / 5.17 GB) and the `lean4lean` resource difference; not indexed by search | **added**; no title is given because none was confirmed |
| `rubinstein2026guide` | confirmed: Waterloo page "Alpöge/Claude proof of the Generalized Riemann Hypothesis"; date 27 Nov is author-sourced | **added**
| `riemannrev2026` | confirmed: GitHub repository `nasqret/riemann-rev` | none |
| `demoura2021lean` | confirmed: Springer, CADE-28, LNCS 12699, pp. 625–635 | series and volume added |
| `mathlib2020` | confirmed: ACM, CPP 2020, pp. 367–381 | none |
| `leaninfotree` | API documentation path | URL corrected earlier in v1.1 |
| `leandojo2023` | confirmed: NeurIPS 2023 Datasets and Benchmarks (oral), arXiv 2306.15626, nine authors | **added** (replaces `leagent2026`) |
| `leandojov2` | confirmed: arXiv 2611.09048 | none |
| `leanagent2025` | confirmed: ICLR 2025 poster, arXiv 2410.06209 | **added** |
| `leanarchitect2026` | confirmed: arXiv 2601.22554 and ITP 2026, LIPIcs 382, paper 25 | venue added |
| `explorable2026` | author-sourced: UIST 2026, DOI 10.1145/3830398.3830614, conference PDF on Andrew Head's site. My searches found only the arXiv version (titled "Making Written Theorems Explorable…") and could not reach the conference record; the author located the conference version, the DBLP listing and the CMU announcement | **conference title, venue and DOI restored**; arXiv kept as preprint |
| `proofoptimizer2026` | confirmed: ICLR 2026 poster, arXiv 2510.15700 | now `@inproceedings` |
| `deepseekproverv2` | confirmed: arXiv 2504.21801 | none |
| `chainofstates2025` | confirmed: arXiv 2512.10317, seven authors | none |
| `bundy1988` | confirmed: CADE-9, LNCS 310, pp. 111–120, DOI 10.1007/BFb0012826 | pages added |
| `hamami2024` | confirmed: Noûs 58(4), pp. 1073–1106, DOI 10.1111/nous.12489 | pages added |
| `kohlenbach2008` | confirmed: Springer Monographs in Mathematics, DOI 10.1007/978-3-540-77533-1 | none |
| `grunwald2007` | confirmed: MIT Press 2007, Adaptive Computation and Machine Learning series | unconfirmed DOI removed |
| `egg2021` | confirmed: PACMPL 5(POPL), pp. 1–29, DOI 10.1145/3434304 | pages added |
| `nitpick2010` | confirmed: ITP 2010, LNCS 6172, pp. 131–146, DOI 10.1007/978-3-642-14052-5_11 | URL to a 2009 workshop PDF replaced by DOI |
| `irelandrosen1990` | standard reference (Springer GTM 84, 2nd ed., 1990) | series added; now cited for the classical Chevalley–Warning proof |
| `mathlibchevalley`, `mathlibriemann` | Mathlib API documentation pages | none |
| `karp1972` | standard reference (Plenum, pp. 85–103) | none |
| `statman1974` | confirmed: cited as Statman's unpublished Stanford thesis by Carbone (2009) and nLab | none |
| `statman1979` | confirmed: Proc. AMS 75, pp. 104–107, DOI 10.1090/S0002-9939-1979-0529224-9 | DOI added |
| `buss1991` | confirmed: APAL 53, pp. 75–102 (Crossref, author's page) | none |
| `carbone1997` | confirmed: APAL 83(3), pp. 249–299 | none |
| `carbone1999dup` | confirmed against the author's PDF: APAL 100, **pp. 1–67** | page range corrected (was 1–76, as in the DPT-Lab bibliography) |
| `carbone2000` | confirmed: Trans. AMS 352, pp. 2049–2075 | none |
| `carbone2009` | confirmed: APAL 161(2) | none |
| `carbonesemmes1997` | confirmed: Bull. AMS 34, pp. 131–159; arXiv math/9607204 | none |
| `carbonesemmes1999` | confirmed only as **IHES preprint M/96/64, 1996**, which is how the 1997 Bulletin article cites it. No journal publication was found; the "Collegium Logicum" venue proposed earlier in this branch is unsupported | now cited as the IHES preprint |
| `carbonesemmes2000` | confirmed: Oxford University Press, 2000, ISBN 978-0-19-850729-1 | unconfirmed DOI replaced by ISBN |
| `hughes2006` | confirmed: Annals of Mathematics 164(3), pp. 1065–1076 | none |
| `hetzl2014` | confirmed: TCS 549, pp. 1–16, DOI 10.1016/j.tcs.2014.05.018 | DOI added |
| `aranastafford2023` | confirmed: Synthese 202:38, DOI 10.1007/s11229-023-04184-5 | none |
| `proofscope2026`, `dpt2026` | self | `dpt2026` added; marked private |

Removed: `leagent2026` (the repository `leanprover/leagent` and its `lean-extract` tool could not be found by me or by the author; all text depending on it was rewritten around LeanDojo and LeanDojo-v2), `quanta2026rh` (title not found; the Quanta article found in searches concerns the separate October 2026 quasi-Riemann result and is not used), and `scopeledger2026` (uncited, unverified).

Descriptions of external tools now state only what their own papers document: LeanDojo (extraction of proof states, tactics and premises; interaction), LeanDojo-v2 (tracing, training, proof search), LeanAgent (lifelong learning for theorem proving), LeanArchitect (blueprint generation and dependency inference), Explorable Proofs (written proof to formal representation; 16-participant study), ProofOptimizer (language-model proof shortening checked by Lean). The paper claims no novelty or superiority for any of these components; its proposed contribution is stated as a combination (§8, end).

**DPT-Lab errata (for a future errata update; DPT-Lab is frozen and was not changed):** its bibliography has `Carbone1999a` with pages 1–76 (should be 1–67) and `CarboneSemmes1999` in "Colloquium Logicum" (attested only as an IHES preprint).

## 8. Reproduce

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
proofscope check examples/lean/RotateAdd.lean --checker lean
proofscope check examples/lean/SwapConjunction.lean --checker lean
bash Paper/build.sh            # needs Docker; rebuilds Paper/main.pdf from the committed source
git diff --exit-code Paper/main.pdf
```

# Assessment of two external reviews ("Outcome 1", "Outcome 2") and the consolidated delivery

Date: 2026-12-15 · Work packages: W01, W21/W22, W11/W12 readiness · Branch: `review/v2-outcomes-assessment-2026-12-15`, based on `ed87f0a`

## Scope and method

The reviews assessed are:

- **Outcome 1:** an external review of the cluster branch at `07059f9`.
- **Outcome 2:** an external consolidation at `ed87f0a`, with its private delivery package in `manuscript/v2_consolidated_delivery` (excluded from Git).

Every checkable claim was verified against committed artifacts or by rerunning the computation. Specifically:

- **Bootstrap.** The corrected-R7 PIN-cluster bootstrap was rerun on the private frozen arrays (see `research/v2_r7_bootstrap_rerun_2026-12-15/`). It ran three times, as replicas A, B and C on different partitions.
- **Aggregate audits.** Outcome 2's common-strength and paired-township audits were recomputed independently in Python from `per_config.csv` and `township_metrics.csv`. Outcome 2 itself used Node.
- **Track P code.** The code at `ed87f0a` was read line by line against Outcome 1 §6.1, by a read-only subagent. I re-checked the key lines myself.
- **Manuscript.** The 26-page delivery `main.tex` was claim-checked: about 150 values against the CSVs, plus its mathematics and a structural diff against the 32-page draft. This was done by a read-only subagent, and I spot-checked its findings.

Not done:

- no new fits;
- no Track P execution;
- no rendered-page inspection of the 32-page draft;
- no human proof review.

## Summary verdict

| | Outcome 1 | Outcome 2 |
|---|---|---|
| Factual accuracy of numbers | All checked values correct | All committed values correct. The chat-summary township chart showed held-out counts as if they covered both cohorts |
| Key correct calls | R7 grouping defect; Track P not executable; interpretation tightening (equivalence, township, binning); joint-minimum result | Research-question reframing; H/P/F evidence layers; analyses A and B kept separate; outcome-dependent writing rules; tested R7 helper; branch consolidation |
| Main errors or omissions | Overstated the bootstrap defect's materiality, though it was right in principle. The "reversed order" is really unlabelled ordering | The stronger Direct strengths were chosen from E-period outcomes. Score sufficiency is not tested by any planned comparator. Risk decomposition is order-dependent. A visible `\rho` corruption was not caught despite "all pages inspected". Track P not repaired |
| Net value | High: correct triage | High: a usable contract. Its manuscript is a supplementary input, not a base |

Both reviews agree on the decisive point, and I concur: **the historical core is essentially closed; the controlled comparison (Track P) is the missing evidence, and its runner is not executable as committed.**

## 1. Corrected-R7 bootstrap: executed, immaterial, now closed

The defect is real. Legacy extreme groups were ⌈n/10⌉ (low) and ⌊n/10⌋ (high). R7 gives a high group of n − ⌊(9n+1)/10⌋, which is one sale larger whenever n mod 10 ∈ {2,…,9}. Both full cohorts have n mod 10 ∈ {0, 1} (38,290 and 26,641), so full-sample VEI was always exact.

Rerun with identical seeds and draws, using canonical `group_counts` and in-run parity against `vei_approved.vei`:

- **Replicates affected:** 84.1% (held-out) and 85.3% (2025) changed VEI. The maximum change was 0.11 pp; the median was 0.003–0.006 pp.
- **Intervals:** across all 56 VEI interval rows, the largest bound change is **0.029 pp (90%)** and **0.042 pp (95%)**. Point estimates are unchanged, and **no interval changes whether it excludes zero**.
- **Non-VEI results:** unchanged up to 1e-14 (floating point, not bit-identical).
- **Determinism:** replicas A (ou_sloan_batch), B (mit_preemptable) and C (sched_mit_sloan_batch) agree to about 1.3e-13 on every column.

**Disposition:**

- `out/pin_cluster_bootstrap_r7.csv` supersedes the legacy VEI rows. The legacy file is retained unchanged.
- The paired VEI intervals that Outcome 2 withheld can be reported again, from the R7 file.
- Outcome 1 was right that the estimator was not the approved one. The fix was necessary for correctness, but it changes no conclusion.

## 2. Outcome 1: point-by-point

| Claim | Verdict | Evidence |
|---|---|---|
| Table 20 35/35, offsets from development OOF residuals | Confirmed (committed artifacts) | `w02_v1_table_trace/table20_recompute/README.md` |
| Scorecard minima (1.72/3.81/1.64/3.77; 1.26/3.45/0.41/3.22; PRB 0.64/2.84/0.77/3.22; PRD; COD never) | Confirmed | `per_config.csv` recompute |
| Surrogate Nash held-out PRB −0.0454 in range, VEI −12.6 [−14.5, −10.7] unacceptable | Confirmed | |
| 2025 Direct 7.906 PRB −0.0519; joint minimum +0.770% at ρ 10.481 | Confirmed | Recomputed |
| Township median reductions: Surrogate Nash 16%/14%, Direct 7.906 36%/42% | Confirmed (16.3/13.6, 36.0/41.6) | |
| Direct vs affine: +0.193% / −0.120%; \|PRB\| −0.0009 / −0.0022; \|VEI\| −0.50 / −1.52 pp | Confirmed. The held-out RMSE 90% interval [+0.006, +0.395] excludes 0; the 95% interval [−0.022, +0.425] does not | |
| "Reversed cohort order" | **Partly.** `v2_manuscript_assessment/README.md:130` lists both the RMSE (−1.23, −1.74) and COD (+0.29, +0.54) pairs 2025-first without labels, while the rest of the document is held-out-first. The values are not wrong; the labels are missing | Fixed below |
| Bootstrap VEI defect | Confirmed; materiality now measured as ≤0.04 pp (§1) | |
| Track P defects, 15 rows | **13 confirmed, 2 partly, 0 refuted** (§4) | |

I agree with Outcome 1's interpretive corrections, with one addition. The Direct-over-affine \|PRB\| gains have intervals that exclude zero (0.0009 and 0.0022), but they are about 1–3% of the baseline \|PRB\| (0.088 and 0.103). The accurate phrase is therefore "small but consistently signed", not "modest equity benefit".

## 3. Outcome 2: point-by-point

**Verified exactly:**

- **Common-strength minimax:** Direct native point band 2.214% at ρ 18.421; acceptance 1.493% at ρ 10.481. Three native acceptance strengths fall within 2%. All 12 family × convention × criterion minima match.
- **Paired township table:** 37 held-out / 36 forward townships, all counts, medians and sales-weighted means.
- **Risk decomposition (§4.4):** the algebra is correct.
- **Direct/Surrogate formulas:** correct, namely C(f_ρ), the correction cost q²(B−A₀)²/A₀, R*(k*), the fixed-space Surrogate path and its derivative, and weighted score sufficiency.

**Corrections and gaps:**

1. **Township chart in the chat summary.** It labels single counts (37/37, 36/37, 35/37, 32/37, 37/37, 37/37) as "Held-out / 2025". These are held-out only. In 2025 the counts are 36/36, 36/36, **27/36**, **31/36**, **35/36**, 36/36. Surrogate constrained is markedly less uniform in 2025. The committed README is correct.
2. **The stronger Direct strengths 18.4207 and 24.4205 were selected on E-period outcomes.**
   - `docs/research/V2_HISTORICAL_AGGREGATE_AUDIT.md:16` derives them as the forward-2025 strengths that pass the |VEI|-point, 2%-RMSE and level guards.
   - On the archived geometric grid (ratio 1.1514) they skip 15.9986, which fails the 2025 point band at −10.53, and 21.2095.
   - Forward 2025 is the E block of the 2025 Track P origin and lies inside the held-out origin's E window.
   - This conflicts with the contract's own rule ("Do not amend the substantive protocol from the historical exposed outcomes") and with AGENTS.md.
   - **Remedy (author decision):** either drop them, or replace them with the full contiguous grid segment {15.9986, 18.4207, 21.2095, 24.4205}. In both cases record the exposure-motivated origin in the freeze record and keep the results B-only, labelled "exposure-informed coverage". Never let them enter a primary conclusion. The extra cost is two fits per origin and seed.
3. **Score sufficiency is not tested by any planned comparator.**
   - The proposition concerns g_w = E[wY|S]/E[w|S] with w = 1+ρ(Y−EY)².
   - Every committed score map, isotonic fit and residual learner uses unweighted targets (`track_p_posthoc.py:103,109,134`).
   - Track P as designed therefore cannot answer the question that §4.3 says it frames.
   - **Options (author decision):** (a) add one weighted score-only calibrator per Surrogate strength, fitted on C and rematched on M. This is a narrow addition tied to a stated proposition, not an unrestricted expansion. Or (b) state in the manuscript that the proposition motivates, but is not tested by, Track P, and defer it to W08.
4. **The risk decomposition (§4.4) is order-dependent.** The first term uses k_f²; using k_g² gives a different split with the same total. Either report both orderings or the symmetric (average) split. It also needs only k ≠ 0 and Var > 0, not positivity. It is an E-period descriptive diagnostic.
5. **Analysis B is not yet signable.**
   - COD "≤ native+1pp" is implemented as absolute COD points (`closure.py:89`). The protocol (`CCAO_V2_PROTOCOL.md:95,239`) still says "increase ≤ 1 point" [SIGN-OFF], without naming the reference.
   - Protocol §5 ("smallest correction meeting both targets") and R7 (lexicographic) disagree.
   - Both need an explicit author decision in the freeze record.
6. **Delivery manuscript (26 pages).**
   - No numeric mismatches among the roughly 150 traced values. Paired VEI intervals are correctly withheld, and are now releasable.
   - Defects:
     - (i) A `\rho` was turned into a line break by an escape-sequence bug. The affine-benchmark proof renders "…at least hoB²/2" and drops the comparison with f₀. The claim "all 26 pages inspected" therefore did not catch a visible error. The 32-page draft has the correct proof.
     - (ii) 19 hyperref "duplicate destination" warnings, so float links can land on the wrong anchor.
     - (iii) The abstract says "similar aggregate error" although the held-out interval excludes 0. Use "within 0.2%".
     - (iv) The text says normalized minima favour Surrogate. This holds only for the point band; under acceptance, Direct is cheaper under every convention.
     - (v) Prior art omits Ren et al. 2026, Smith 2019 and Beheshti, all of which the 32-page draft cites.
     - (vi) The median-ratio range is attributed to the adopted 2026 standard. Check the adopted document.
     - (vii) Notation overloads: f_ρ, f₀, D, L, A.
     - (viii) "Track P" is undefined jargon.
   - The 32-page draft has 51 references, 4 figures and 6 theorem environments, against 36, 2 and 2 here. **Use the 32-page draft as the base** and port only the net additions: joint-criterion row, common-strength appendix, paired-township table, proxy-figure grouping caveat, Q/spectral formulation with A₀ = 0 case, tuning record, hedged abstract.
   - A private, line-referenced port list is in `manuscript/v2_port_notes_2026-12-15.md`, excluded from Git.

## 4. Track P readiness (code at `ed87f0a`)

Outcome 1's table holds, with two qualifications:

- **#7:** the fallback is logged (`fallback=True`), but it does not check whether affine itself passes. A failed affine *match* crashes the run instead of falling back.
- **#2:** the approval keys exist, but the all-true gate forces a false `fresh_nonexposure=true` on exposed origins.

Further defects that would invalidate a substantive run:

- **Output paths:** no seed or run ID in the path, `--requeue`, and plain overwrites. The relative-path guard is checked before `os.chdir`.
- **Seeds:** the residual-learner seed is fixed at 2025.
- **Unmatched forms in Analysis A:** native and level forms enter A-selection against β*.
- **E leaks into V:** E-row finiteness influences V eligibility.
- **Silent drops:** E metrics drop non-finite candidates without a trace.
- **Category vocabulary:** residual learners learn categories over all blocks, E included.
- **Single failure kills the bank:** one rematch `ValueError` stops the whole bank.
- **No integrity checks:** block counts are never checked against R2, and smoke or mixed-seed metas are not refused.

The 7409393 helpers (`validate_bank`, `select_v`, Analysis B, `write_once`) address several of these, but **none is called by the production runner**. The repo's own `TRACK_P_IMPLEMENTATION_CLOSURE.md:3` says the same.

## 5. Updated gate status

| Gate | Status |
|---|---|
| H1 historical evidence | **Closed**: R28–R35, the R7 rerun (R38), and independent reproduction of R36/R37 |
| H2 authoritative manuscript integration | Open. Base is the 32-page draft; port list ready |
| H3 proof/source review | Open (human) |
| H4 build/visual | Open; delivery build has the defects in §3.6 |
| P0 production runner | **Open, the critical path** (§4) |
| P freeze record | Open. Author decisions needed: §3 items 2, 3 and 5, plus the approval schema |
| P1/P2, M, F, R | Not started / conditional |

## 6. Recommended next instruction (replaces both outcomes' §11/§15 handoffs)

1. **P0 runner repair (cluster agent).**
   - Wire `validate_bank`, `select_v` (R6 against the realized affine V slope), Analysis B and `write_once` into `track_p_posthoc.py`.
   - Add C-only map targets, both `monotone` variants, both fractions and the ORIG_ROOT argument in the sbatch.
   - Add a separate E-evaluation process that reads only the frozen selection hash.
   - Add run IDs with seed in the path, and an exact approval schema separating private, publication and fresh approvals.
   - Exclude unmatched forms from A, and log per-candidate failures instead of aborting.
   - Use a C-only category vocabulary.
   - Then run the malformed-input fixtures and the full 18-task technical smoke through the real wrappers.
2. **Author decisions to record before the freeze:**
   - the strong-Direct strengths (drop, or the contiguous segment with an exposure label);
   - weighted score-only calibrator (add, or defer to W08 with a manuscript disclaimer);
   - the COD reference and units;
   - the Analysis B ordering;
   - approval schema values.
3. **Manuscript.** Integrate into the 32-page draft using the port list, then:
   - report R7 paired VEI intervals;
   - label cohorts in every comparative sentence;
   - describe Direct-vs-affine \|PRB\| gains as "small but consistently signed";
   - use an order-free or symmetric risk decomposition, if used at all;
   - render every page.
4. **Not to do:** no new synthetic sweeps, neural or exact-curvature work, or further general assessments.

## 7. Status update (2026-12-15, evening)

The recommended next steps in §6 have been carried out.

- **Author decisions.** All four were taken, each with the recommended option, and frozen before any substantive fit: [TRACK_P_FREEZE_2026-12-15.md](../TRACK_P_FREEZE_2026-12-15.md).
- **Track P pipeline.** The pipeline was rebuilt with the §4 defects addressed: `research/track_p_production_2026-12-15/`, 8/8 tests, smokes passed, lead and independent code review.
  - The primary bank passed R9 QC.
  - All 9 origin × seed banks were then executed and pass R9 QC (FINDINGS R41).
- **Manuscript.** The private integrated draft now carries the Track P results through generated tables.
  - A Track P claim verifier and the existing historical verifier both pass.
  - The risk decomposition is reported in both orderings, as recommended in §6.3.
- **Unpublished.** Substantive Track P results are not in this repository until the authors approve publication.

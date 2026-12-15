# Assessment of the v2 historical-core manuscript and the two accompanying reviews (2026-12-15)

**Work packages:** W21 (manuscript), W01 (adopted standard), W02 (trace).

**Inputs:**
- Package `manuscript/CCAO_v2_historical_core_package` (untracked; author draft; must not be committed). All 17 entries in its SHA256SUMS verify.
- Remote branch `review/v2-historical-core-delivery-2026-12-15` at `eee74b2`.
- The two pasted reviews: the "V2 delivery" note and the "Critical assessment of the independent scientific review".
- Local v1 source at commit `7f8b3db1`, which the external reviewer could not access.

**Evidence:**
- [research/v2_manuscript_assessment_2026-12-15](../../research/v2_manuscript_assessment_2026-12-15/README.md): an independent recompute from the 336 frozen per-sale arrays, plus three prediction-only extensions.
- The Table 20 recompute in `research/closure_stage2_execution_2026-12-15/w02_v1_table_trace/table20_recompute/`.

**Status labels:**
- *Verified*: reproduced here from source or arrays.
- *Exploratory*: new retrospective computation on inspected cohorts.
- *Judgement*: reviewer opinion.

Nothing here is confirmatory.

## 0. Bottom line

1. **Accuracy (verified).** The v2 manuscript is numerically accurate, except for **three transcription errors in its external-county table** and a few small wording fixes (§4). Every v1-cited value checked matches the v1 source: Tables 2, 11, 16, 17, 20 and 21 and the bootstrap paragraph. Every new value reproduces from the per-sale arrays at displayed precision. The new values are VEI with intervals, the normalised costs, the minima and counts, the oracle table, the dispersion table, the PRB components, the shape counts and Figure 2's 240 bins. The source compiles cleanly (22 pages, no warnings). The mathematics is correct (checked by hand, §2). The pasted reviews' numerical claims, including the VEI-acceptance extension, also reproduce exactly.
2. **Gaps (judgement).** The manuscript is not yet complete or submission-ready, for three kinds of reason.
   - **Integration gaps, already acknowledged in v2:**
     - v43 is not integrated, although it *is* accessible locally (§4).
     - The original Figures 1 and 7 and the full bibliography are missing.
     - Author approval has not been given.
   - **The Table 20 gate is now closed.** The local recompute reproduces 35/35 cells, so the release-gate item "Table 20 recovery uninspected" should be removed.
   - **Substantive gaps not recognised by v2 or by either review:**
     - (a) The adopted-standard framing uses VEI only. COD is outside the adopted range for every model tested, and PRB is inside its range for some selected configurations (§3.1).
     - (b) Figure 2's "bottom-bin overvaluation" is largely an artefact of binning by sale price (§3.2).
     - (c) Within-township regressivity is larger than countywide and barely moved (§3.3).
     - (d) The method comparisons have no uncertainty. A PIN-cluster bootstrap now supplies it, and shows Direct is statistically indistinguishable from simple affine rescaling (§3.4).
     - (e) The Wang et al. (2023) precedent is mis-described by the reviewer, is closer to Surrogate than stated, and was already cited in v1 (§4, §5).
     - (f) 17 of v1's 24 tables, most figures, four theoretical results with proofs and 27 of 58 references are dropped. Several of those references are still needed (§4).
3. **Experiments (judgement).** Yes to Track P, the one experiment that answers the paper's open question. No to anything else new. Its cost is trivial (§6), and it is blocked only by author sign-off of protocol v0.3 R10, which the code enforces. Do **not** resume synthetic sweeps, NN or exact-boosting work. The historical-core paper needs no new fits.

## 1. What was verified, and how

All of the following reproduce; details are in the run README.

| Claim group | Source of truth | Result |
|---|---|---|
| Baseline table (Table 1): R²_P, log-RMSE, PRB, VEI and interval | v1 Table 2; arrays | match (linear held-out VEI −11.57 [−13.62, −9.52], *acceptable* by overlap) |
| Selected table (Table 2), 50 cells | arrays | all match |
| PRB reductions: 26.0, 29.9, 23.6, 27.0, 31.2/22.0, 48.6, 39.4% | arrays | match. The abstract's "24–30%" rounds 23.6 to 24; the discussion's "22–49%" includes Surrogate constrained 2025 at 21.97% |
| Bootstrap PRB intervals | v1 `main.tex` l.1354 | match |
| Table 16 rescaling b = 1.160458: slopes −0.0106/−0.0266, VEI +14.77/+11.37, RMSE +6.1/+5.3% | v1 Table 16 | match |
| Table 17 matched-development values and the counts "4 of 5", "all five", "four" | v1 Table 17 | match |
| Calibration table (Table 20) | v1; local recompute from 45 parquet files | 35/35 match, two independent routes, maximum difference 0 |
| Township SD 2.2→3.1/4.0 and 2.7/2.6/2.3 | v1 Table 21 (median columns) | match; but see §3.3 |
| Point-band minima 1.72/1.64 (D), 3.81/3.77 (S); normalised 2.85/2.75, 2.38/3.05, 2.69/2.56, 2.13/2.75 | arrays | match |
| 2% guard counts 2/0/3/0 (native), 0 otherwise; 3% counts 7/1/1, 0/1/1, 5/4/4, 0/0/2 | arrays | match |
| Centred costs: Direct +0.61/+0.56 (held-out), +0.05/+0.10 (2025); Surrogate Nash 3.05→2.32, 1.67→1.41 | arrays | match |
| Matched-oracle RMSE (+0.122, −0.036, +0.455, +1.057; −0.025, −0.029, +0.424, +1.015) and G | arrays; shape audit | match. Text says "at most 2.41%" where the table shows 2.40 (trivial) |
| RMS deviations 0.04760…0.06356; weak-penalty references 0.04071/0.03651/0.04290/0.03961 | arrays | match |
| PRB components (Table 10) | arrays | match; identity holds to 3e-16 on all 336 arrays |
| Shape counts 59/82 and 75/82, ranges, minima 0.859/0.759 | `shape_polarization.csv` | match |
| Figure 2, 240 bins | original P0 CSV; arrays | match (maximum difference 5e-13) |
| Remote acceptance audit: counts 19/33/18/30, minima, ρ = 7.906 and intervals, R6 equality | arrays (independent of the `.mjs` script) | match |
| Data provenance: 48,212/44,299; 30 of 95 revised predictors; 20,988 overlap; folds | stage II audits; v1 Table 11 | match |

Not re-verified:
- the external-county Table 11 (v1 Table 23);
- the MAE/PRD/MKI/ΔNL appendix values, which were traced in W02 but not recomputed for ΔNL;
- the historical normalised ΔNL, which needs the original spline estimator.

## 2. Mathematics (verified by hand)

All of these are correct as stated, with their assumptions:
- Proposition 1, including the shrinkage formula C = (A₀ − B)/(1 + ρA₀/2) and the cost q²|β|/(1 − |β|);
- the Surrogate conditional-moment solution, including the 3/4 derivative bound in the symmetric homoskedastic case;
- the shape law and its peak at slope neutrality;
- the Murphy-type risk decomposition;
- the matched-oracle identity;
- the exact PRB decomposition, also checked numerically.

Two small precision fixes:
- **Proof sketch of Proposition 1.** "its squared covariance penalty is at least B²" should read ρB²/2 under the stated ρC²/2 convention.
- **PRB identity.** As the review says, state the population moment conditions: E[Y² + e² + exp(2e)] < ∞, a positive finite median ratio and 0 < Var(L) < ∞.

The weighted score-sufficiency identity the review proposes, R_w(g_w) − R_w(f_w) = E[w(g_w − f_w)²], is correct. The cross term vanishes by the conditional first-order condition. It already exists as T12 in `docs/research/SHAPE_TRANSFER_THEORY.md`. Add it with a short proof, as the review recommends.

The ρ convention is identical in v1 and v2 (§4), so published strengths are comparable.

## 3. Substantive issues not identified by v2 or by either review (exploratory evidence)

### 3.1 The "assessment-standard attainment" framing is VEI-only and therefore incomplete

The approved Standard (W01 record) retains these reference ranges:
- |PRB| ≤ 0.05;
- PRD 0.98–1.03;
- COD 5.0–15.0 for residential improved;
- median ratio 0.90–1.10.

On the 82-point paths (`standards_scorecard_paths.csv`):

- **COD.** No configuration of either family, in either cohort, reaches the countywide COD range. The countywide COD is 20.8–24.5. Neither baseline reaches it either: ordinary LightGBM is at 21.3–21.6 and linear at 24.3–24.7. Correction changes COD by tenths of a point. The binding horizontal-uniformity gap is therefore one that covariance correction cannot close. That is consistent with the paper's own information-versus-correction argument, and it should be stated.
- **PRB.** |PRB| ≤ 0.05 is cheap for Direct: +0.64% native log-RMSE on held-out at ρ = 4.5, and +0.77% in 2025 at ρ = 10.5. Surrogate needs +2.84% and +3.22%. **Surrogate Nash on held-out (PRB −0.0454) already meets the PRB range while VEI calls it unacceptable.** The two adopted vertical measures disagree on the same configuration. The paper should report this; it strengthens its measurement thesis.
- **PRD.** In 2025 no Direct configuration reaches 0.98–1.03. Elsewhere it costs ≥ 3.7% for Direct and ≥ 8.7% for Surrogate.
- **All five ranges together:** 0 configurations.

**Recommended text.** Add one paragraph and a compact table, either in the Table 2 area or in an appendix, giving the selected configurations' status against all adopted ranges. Add one sentence that VEI point-band attainment implied |PRB| ≤ 0.05 on every tested configuration, but not the reverse. Caveats to state:
- The ranges apply to final values within strata.
- These are research model values over a pooled county.
- The minima are retrospective.

### 3.2 Figure 2 binning artefact

Binning ratios by *observed sale price* mechanically raises low-bin ratios when sale prices are noisy. This is the reason the Standard groups by the proxy V.

Lowest-bin median ratio of custom-zero:

| Binning variable | Held-out | 2025 |
|---|---|---|
| Sale price | 1.71 | 1.78 |
| Proxy V | 1.39 | 1.46 |
| Prediction | 0.84 | 0.94 (the pattern reverses) |

Consequences:
- v2 §5.2 says "the lowest bin remains markedly overvalued under all three corrections". The first review calls ~1.586 "an important applied result". Neither statement is robust.
- The *comparative* ordering survives proxy binning (Surrogate 1.29 < affine 1.35 ≈ Direct 1.36 < custom-zero 1.39 on held-out).

**Recommendation:**
- Bin by proxy V in the main figure, matching the VEI convention.
- Keep sale-price binning as a sensitivity.
- Delete the absolute "markedly overvalued" claim, or tie it explicitly to the binning convention and to the regression-to-the-mean literature (McMillen and Singh 2023 are already cited).

A related observation: under proxy binning Surrogate 0.409 has more bins below 0.90 (6 vs 1 for custom-zero on held-out). This mid/upper-range shift deserves one clause.

### 3.3 Local equity: within-township regressivity is larger than countywide and barely reduced

Township summaries for 37/36 townships with n ≥ 100 (`township_summary.csv`):
- The median within-township PRB is −0.143 on held-out and −0.113 in 2025 for custom-zero, against −0.088 and −0.103 countywide.
- Surrogate Nash brings it to −0.120 and −0.097. Direct ρ = 7.906 brings it to −0.092 and −0.066.
- Only 14–38% of townships have |PRB| ≤ 0.05 under any tested model.
- Township median COD is 15.4–16.7. 32–35% (held-out) and 47–50% (2025) of townships are within 5–15, and correction does not change this.

The v2 temporal/local paragraph cites only the township-median SD, which rises from 2.2 to 3.1/4.0 on held-out. It omits that v1 Table 21's township *mean* SD falls in 2025 (6.4 → 5.3/4.0).

Recommendation:
- State that a countywide penalty targets the pooled slope.
- Report within-stratum PRB as a limitation.
- Report both SD columns.

Caveat: within-township PRB is more exposed to price noise, because the price range within a township is narrower.

### 3.4 Method comparisons now have uncertainty, and the result sharpens the paper

Paired PIN-cluster bootstrap: 999 replicates, 36,994 and 26,048 PINs, fixed fits, 90% percentile intervals.

- **Direct vs its evaluation-moment affine oracle.** Every interval for log-RMSE, |PRB| and |VEI| contains 0. This supports v2's "similar aggregate error", stated now with uncertainty.
- **Direct ρ = 1.677 vs the *deployable* development-matched affine map (b = 1.0273):**
  - log-RMSE +0.19% [+0.01, +0.40] on held-out and −0.12% [−0.35, +0.10] in 2025;
  - |PRB| smaller by 0.001–0.002;
  - |VEI| difference −0.5 pp (contains 0) and −1.5 pp.
  - **Practically, retraining with Direct bought nothing over one multiplicative rescaling.** That is the paper's most decision-relevant historical finding, and it should be stated plainly, with uncertainty, in the abstract or conclusions.
- **Surrogate vs its oracle:**
  - log-RMSE +0.4% to +1.1%;
  - COD −0.06 to −0.19 points;
  - |PRB| −0.0005 to −0.0011;
  - |VEI| differences mostly contain 0.
  - So the 15–26% nonlinear-gap reduction translates into *very small* assessor-facing gains at a real accuracy cost. v2 presents the gap reduction as "Surrogate's distinct scientific value". It should also say how little of it reaches PRB, VEI and COD.
- **Direct ρ = 7.906 vs Surrogate Nash.** Direct has lower log-RMSE (−1.2% and −1.7%), lower |PRB| and lower |VEI| in both cohorts, at +0.3 to +0.5 points of COD. This is an ex-post observation on inspected cohorts, not a selection. It shows the historical Nash choice is dominated along the Direct path. The cause is mostly the original ΔNL and tolerance band, which ended the Direct band at ρ ≈ 4.5.
- **Comparison with v1.** The PIN-cluster interval for the held-out Direct constrained log-RMSE increase excludes 0. v1's 200-replicate sale bootstrap reported exclusion only for Surrogate. A one-line note is enough.

## 4. Completeness relative to v1/v43

Source: a line-by-line crosswalk of v1 `source/main.tex` against v2 `main.tex`. It is kept privately next to the package as `manuscript/crosswalk_v1_v2_2026-12-15.md` because it quotes the draft. The items below were re-checked against the v1 source.

### Errors in v2 (verified)

1. **External table (v2 Table 11): three wrong Surrogate |PRB|-reduction cells.**

   | County | v2 | v1 Table 23 (W02-traced) |
   |---|---|---|
   | St. Louis County | 70.5 | 71.7 (v2 shows Direct's value) |
   | Allegheny | 54.1 | 66.4 |
   | Miami–Dade | 65.0 | 56.0 |

   With the correct values, Surrogate's |PRB| reduction exceeds Direct's in 6 of 8 counties, and is lower in King and Miami–Dade.
2. **Distance-correlation attribution.** v2 attributes the convention to `assessr` 0.6.0. v1 computed it with the Python `dcor` package.
3. **Implementation-scale sentence.** "Multiplying the pure data-fit objectives by n/2" should read "the complete objective". The stated gradients include the penalty.
4. **Undefined terms.** MAPE is used in the tolerance band but never defined. The [0.90, 1.10] median-ratio guard has no source; v1 cited the IAAO standards.

### ρ convention

Verified consistent, with a scale factor of exactly 1:
- **Direct:** (ρ/2)C² with C = n⁻¹Σeᵢcᵢ in both papers, with the same n/2-scale gradient and Hessian.
- **Surrogate:** ρΨ with weights 1 + ρcᵢ² in both.
- **Normalised strength:** ρ̃ = ρ·Var_train(y) in both.

The published strengths therefore mean the same thing in v1 and v2.

### Release gates v2 calls "inaccessible" that can be closed locally now

- **v43 source:** `paper_final_revision/v43.tex` equals the arXiv `source/main.tex` once comments are stripped.
- **v1 Figure 1:** `source/img/generated_v41/baseline_models_motivation_v41.pdf`.
- **v1 Figure 7:** `source/img/generated_v41/ratio_profiles_cv_selected_v41.pdf`. This is the four-selection profile, including the Nash fits that v2's Figure 2 lacks.
- **Bibliography:** `source/main.bbl`, 58 entries.
- **Table 20:** reproduced 35/35 (see above).

### Dropped or condensed material

**Tables.** v2 keeps tables corresponding to v1 Tables 2, 6, 11, 17, 20 and 23, some in part. It drops the other 17. Those that matter for a referee:
- Table 1, the metric and reference-range table. It is the natural home for the §3.1 scorecard.
- Table 5, the full path anchors. When restored, it needs the MKI fix from W02/R27: 0.948 → 0.967.
- Tables 7 and 16, the post-hoc comparisons.
- Table 9, the ρ = 0 control.
- Tables 22 and 24, the external baselines and selections.

**Figures.**
- Figure 1 is absent.
- Figure 7 is only partly replaced.
- The new Figure 1 (log-RMSE vs VEI) replaces v1 Figures 3 and 6. It plots a different metric pair, so v1's R²_P-versus-four-measures view is gone.
- Figures 2, 4, 5 and 8–16 are dropped.

**Theory.** Dropped with their proofs:
- the finite-sample Direct path result;
- the accuracy-cost proposition;
- the Surrogate weighted-projection result and its local-direction corollary;
- the spectral-path argument;
- the remark on the mechanical in-sample covariance.

v2 replaces them with a population "affine benchmark" proposition and a population weighted-mean formula. These are consistent, but they are different results under different assumptions. *Judgement:*
- For a 22-page historical-core paper, the replacement is defensible.
- The finite-sample Direct path result is the one that ties the theory to the boosting implementation, and it should survive at least in an appendix.

**Bibliography.** v2 has 35 entries against v1's 58: 31 kept, 27 dropped, 4 new. Dropped references that v2 still needs:
- Ren 2026, the age-delta correlation loss, the closest prior art to Direct;
- Beheshti 2019, post-hoc linear correction, which is v2's central benchmark;
- Smith 2019;
- **Wang 2023**, which v1 already cited. The second review's "material addition" is a restoration.
- Doksum–Samarov, the basis of the nonlinear-gap measure;
- Quintos 2020, the origin of MKI;
- the IAAO 2013 standard and the 2026 exposure draft, under which the historical selections were made;
- the IAAO AVM and mass-appraisal standards.

**Reproducibility details lost:**
- centred-label initialisation;
- `colsample_bytree` 0.541 and the native-vs-custom audit;
- grid construction (0.0011–100);
- ΔNL estimator details (5 folds, cubic B-spline, 8 knots);
- the change-point screen;
- bootstrap replicate counts;
- linear-benchmark preprocessing;
- external filter thresholds;
- exact split dates.

Each is a sentence or a table row. Restore them in an appendix.

### Framing change relative to v1 (intended and correct, but needs an explicit statement)

v1's central claim was "while preserving price-scale predictive accuracy". v2 makes accuracy convention-dependent, and reports that all four selections are unacceptably regressive under the adopted VEI. v2 also corrects v1's data-provenance statement: the 2016 rows come from the public file, not from "the extract provided directly by CCAO".

A v2 that replaces v1 on arXiv should state both changes in a short "changes from v1" note. That will not read as defensive.

## 5. Assessment of the two pasted reviews

### "V2 delivery" note

- **Accurate:**
  - all numbers;
  - the integration caveats;
  - "no invented results".
- **Overstated:**
  - "considerable remaining overvaluation at the bottom" (§3.2);
  - "Surrogate's distinct scientific value", without quantifying its small assessor-facing effect (§3.4);
  - "full original bibliography requires authoritative integration", without noting that v43 is locally available.
- **Outdated:** "Reported Table 20 recovery still independently uninspected". It is now reproduced 35/35 by two routes.
- **Omitted:**
  - the COD, PRB and PRD ranges (§3.1);
  - within-stratum equity (§3.3);
  - method-to-method uncertainty (§3.4).

### "Critical assessment of the independent review"

- **Verified:**
  - all acceptance numbers;
  - the R6 robustness;
  - the normalised extension;
  - the weighted score-sufficiency identity, which exists as T12;
  - the integrability condition;
  - the Wang et al. bibliographic data: IEEE TMI 42(6):1577–1589, DOI 10.1109/TMI.2022.3231730.
- **Incorrect characterisation of Wang et al.** The review says their weighting depends on "whether a prediction overestimates or underestimates … rather than the training outcome". In fact their skew parameter λ is a function of **chronological age Y**, the outcome, combined with the residual sign. It is tuned on validation data to drive the delta–age correlation to zero. Their comparator is a prediction-only post-hoc correction, and they report slightly better accuracy than the two-stage approach across 100 fits per dataset. This is a closer precedent than the review admits, both for outcome-dependent training-time correction and for the exact question Track P asks.
  - Position Surrogate as a quadratic, outcome-centred, sign-symmetric relative.
  - Do not claim novelty for training-time correction of outcome-correlated bias.
  - Note that their result motivates, rather than settles, the CCAO comparison.
- **Agree:**
  - the point band stays primary for Track P;
  - acceptance is reported as secondary;
  - "acceptance ≠ equivalence".
  - Add one more caution: the minimum-cost *accepted* configuration sits where the point estimate lies just outside the band. Acceptance is easier in the smaller 2025 cohort, whose intervals are wider. The grid is non-monotone: 26–35 of 81 VEI steps reverse, by up to 2 pp. Cheapest-acceptance minima are therefore optimistic.
- **ArXivSignals discussion: agree** it should not drive the manuscript. It carries no information about correctness.

## 6. Experiments: what to run, what not to run

Covered in the summary for the authors. In short:

- **Run Track P** after protocol v0.3 R10 sign-off. The plan:
  - an 18-fit held-out pilot (about 1 CPU-hour);
  - the R9 QC gate;
  - then 3 origins × 3 seeds, about 9–10 CPU-hours.
- **Add to Track P's prespecified reporting,** without changing selection:
  - the full adopted-range scorecard;
  - township-stratified COD and PRB;
  - proxy-binned profiles;
  - PIN-cluster paired intervals, as already in R8.
- **Do not run:**
  - synthetic sweeps;
  - NN or exact-boosting work;
  - retuned learners before the Track P gates;
  - anything that changes selection using the inspected cohorts.

## 7. Prioritised manuscript changes (proposed; no manuscript file edited here)

| Priority | Change | Basis |
|---|---|---|
| P0 | Fix the three external-table cells (71.7, 66.4, 56.0) | §4, verified against v1 |
| P0 | Remove the "Table 20 uninspected" gate and cite the 35/35 recompute | `table20_recompute/` |
| P0 | Rebind Figure 2 by proxy V, keeping sale-price binning as a sensitivity; drop or qualify "markedly overvalued" | §3.2 |
| P0 | Report all adopted ranges (VEI, PRB, PRD, COD, level) for the selected configurations. State that PRB and VEI disagree for Surrogate Nash on held-out, and that no tested model meets the countywide COD range | §3.1 |
| P0 | Integrate into v43, which is available locally. Restore v1 Figures 1 and 7, the needed references (Ren 2026, Beheshti 2019, Wang 2023, Smith 2019, Doksum–Samarov, Quintos 2020, IAAO 2013 and exposure draft, AVM standard) and the reproducibility details | §4 |
| P1 | State, with PIN-cluster intervals, that Direct is indistinguishable from the deployable development-matched affine map. Quantify how little of Surrogate's shape gain reaches PRB, VEI and COD | §3.4 |
| P1 | Add VEI acceptance minima next to the point-band minima (second review), with the optimism caveat | §5 |
| P1 | Add the weighted score-sufficiency identity (T12) with its proof; add the PRB integrability sentence; correct ρB²/2 in the proof sketch | §2 |
| P1 | Add within-township PRB and COD as a local-equity limitation; report both township SD columns | §3.3 |
| P1 | Describe Wang et al. correctly: an outcome-dependent skew, tuned on validation data, compared with prediction-only post-hoc correction | §5 |
| P2 | Fix the dCor attribution, "complete objective", MAPE definition, "2.41%" → "2.40%"; add a "changes from v1" note | §4 |
| P2 | Keep the finite-sample Direct path result, at least in an appendix | §4 |

## 8. What this assessment does not establish

- No refit, seed or selection uncertainty.
- No fresh cohort.
- No independent human review of the proofs.
- No check of the external-county arrays beyond the v1 trace.
- No check of the 2026 IAAO wording beyond the W01 record.
- The paired intervals condition on the fitted predictions.
- The path minima are optimistic, because they are evaluation-cohort minima.

## 9. Gap-closure status after revision 2 (2026-12-15, same day)

A revised private draft (`manuscript/CCAO_v2_revised_2026-12-15/`, not in Git) implements every P0–P2 item of §7. It builds to 32 pages with no LaTeX warnings. The new tables and figure are generated from committed aggregates by `research/v2_manuscript_assessment_2026-12-15/make_manuscript_tables.py` and `make_profile_figure.py`.

Release gate 3 (tuning provenance) is closed as far as the archives allow (FINDINGS R35).

Still open:
- coauthor/CCAO approval and publication consent;
- integration into the authors' private rev2 source (not accessible);
- the low-necessity v1 references, deliberately not reinstated;
- Track P (gated on R10 sign-off);
- independent human review of the proofs and of the new analyses;
- rendered-page inspection, which the node cannot do because no PDF rasterizer is installed.

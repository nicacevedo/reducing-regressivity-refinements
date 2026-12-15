# Review of the v2 publication-readiness package — 2026-12-15 (W21/W22)

**Status:** additive review note. It is not manuscript text, a publication decision, a protocol amendment or author sign-off. Parent `0612469` (`review/v2-publication-readiness-2026-12-15`), with `1120b94`, `994c47b` and `c5c6e7b` in its ancestry. The reviewed draft is the private standalone package `CCAO_v2_publication_readiness.zip`: SHA256SUMS verified, 238-line `working_draft.tex` plus four table inputs. Its README says it is built on the earlier closure draft, not on the reviewer's rev1. This repository contains no manuscript files. Corrections were applied to a private copy only.

**Bottom line.** The numbers in the draft are now correct. Every quantitative statement checked below reproduces from committed aggregates or from the published v1 text. The hedging is accurate and mostly proportionate. The main remaining weaknesses are presentation and emphasis, not correctness:

1. The draft has no figures.
2. The selected-point framing understates what the full paths show: Direct reaches a given VEI at lower raw log-RMSE than Surrogate.
3. The most theory-relevant new result, that the selected Direct fits behave as near-affine rescalings once the evaluation moments are matched, is stated but not interpreted.
4. The bibliography is an 8-entry stub.

None of these needs a new experiment.

## 1. Verification performed (reviewer agent, not independent human review)

| Item | Method | Result |
|---|---|---|
| Package integrity | `shasum -c SHA256SUMS` | all OK |
| Matched-oracle audit `1120b94` | Standalone Node 22 run of `audit.mjs` on a worktree of the branch; separate Python reimplementation from the three pinned CSVs | Max difference against committed `results.json` = 0. Python reproduces all 12 path counts and all 10 selected-row values. This supplies the standalone CLI run that the audit README lists as not done. |
| Table 1 (selected configurations) | Compared with the `v1_table6_recomputation` / W01 R7-stable audit | match (checked previously at `e2e8442`; inputs unchanged) |
| Ordinary LightGBM vs linear VEI (§2) | `w01_vei_approved_audit.csv`, R7/stable | LightGBM −26.46 (held-out) and −28.58 (2025); linear −11.57 [−13.62, −9.52] and −17.30. Claim holds. |
| Level conventions (§5.3, App. B) | `level_slope_transfer.csv` + W01 | Direct 2025: raw −0.39/−0.36, centered +0.05/+0.10, median −0.05/−0.02. Surrogate Nash: 3.05→2.32 and 1.67→1.41. Minima and counts in Table 3 reproduce. |
| Shape audit (§5.4) | `shape_polarization.csv` | Surrogate negative interactions 59/82 (held-out) and 75/82 (2025). Positive interactions are at ρ ≤ 0.0494 and ≤ 0.00791 and are not contiguous in 2025. Direct negative interactions 3/82 and 42/82 ("reinforces" / "mixed"). Minimum raw gap ratio 0.859 and 0.759. |
| PRB remainder (§5.4) | `prb_mechanism_summary.csv` | ratio term −0.0291 to −0.0390 across 12 configurations |
| Finite expansion (§5.3) | Moments from `994c47b` inputs | b* = 1.010235 and root 1.020470 (2025); held-out Cov(e,f) > 0. Matches. |
| Published v1 statements | arXiv HTML of 2611.27009v1 | 994-tree tuning sentence (§4.2), 20,988 overlapping sales, b = 1.160458 (E.6 Table 16) and Table 20 offset lineage are all verbatim in v1 |
| Build | Tectonic (XeTeX) | 13 pages, 0 overfull/underfull/undefined. pdfLaTeX is not installed here, so the package's pdfLaTeX claim was not rerun. |

## 2. Corrections to the reviewer's own earlier statements

The "Assessment of the revised editorial review" and `2026-12-15_editorial_final_check.md` are correct on the following points. I accept them.

- **Tuning sentence.** Published v1 §4.2 states that LightGBM hyperparameters (994 trees) were tuned on the seven folds using price-scale RMSE before the penalty sweeps. My rev1 removed this sentence as untraceable, which was over-conservative. It is a published historical-method claim. The restored, v1-attributed wording in the new draft is right. What remains unverified is the tuning *artifact* (logs and candidate space), not the published statement.
- **20,988.** This value is stated verbatim in v1 §4.2 and its appendix. It is not a derived number, as I implied.
- **Positive-interaction bounds.** I wrote "ρ ≤ 0.049 / ≤ 0.0079", which excludes the largest positive points (0.0494171 and 0.0079060). The draft's "some very weak tested strengths" is accurate. "Some" is correct because the 2025 positives are scattered among weak strengths, not a contiguous block.
- **Table 16.** The symmetric completion (+6.1% and +5.3% log-RMSE; slopes −0.0106 and −0.0266; VEI +14.77% and +11.37%) is right.

A dated addendum recording this has been added to `2026-12-15_editorial_closure_review.md`.

## 3. What is valuable

The parts worth keeping in the integrated manuscript, in order of value:

1. **Mitigation is not attainment (Table 1 + adopted VEI).** All four selected configurations reduce PRB by 24–49%, yet every one has its 90% VEI upper limit below −10% on both samples. This is the paper's most policy-relevant and robust empirical statement.
2. **β-neutrality is not VEI-neutrality (Table 16 sentence).** The development-neutral rescaling overshoots to *progressive* VEI (+14.77% and +11.37%) at a 5–6% log-RMSE cost. It is a compact, falsifiable demonstration that the training diagnostic and the assessor-facing metric diverge.
3. **The PRB decomposition and its empirical remainder.** The ratio term contributes about −0.03 to −0.04 regardless of configuration. A first-order rescaling that brings the linear term to −0.002 still leaves PRB at −0.033 (held-out, b = 1.07). The draft gives only the range; the single example is the clearer evidence, and rev1 adds it.
4. **Affine benchmark proposition plus the matched-oracle Direct result.** At exactly matched evaluation mean and covariance, the selected Direct fits differ from the affine oracle by −0.04% to +0.12% in centered log-RMSE. Because R(f) − R(g) = k²(1/A_f − 1/A_0), this is a difference in corr(f,Y) at the **fourth decimal** (0.91491 vs 0.91511 held-out at ρ = 1.677). The nonlinear gap is within 2.4%. Empirically, therefore, Direct behaves as a near-affine rescaling, which is what the idealized proposition predicts. The draft states the numbers but not this reading. It should, because the reading connects the theory to the data. It is descriptive: there are no intervals, and the fits are not exact optimizers.
5. **Surrogate changes shape at a correlation cost.** At matched covariance and mean, the Surrogate gap is 15–26% lower, with centered log-RMSE 0.42–1.06% higher (equivalently, lower corr(f,Y)). This is the empirical counterpart of the conditional-moment formula. It is the main reason to keep the Surrogate in the paper.
6. **Level conventions.** Direct's 2025 raw-RMSE "improvement" is mostly level: the Murphy-type decomposition puts it in the level term. This is an important honesty correction relative to v1's raw R² reading.

## 4. What is weak, low-value or mis-weighted

- **No figures at all.** A 13-page empirical paper whose central objects are correction paths and ratio profiles shows neither. The readiness contract's rule ("no additional main figure unless it replaces a redundant exhibit") does not fit a draft with zero figures.
  - The selected-point figure was rightly dropped as duplicative of Table 1.
  - A **path figure** is not duplicative: it shows all 82 strengths per method, the VEI intervals and where the band is reached. Rev1 adds one, built only from committed aggregates (`level_slope_transfer.csv`, `w01_vei_approved_audit.csv`). The script is kept with the private copy.
  - A **ratio-by-price-group profile** (from v1) should also return. It is the reader's only direct view of regressivity, and it cannot be rebuilt from public aggregates here.
- **The path figure changes the method comparison.** Beyond the weakest strengths, Direct generally attains a given VEI point estimate at a smaller raw log-RMSE increase than Surrogate on both samples. For example, the smallest raw log-RMSE increase among strengths in the VEI point band is 1.72% (held-out) and 1.64% (2025) for Direct, against 3.81% and 3.77% for Surrogate (Table 3).
  - Weak dominance in (log-RMSE, VEI): most Surrogate strengths within Direct's log-RMSE range are dominated by some Direct strength (63/63 held-out and 60/64 in 2025, raw; 53/69 and 57/67, centered). The reverse also occurs, at 25/82 and 32/82 raw, mainly among the noisy weak strengths.
  - The abstract's emphasis on the Surrogate Nash reductions (48.6% and 39.4%) therefore reflects a *stronger setting*, not a *better observed trade-off*. The abstract should not leave the opposite impression. Suggested wording: "…the Surrogate Nash configuration achieves larger reductions at a stronger setting and higher log-RMSE cost; along the full paths, Direct reaches comparable VEI at lower raw log-RMSE."
  - This is an observation on previously inspected samples, raw (native-level) convention, with no paired uncertainty. It is not a ranking claim.
- **Asymmetric reporting (fixed in rev1).** §5.3 gave centered Direct costs only for 2025 (+0.05/+0.10%). Held-out centered costs are +0.61/+0.56%, larger than the raw +0.22/+0.07%. The Discussion then said "small changes in raw and centered log-RMSE" without numbers. Rev1 adds the held-out values and bounds the Discussion statement ("at most 0.22% raw and 0.61% centered").
- **Threshold knife-edge (fixed in rev1).** Appendix Table 3 reports zero passes under both normalizations at a 2% budget. The normalized minima lie between 2.13% and 3.05%. At 3%, one held-out and four 2025 Direct strengths pass under either normalization. The draft says "depends on the reference and budget" but gives no magnitude; rev1 states it. The text correctly leads with minima before counts.
- **Finite-expansion paragraph (§5.3).** It is correct but explains a maximum 0.03% effect. It is elementary geometry, and `994c47b` itself says not to elevate it. One sentence would be enough; move the interval to the appendix.
- **Appendix C path counts (21/47, 8/24, …).** These are signs on correlated paths, and many of the differences are at the 1e-4 level of correlation. Keep at most one sentence. The selected-row table carries the information.
- **No uncertainty on any paired difference.** v1 has paired sale-bootstrap intervals for the selected configurations. The draft describes them in §4 but displays none. Table 1 should carry the paired log-RMSE and PRB difference intervals (or a pointer to the v1 table), labelled as conditional on fixed fits.
- **Bibliography.** It has 8 entries, while v1 already cites Treder, Smith (FAccT), Smith (AIES), Candogan, McMillen–Singh 2023, Duan, Cai & Wiley, IAAO 2013 and the exposure draft. The in-source comment acknowledges this. Integration must start from v1's list, not this stub.
  - Smith et al. is cited as arXiv; v1 cites the FAccT 2026 version (DOI 10.1145/3805689.3812318). Fixed in rev1.
  - The IAAO entry again hides its URL behind `\href{…}{Official standard page}`, which is invisible in print. Rev1 prints it with `\url`.
  - The list order is not citation order: Murphy is [1] but is cited last. Use one consistent scheme.
- **Hedge density.** There are 46 instances of "not" in about 4,600 main-text words, and "historical" appears 35 times. Most negations are substantive. Several, however, repeat the same scope statement ("descriptive, not tests"; "not a deployable policy"; "previously inspected"), which a single scope paragraph in §4 could carry once.

## 5. Wording points (specific)

| Location | Issue | Suggestion |
|---|---|---|
| §3.2 | "nonzero residual–prediction covariance on both" hides the fact that the signs are opposite. §5.3 needs exactly that fact. | "of opposite sign (+0.0155B held-out, −0.0085B in 2025)" (rev1) |
| §5.2 | "equal realized first-order correction and valuation level": the oracle matches mean log, not the median ratio | "…and mean log level" (rev1) |
| §5.2 | The Direct matched result is reported without interpretation | Add the corr-at-4th-decimal / near-affine reading (rev1) |
| §5.1 | "Some stronger settings attain the VEI point band; their … consequences must also be considered" is vague | Point to the figure and the Table 3 minima |
| Abstract | "At approximately matched development slopes, affine rescaling usually incurs less log-price error" is accurate (4/5, 5/5) but the comparator is not named | Name it: "development-slope-matched affine rescaling" |
| Abstract | Surrogate emphasis (see §4) | Add the path-level qualifier |
| Author line | Internal placeholder ("Preserve the original authors…") | Must be replaced at integration; never release with it |
| §5.4 | "positive interactions occur only at some very weak tested strengths" | Accurate; keep |

## 6. Assessment of the two pasted documents

- **"Assessment of the revised editorial review."** Correct on every point that was checked (see §2). Accepted.
- **"V2 publication-readiness review" / `V2_PUBLICATION_READINESS.md`.**
  - The numbers are correct.
  - The "oracle, not policy" labelling is correct.
  - The identity R(f) − R(g) = k²(1/A_f − 1/A_0) is correct. As the contract itself notes, the risk side reduces to a correlation comparison, which is why Murphy (1988) is apt background.
  - Surrogate ρ = 2.560 is listed with the selected rows. It is not a selected configuration. The draft table correctly omits it; any reuse should keep it labelled as a diagnostic.
  - The McMillen–Singh 2026 "Assessment persistence" citation is optional and was not verified here. Add it only if a specific sentence needs it.
  - The "no new main figure" rule should be relaxed as argued in §4.
  - The release matrix R1–R10 is sound. R1 (exact v43 source), R3 (the Table 20 recovery `7409393`, still not available here) and R9 (author permission) are the real blockers. More standalone redesign rounds do not unblock them.

## 7. Private revision (rev1 of this package)

These changes were applied to a private copy, outside Git. The package itself is unchanged. All are traceable to committed aggregates or to v1:

1. §3.2: covariance signs stated.
2. §5.1: path figure plus one descriptive sentence.
3. §5.2: Direct near-affine interpretation; "mean log level".
4. §5.3: held-out centered Direct costs; 2%-budget sensitivity numbers.
5. §5.4: PRB example at linear neutrality.
6. §6: bounded "small changes".
7. Bibliography: Smith FAccT and the printed IAAO URL.

The result compiles in Tectonic to 14 pages with 0 warnings; pages were rendered and inspected. No new fits, data or thresholds were used. No evaluation-label-based choice enters any policy statement.

## 8. Recommended next steps (unchanged scope)

1. Integrate into the exact v43 source (R1). Stop producing standalone rewrites.
2. Restore the v1 ratio-profile figure and the paired-difference intervals. Adopt a path figure (rev1 provides one) and rebalance the abstract accordingly.
3. Resolve R3: inspect `7409393` / the Table 20 recovery.
4. Obtain author sign-offs (R9). Track P stays as specified and unexecuted until the frozen run exists.

## Addendum (2026-12-15, later): corrections

See `2026-12-15_publication_readiness_final_pass.md`. Four corrections to this review:

1. **PRB reduction range.** The selected PRB reductions span 22–49% (2025 Surrogate constrained: 21.9%), not 24–49%.
2. **PRB remainder.** The ratio remainder is observed across the 12 audited configurations; it is not a lower bound. The linear PRB term is C + Var(e)/2, not the slope: at b = 1.07 held-out, β ≈ −0.088.
3. **3% sensitivity.** The counts here omitted the Surrogate passes under normalization (held-out 1/1, 2025 0/2). The held-out normalized minima slightly favor Surrogate.
4. **Dominance counts.** These should use |VEI| (centered held-out: 54/69).

Separately, published v1 already contains path and ratio-profile figures (Figures 1, 3, 4, 6 and 7). The v2 path figure should replace v1 Figures 3 and 6 rather than be described as missing evidence.

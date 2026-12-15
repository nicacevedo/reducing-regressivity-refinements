# Final evaluation pass on the publication-readiness response — 2026-12-15 (W21/W22)

**Status:** additive review note. Parent `dd87e5c`. This note is not manuscript text, a protocol amendment, publication approval or author sign-off. It was checked by a reviewer agent, not independently replicated by a person.

Scope of the work behind this note:
- No new fits, prediction arrays, thresholds or protocol changes.
- All calculations use committed aggregates (`level_slope_transfer.csv`, `w01_vei_approved_audit.csv`, `shape_polarization.csv`, `prb_mechanism_summary.csv`) or the arXiv HTML of published v1 (2611.27009v1).
- The amendments below were applied to a private manuscript copy only. No manuscript files are in this repository.

**Verdict:** the response at `dd87e5c` is correct on every point I checked, and I accept its qualifications. Two of its own points need adjusting:
- Its property-level deviation qualification needs a reference scale.
- Both the response and my review missed that published v1 already contains path and ratio-profile figures.

## 1. Claims in the response checked here

| Claim | Check | Result |
|---|---|---|
| Selected PRB reductions span 22.0–48.6%, not 24–49% | Table 1 values | 21.9% (2025 Surrogate constrained: −0.0803 vs −0.1028) to 48.6%. **My review was wrong**; the 24–30% range applies to Direct only. |
| Normalized minima favor Surrogate on held-out | Table 3 | Held-out mean/median: Direct 2.85%/2.69%, Surrogate 2.75%/2.56% → Surrogate slightly ahead. In 2025, Direct is ahead (2.38%/2.13% vs 3.05%/2.75%). Correct. |
| Absolute-VEI dominance, centered: 54/69 held-out and 57/67 in 2025 | Recomputed with \|VEI\|, weak/strict dominance | Reproduced. The response is right that absolute VEI is the appropriate target; my signed count (53/69) could reward progressivity. |
| 3% counts (native/mean/median): Direct 7/1/1 and 5/4/4; Surrogate 0/1/1 and 0/0/2 | Recomputed | Reproduced. **My review reported only the Direct passes**; leaving out the Surrogate normalized passes was selective. |
| `h_rms` is the RMS of h = f − g for the matched oracle g, so Cov(h,Y) = 0 | `b` in `shape_polarization.csv` against k/k0 from moments | max \|b − k/k0\| = 6.7e-16, so b is exactly the matched-covariance coefficient. The identity R(f) − R(g) = Var(h) + 2Cov(g,h) follows. Correct. |
| Selected `h_rms`: Direct 0.0476/0.0476 (held-out) and 0.0442/0.0452 (2025); Surrogate 0.0560/0.0659 and 0.0539/0.0636 | CSV | Reproduced. As a share of the reference residual SD: Direct 16–17%, Surrogate Nash 23%. |
| Linear PRB term ∝ C + Var(e)/2; β ≈ −0.0877 at b = 1.07 held-out | β(g) = b(1+β0) − 1 with β0 = −0.1474; `prb_mechanism_summary.csv` | Correct. The linear term is −0.00227, ratio −0.03184, proxy +0.00097, total −0.03314. |
| v1 §5.4 bootstrap intervals | v1 text, verbatim | 26.0% [24.8, 27.6], 23.6% [22.4, 24.9], 48.6% [46.8, 50.8], 39.4% [37.7, 41.4]. 200 within-test-set resamples, each compared with ρ = 0 on the same sales. v1 also states that intervals exclude zero for both Surrogate log-RMSE increases **and for both Direct nonlinear-gap increases**; the response omits the latter. |
| v1 ratio profiles use 30 equal-count bins shared across models | v1 Figure 7 caption and §4 text | Correct. v1 describes 0.9 and 1.1 as "aggregate reference values" (Figure 4). |

## 2. Corrections to my own review (`64a99d3`)

1. **PRB reduction range.** It is 22–49%, not 24–49% (see above).
2. **"Floor".** My chat summary said PRB keeps "a floor that slope correction can't remove". The review document said the ratio term contributes about −0.03 to −0.04 "regardless of configuration". Both overstate the evidence:
   - The remainder is observed across the 12 audited configurations. It is not a mathematical bound.
   - The linear term is C + Var(e)/2, not the slope. At b = 1.07 the slope is still −0.088.
   - The rev1 manuscript sentence ("moves the linear term to −0.002") was accurate. Its framing is now qualified.
3. **3% sensitivity.** I omitted the Surrogate normalized passes. Corrected above and in the private draft.
4. **"No figures".** This is true of the standalone draft, but the framing was incomplete. **Published v1 already has seven main figures**, including:
   - correction paths across penalty strengths (Figure 3);
   - accuracy–equity paths with selections marked (Figure 6);
   - ratio profiles (Figures 1, 4 and 7).

   The issue is that the v2 restructuring dropped them. The response repeats the omission by treating the path figure as new.

## 3. Points where the response needs refining

### 3.1 Property-level deviation needs a reference scale

The response correctly says that matched risk does not imply pointwise equivalence. However, describing Direct's `h_rms` of 0.044–0.048 as "not zero or negligible" has no baseline. `shape_polarization.csv` supplies one: `h_rms` at the **weakest tested strengths** (ρ ≈ 0.001), where the correction is negligible (b ≈ 1).

| Cohort | Direct, weakest ρ | Direct, selected | Surrogate, weakest ρ | Surrogate Nash |
|---|---:|---:|---:|---:|
| Held-out | 0.0407 | 0.0476 / 0.0476 | 0.0429 | 0.0659 |
| 2025 | 0.0365 | 0.0442 / 0.0452 | 0.0396 | 0.0636 |

- About 0.037–0.043 log units of property-level deviation are present simply because a retrained model differs from custom-zero, even when the penalty is negligible.
- Selected Direct adds relatively little on top of that: about 1.17–1.24 times the weakest-strength value.
- Surrogate Nash adds much more: about 1.54–1.61 times.

So both statements hold:
- Direct's predictions are not affine pointwise.
- Most of that deviation is retraining perturbation rather than correction-specific structure.

No seed-replicate fits exist, so the weakest-strength value is a proxy, not a measured noise floor. The private draft now says: "most of it (0.037–0.041) is already present at the weakest tested Direct strength, where the correction is negligible".

### 3.2 Restore v1's figures rather than treat the path figure as new

v1 Figure 3 plots raw price-scale R²_P and equity measures against penalty strength. Figure 6 plots accuracy–equity paths on a restricted R²_P axis. Both mark VEI against the *proposed* (exposure-draft) range, and v1 Table 20 and the v2 level analysis show that raw R²_P is level-sensitive. A v2 path figure should therefore **replace** v1 Figures 3 and 6 rather than duplicate them. The rev1 figure (log-RMSE vs adopted R7 VEI with Step 6 intervals) does this, and its caption now states the replacement.

v1 Figures 1 and 7 (ratio profiles) should be restored from the original figure sources. They cannot be reconstructed from the public aggregates. v1 Figure 4 (profiles at five strengths per method) can go to the appendix.

Two further points:
- Ordinary-LightGBM and linear anchors need their log-RMSE relative to custom-zero. That value is not in the committed per-strength aggregate, so the rev1 figure omits them rather than approximating.
- The response's "High value" PRB-decomposition and shape-polarization **figures** would bring the main text to five or six figures for a roughly 15-page paper. A compact table or a single inline example (as in the draft) carries the PRB mechanism. I recommend appendix placement for both.

### 3.3 Abstract wording

The proposed abstract is better balanced, and I adopted it with three changes:
1. **"Motivate", not "establish".** I kept "motivate calibration as an essential benchmark". Historical retrospective evidence without a same-generator comparator cannot *establish* it.
2. **Oracle label.** The matched comparison is labelled "an evaluation-moment diagnostic". Otherwise a reader may take it for a deployable rescaling.
3. **"At a stronger setting".** I kept this for Surrogate Nash. The response's own point is that penalty scales are not comparable across objectives, and "greater achieved correction" is what the evidence shows.

I also kept "seven chronological validation folds", which the response's version drops, because it is the design fact behind selection.

## 4. Private revision applied (rev2, outside Git)

The base is rev1. The package and rev1 are unchanged.
- Rebalanced abstract (§3.3).
- v1 §5.4 bootstrap intervals with their scope, including the Direct gap-increase intervals.
- Figure text states the normalized held-out reversal and that lines connect only the tested strengths. The caption separates per-configuration VEI intervals from paired differences.
- Direct near-affine reading limited to aggregate error and shape, with the weakest-strength reference scale.
- Finite-expansion paragraph condensed to one sentence.
- Complete 3% counts and the normalized-minima ordering.
- PRB linear term C + Var(e)/2 and "not a lower bound".
- Appendix C counts condensed.
- Integration comment to restore v1 Figures 1 and 7.

Tectonic build: 15 pages, 0 overfull/underfull/undefined. Pages were rendered and inspected.

## 5. Final hierarchy and disposition

I agree with the response's seven-point hierarchy and its emphasis on why the methods differ rather than which one wins, with one adjustment. Finding 3 (Direct's native accuracy–VEI trade-off) and finding 7 (valuation level explains much of the apparent accuracy change) are the same caveat seen from two sides. The text should present them together so that the native advantage is never quoted without its level sensitivity.

Agreed next step: stop standalone revisions. The remaining value lies in integration into the exact v43 source (R1), with:
- the restored v1 ratio-profile figures;
- the full bibliography;
- the Table 20 recovery check (R3);
- author sign-off (R9).

Track P remains unchanged and unexecuted.

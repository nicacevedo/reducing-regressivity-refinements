# New retrospective aggregate audit — e222bb8

Source: remote `research/closure_stage2_execution_2026-12-15/level_slope_transfer.csv` (332 rows, 83 strengths including zero per family per cohort); approved VEI R7/stable tie rows from `w01_vei_approved_audit.csv` (336); canonical actual B in `research/canonical_data_map_2026-12-14/v1_table6_recomputation_cohort_moments.csv`. Joined by cohort, root and config_id; no restricted row-level access. The calculations were performed on the retrieved aggregates. `historical_aggregate_audit.py` is a reproducible local adapter to those source CSVs; run it in the repository to verify the saved summaries (not executed end-to-end against a cloned repo in this environment). No new model fits; both cohorts exposed; no selection recommendation from evaluation labels.

## Necessary operational guards (not complete R7 feasibility)

Compare native historical trained predictions to the historical custom-zero baseline (not new Track P native). Require |VEI point|≤10 pp, log-RMSE≤1.02×baseline, median ratio [.90,1.10]. PRB, COD, local safeguards are NOT evaluated here. Passing is necessary, not sufficient for full operational eligibility under the analogous rule. Failing establishes failure of this restricted historical set, not all possible post-hoc or future policies.

| Cohort | Family | Positive strengths | Point band | Step 6 accepted | Point + budget + level | Step 6 + budget + level |
|---|---|---:|---:|---:|---:|---:|
| Held-out | Direct |82|16|19|2|5|
| Held-out | Surrogate |82|32|33|0|0|
| Forward 2025 | Direct |82|13|18|3|8|
| Forward 2025 | Surrogate |82|28|30|0|0|

Least observed log-RMSE costs among point-band configurations: Direct +1.7244% held-out at 12.0679, +1.6420% forward at 18.4207; Surrogate +3.8066% held-out at 1.2649 and +3.7741% forward at 2.5595. Native Direct strengths passing the three necessary guards are 12.0679 and 13.8950 held-out; 18.4207, 21.2095, 24.4205 forward. No common strength across the two cohort-specific sets. Point-band and Step 6 distinct. These are descriptions of exposed paths, not a valid selection procedure. Level-only calibration could alter accuracy/level without affecting VEI, so this does not rule out calibrated Surrogate. Current P bank Direct max 13.895 may be too short for the operational question (different T/C/M/V lineage, no prediction of actual P feasibility). Keep primary 18-fit grid unchanged, explicitly identify bank-limited infeasibility, and predeclare a supplementary B-only strong-Direct coverage check at 18.4207 and 24.4205 (optional 21.2095) before P outcome inspection, if authors authorize. Unequal supplementary search budget must be disclosed; never tune on E or call this independent confirmation. Alternatively revise 8-strength grid before freeze with documented evidence and author agreement; do not silently do both. This is a justified sensitivity, not another full sweep.

## Exact squared-risk decomposition

Using B, beta, residual SD and mean, compute k=B(1+beta), W=Var(e)−B+2k, A=k²/W. R=(B−A)+(k−A)²/A+mean(e)². Selected values saved in `historical_direction_selected.csv`. Identity discrepancies for these 12 rows below 8e−17. Direction floor is an E oracle linear association diagnostic, not a deployable model or proof of information gain.

Surrogate Nash vs zero: held-out ΔMSE .005192585, components .001518184 (direction, 29.2%), .002253382 (spread, 43.4%), .001421020 (level, 27.4%). Forward ΔMSE .002615776, components .001457776 (55.7%), .000715545 (27.4%), .000442456 (16.9%). These are different from the quadratic-vs-Surrogate comparison where level dominated. Direct at 1.677 in 2025 reduces total MSE by .000605234; its direction floor improves by .000037600, spread cost increases .000120150, and level cost drops .000687783. The gain is mainly valuation level. This explains why a method can have a larger spread correction while reducing realized prediction error. No inference or causal claim. Apply same decomposition to selected P models and price-LS calibration diagnostic before claiming comparative direction advantage.

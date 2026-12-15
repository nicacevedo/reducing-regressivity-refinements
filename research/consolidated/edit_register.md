# Revision register — arXiv:2611.27009v1 (20 November 2026)
Basis: exact 60-page published PDF; not the older paper_v15.tex. Proposed patches only. P0 = correctness/interpretation, P1 = high-value evidence, P2 = conditional/follow-on. New pilots are exploratory and use public King County, not CCAO.

| ID | Location in published v1 | Exact action | Status/gate |
|---|---|---|---|
| E01 | Abstract; intro p2; conclusion 6.3 | Keep PRB improvements and numerical R²; explicitly identify direct exponentiation, log-RMSE cost, calibration sensitivity; distinguish measured ratios from tax burdens. | P0; existing evidence |
| E02 | 1.1 pp3–4 | Add Amornsiripanitch (2022), Lee & Chen (2026), Kuo et al. (2021); compare existing Treder and Candogan; retain Smith et al. as information precedent; review Liu updated Fairness Drift and Hou Nov 2026. | P0; compare full papers before final claims |
| E03 | 2.3, Table 1; figures/captions; Appendix A.2; refs 27/32 | Cite approved September 2026 IAAO standard; update VEI status and sample rules; distinguish descriptive comparison vs compliance; keep historical selection protocol unchanged. Remove obsolete draft notation ambiguity after audit. | P0; R6/R7 numerical example verified; archive exact PDF, audit canonical predictions and ties; mutable endpoint mixed cached images |
| E04 | 2.4, D.1 | Explicitly distinguish existing different feature pipelines; harmonized ridge/GAM/MLP controls with same information. | P1; new CCAO experiments |
| E05 | 3.4 and Appendix C.1 | Extend fixed-space equivalence to affine-closed classes; regularized ridge result; match learned directions; avoid universal fitted LightGBM equivalence. | P1; independent proof/priority review |
| E06 | 3.3 and Appendix C.2 | Add conditional mean/variance/skewness characterization and two counterexamples; normalized weight control with effective lambda. | P1; proof review; crossfit mechanism test |
| E07 | Appendix B | Add finite-predictor identity and nested-information result; define log-scale R² explicitly. | P1; algebra checked |
| E08 | 4.1–4.3 | Add historical as-of comparables: 30/60/90-day lag sensitivities, frozen cutoff, past-only residuals, comparable counts, static vs enriched, fixed and fully tuned tracks. | P1; official historical records required |
| E09 | 4.3, 5.6, Table 17 | Separate mean-only, slope-only and joint calibration, exact development covariance match and independently selected operational policy; include spline, density weights, K-segment. | P1; matched CCAO predictions needed |
| E10 | 5.4/Table 6; 5.6; E.8 | State selected Surrogate breaches 2% development cost margin on heldout; report raw exponentiation vs median/smearing, test-scale oracle descriptive only; no superiority by nonsignificance. | P0/P1; existing evidence + new noninferiority protocol |
| E11 | 5.6; Appendix E.6 Table 16 | Add signed-slope/VEI tradeoff and latent noise break-even sensitivity from published aggregates. | P1; arithmetic complete, noise share unidentified |
| E12 | A.3; 5.6; E.8 | Add absolute crossfit shape loss difference, common baseline denominator, fixed observed-price group and proxy group membership sensitivity; retain old measure. | P1; predictions needed |
| E13 | 5.7/E.3–E.5 | Explicit overlapping fold dependence; fixed-prediction vs refit vs temporal uncertainty; compare zero/small penalty, threshold and Nash policies. | P1; prospective multiple origins |
| E14 | 5.8/G Tables 22–23 | Common zero anchor, stable IDs, chronological threshold estimation, disclose test-informed filtering; report signed slopes; no confirmatory claim for reused 2025. | P0/P1; executed-code audit and fresh cohort |
| E15 | 6.1/B | Latent-price measurement-error assumptions, observational equivalence, break-even condition; acknowledge conditional-mean latent target limitations. | P1; no identified noise estimate |
| E16 | D.2–D.3 | Exact gradient and diagonal Hessian distinction; use manuscript n/2 scaling; descent counterexample; exact split/MM prototypes as future work unless justified at practical strengths. | P1/P2; prototype evidence only |
| E17 | New appendix if MLP study completed | Global vs naive minibatch vs corrected U-statistic, fixed mean, finite population; chunked gradient; batch-dependent layers caution. | P2 for paper, strong follow-on; diagnostic done, NN runs not done |
| E18 | 6.2 | Prioritize official shadow assessment, frozen future data, full inventory support, local safeguards and measurement error; keep tax simulation separate. | P1/P2; access dependent |
| E19 | Data/code statement p60 | Versioned authorized aggregates, synthetic data, environments, source hashes, claims-to-evidence register, reproduction report; no redistribution of restricted data. | P0/P1; independent rerun and licenses |
| E20 | Results structure | Retain main CCAO results, matched competitors and critical qualification; detailed paths, external counties and diagnostics appendix. | P1; do not insert all speculative extensions |

## Minimum release gates
- Verify final IAAO document and metric code (20–50 halves, 51–500 quartiles, 501+ deciles; small sample/rounding/ties exact protocol). Ames 2010 previous decile result is descriptive, not standard VEI.
- Preserve immutable v1 and frozen new-data protocol; no silent retuning or changing endpoints on seen 2025/2014–15 data.
- Match level adjustment and spread separately; evaluate price/log loss and VEI/PRB/COD/level/local shape; no single slope target treated as compliance.
- Run fair tuning and native/custom objective scaling parity, matched target and deployment tracks separately. Publish failures.
- Require independent code review, proof review and archival data access; no claim of official deployment or taxpayer benefit without evidence.

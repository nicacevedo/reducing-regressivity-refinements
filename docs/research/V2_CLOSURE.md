# CCAO v2 — research closure, evidence decisions and manuscript integration

**Decision record, December 14, 2026.** Base `ada1fab01b21a0302e821767e789d984e9441a05`. Exact public v1: [arXiv:2611.27009v1](https://arxiv.org/html/2611.27009v1), November 20, 2026. Private exact source and canonical arrays are available according to the cluster agent, not in this execution environment. No original results overwritten; no new CCAO model trained or evaluation cohort accessed. This document adds a research specification and algebraic/numerical checks, not an approved final protocol. The new theoretical results must undergo independent proof and prior-art review.

## 1. Central scientific contribution and estimands

Proposed central question: **What correction of observed assessment regressivity is attainable from existing predictive information, at what accuracy and shape cost, and when does training-time regularization offer incremental value beyond calibration or better information?** This framing remains valid if the simplest comparator wins. It keeps the practical CCAO application central and does not present a universal fairness solution.

Distinguish five estimands:
1. Predicting log transaction price with minimum squared loss (a conditional mean, given available assessment-date information).
2. A first-order association of log residual with log transaction price (beta; a mechanism target, not independently identified unfairness).
3. Assessor-facing relative ratio equity/uniformity (PRB, approved VEI, COD, PRD, MKI, level and local profiles; distinct functionals).
4. Equity relative to latent market value rather than a noisy observed sale (not identified without assumptions or independent evidence).
5. Actual property tax incidence after assessment ratios, equalization, exemptions, appeals, levies and tax districts (not evaluated by this paper).

The paper's intervention changes objective with fixed features/model class. Better information and more regular reassessment can improve accuracy and observed equity simultaneously; a fixed-information calibrated frontier can impose a real cost. These two statements are not contradictory. The applied claim should concern measured regressivity and valuation, not actual tax burden changes or proof of institutional deployment.

## 2. What is established and what is not

| Evidence | Status and consequence |
|---|---|
| Exact v1 bundle `7f8b3db1`; 178 local history commits; source matches arXiv | Agent-verified, privately available. Preserve and re-anchor claim map; no reconstruction from older drafts. |
| CCAO extract hash and 2016 append | Final extract hash verified by agent. 48,212/444,692 (10.8%) from apparent public-release source; partial byte match not full proof of upstream identity. Full provenance/eligibility audit; wording change likely but not predetermined. |
| 83 strengths each Direct and Surrogate; 168 configs, 1,512 arrays across 9 blocks | Agent recovered; verify entire bank manifests, row mapping and hashes. 118/118 zero-reference artifact hashes are not a hash test for every positive-penalty array. |
| Table 6 80/80; path 22,680 numeric metric comparisons; 1,480 Delta_NL comparisons | Independent implementation on frozen predictions reported by agent. Recomputed published precision, max relative path error 2.8e-12; max absolute Delta_NL 4.2e-15. dCor excluded, not independently refit or fresh validation. |
| Historical zero parity | Existing P0 source equivalence and deterministic native/custom audit; scope by configuration/environment. W04 not universal proof of positive-strength or retuned parity. |
| assessr 0.6.0 | COD/PRD/PRB parity; no VEI function. MKI tie ordering differs (+0.0007): v1 states its own tie rule (App A MKI definition) but does not discuss assessr's input-order ties (correction 2026-12-15). The approved September 2026 standard lists MKI in Appendix F with no reference band. Final standard and inference still require audit. |
| All 1,508 diagnostic rows | Independently read committed aggregates: min G=0.00592064, min normalized raw gap=.0654683, max residual variance ratio=1.55493694; no negative G. Own denominator reduces normalized magnitude by up to 35.69% vs baseline denominator. This is not a flaw in the definition; both answer different questions. |
| v1 matched Table 17 | Affine log-RMSE lower than Direct 4/5 nonzero matched targets and Surrogate 5/5; Surrogate lower Delta_NL and COD 5/5 vs affine and dCor 4/5. Realized test slopes differ. No claim that Surrogate is superior only on Delta_NL. Recompute G, covariance, levels, transferred slope. |
| October quadratic comparisons | Re-derived from existing predictions, retrospectively chosen points, approximately matched development only. No dominance or prospective confirmation. Include as essential comparator; do not suppress an unfavorable simpler method. |
| Synthetic score-only map comparison | Selected constraints had no material numerical effect; signed selection noise-sensitive; shape gains not reliable PRB/VEI gains; 6/6 lower-noise rematched Surrogate RMSE improvement (~1.02%) conditional on shared-draw design. Harness only; no new sweeps. |
| Public King/Ames and external county checks | Historical reproduction, not fresh CCAO evidence. Static vintage limitation, test-informed external filters, differences in selection rules. Preserve external benchmarks in appendix. |

### 2.1 A new historical arithmetic check for the affine shape law

From `research/canonical_data_map_2026-12-14/quadratic_posthoc_rederivation.csv`, b=1.07 first-order map compared with shared rho=0. These are committed aggregates, not newly recomputed row-level metrics.

| Cohort | G baseline | Exact population-law prediction 1.07² G | Observed historical G | Difference |
|---|---:|---:|---:|---:|
| Held-out | .009361472917 | .010717950342 | .010718245509 | +2.95e-7 |
| 2025 | .009301229049 | .010648977138 | .010649341704 | +3.65e-7 |

The historical measured increase is about 14.49%, compared with mechanical prediction 14.49%. Relative deviation from predicted numerator is 0.00275% and 0.00342%. The exact finite-estimator discrepancy formula in N1 explains how to verify whether extrapolation accounts for the residual difference; cannot attribute the discrepancy definitively without arrays. This is a stringent empirical check of a deterministic algebraic mechanism, not a statistical discovery. For Direct, compare each trained predictor against its affine-rematched ordinary reference: G ratio, matched slope, direction change, transfer and capacity. Deviation from b² is informative only when the predictors are actually related by that affine map or have a common target reference.

### 2.2 October quadratic result — decompose before interpreting

Held-out b=1.13,c=-.06 vs Surrogate rho=2.56: RMSE .29709 vs .30937, residual SD .295998 vs .297990, PRB -.02780 vs -.01997, VEI -5.59 vs -4.87, G .0072271 vs .0081137, common-denominator gap .08990 vs .10093. RMSE advantage 3.97%; SD advantage .67%; 84.11% of squared-error gap arises from squared mean residuals. 2025 same two configurations: RMSE advantage 1.94%, SD .56%, 71.56% of squared-error gap from means. These are not exactly matched points. At near-matched development beta (-.082 vs -.078), quadratic b=1.10,c=-.06 realizes less slope correction (held-out beta -.107 vs -.073; 2025 -.132 vs -.094). Its better shape does not establish equity superiority. Need exact mean/slope rematching and selection-only comparison. Check whether October maps really use training-only constants and how their chosen coefficients were selected; record exposure. Report historic monotonicity on fitting support and explicitly constrain/extend tails in new maps. Do not call selected b,c a universally valid policy.

### 2.3 Calibration and measurement error

Observed unpenalized beta -.14738 / -.16120, actual Var(Y)=.493632/.502627, mean residual -.05796/-.03359. Calibration identity uses both mean and residual–prediction orthogonality. The exact decomposition in THEORY/N7 should be tabulated for every principal point. Correct D1 latent-noise thresholds .19748/.21725 log points using actual evaluation variances, not .212/.213 based on an inappropriate implied variance. They are break-even scenarios under classical assumptions, not noise estimates. The 2025 variance differs from fitting-block variance .6212; specify which one is used. External signed results should replace sign ambiguities using authorized historical artifacts. No universal zero-beta target.

## 3. New theoretical deliverables (formal statements and proofs in companion file)

| ID | Contribution | Why it matters | Placement / gate |
|---|---|---|---|
| N1 | Exact population affine shape amplification and normalized path derivative; crossfit finite-tail discrepancy | Explains why Direct and affine may worsen shape while fixing slope; identifies empirical extrapolation caveat | Main §3.4 short result + Appendix C proof; independent proof/priority review; verify actual arrays |
| N2 | Lower bound on shape-reduction cost at fixed covariance, and moment-neutral nonlinear calibration | Adds second dimension to established accuracy–slope frontier; cheap strong comparator | Main if useful; appendix full proof and exact optimization; no arbitrary fitted-model guarantee |
| N3 | Best possible matched-risk information gain from full features vs score | Connects richer-information literature, T12 weighted projection and score sufficiency | §3.4/App C; distinct ideal and fitted evidence |
| N4 | Homoskedastic symmetric Surrogate strictly monotone score-only map (derivative >3/4) | Shows retraining not intrinsically required under conditions, explains tail attenuation; conditional moments test | App C.2; W08 crossfit, no universal equity guarantee |
| N5 | Temporal transfer factor and error decomposition | Tests hypothesis that learned direction transfers more stably, separates level and covariance shifts | §5.6–5.7, table by cohort; no distribution-free guarantee |
| N6 | Log-level invariance of ratio diagnostics and original-scale accuracy distinction | Separates calibrated price-scale gains from vertical equity, makes mean-only reference essential | §2.3/5.5 and App E.8 |
| N7 | Integrate existing Direct optimality/latent/mixed-objective caveats | Prevents unsupported optimality, latent, or solver claims | App B/C/D and discussion; existing derivations only |
| N8 | Exact PRB proxy decomposition; PRD covariance and MKI tie bounds | Explains why a zero sale slope does not imply zero PRB; first-order approximation fails on actual aggregates | §2.3 or appendix; compute exact nonlinear terms on canonical arrays |

These are primarily elementary projection/algebraic results and constrained optimization consequences. Their value is the domain-specific synthesis and testable implications, not an unsupported novelty claim. The test suite verifies equations and numerical implementation on small finite distributions and randomized arrays, not any substantive empirical hypothesis.

## 4. Closure ledger: every existing research direction

P0 = required to avoid correctness/reproducibility flaws. P1 = high value for v2; execute compactly, with stop conditions. P2 = independent follow-on conditional on evidence. No obligation to run everything to publish an honest paper. Gate criteria are scientific, not favorable outcomes.

| Work | Priority/status | Exact next task and acceptance evidence | Stop/dependency |
|---|---|---|---|
| W01 final IAAO | P0, partial | Approved PDF hash, official grouping/quantiles/Step 6 inference, COD/MKI guidance, parity/boundary tests, full path old/new tables | No refit; do not claim compliance without correct procedure |
| W02 freeze v1 | P0, partial | Re-anchor Tier-B0 claim map to v43, full-array checks, independent dCor, 2016 provenance audit, exact source and output manifest | Source and access recovered; no rewriting history |
| W03 release | P0, pending approval | Private backup + restoration, authorized public aggregate/code/reproducibility statement; independent run record | No restricted data/history publication without authorization |
| W04 baseline parity | P0 largely done | Scope old parity, native/centered/custom-zero, normalized weighted scaling, current fixed/retuned environment only if changed | Do not refit original path to certify already reproduced artifacts |
| W05 as-of spatial info | P1 conditional | Audit vintage and original 95 features; I0 vs I1 simple lagged features, matched and ordinary × moderate penalty; support and temporal/local outcomes | Stop if vintage invalid or incremental gain absent. No GNN sweep |
| W06 principal comparison | P1 partial | H/P/F design, explicit quadratic/spline/isotonic/feature-aware, all native/matched variants, matched loss and transfer, operational guard policy | Reuse arrays if calibration lineage valid; minimum compact new fits only |
| W07 neural objectives | P2 partial research | Existing mixed-objective and unbiased-gradient tests. Separate paper if exact global gradient / batch mix effect materially useful on real data | No new NN sweep now; not needed to evaluate LightGBM contribution |
| W08 conditional moments | P1 available | Crossfit score/full-feature conditional mean/variance/skewness; weighted optimum shift profile, same-algorithm feature ablation, model vs score predictive differences | Avoid causal mechanism claim; no third-moment fit if unsupported |
| W09 prior art/proofs | P0/P1 ongoing | Full-text core domain/brain-age/measurement error comparisons; independent review T01–T12,N1–N8; exact assumptions/novelty matrix | Abstract-level check is not priority certification |
| W10 latent sensitivity | P1 partial | Exact variance, signed thresholds, classical + assumption-violation sensitivity; repeat-sales design, non-identification stated | No naive repeat-price estimate; W18 if credible independent proxy |
| W11 uncertainty | P1 partial | Fixed predictions PIN/spatial/month, official intervals distinct, selected-model refit/selection where feasible, simultaneous guardrails | Few blocks/overlap limit inference; never iid fold t-tests |
| W12 local shape | P1 available | G and common norm, affine-preserving diagnostic, PRB proxy decomposition, price-bin fixed vs moving membership, supported township/tail guards | No optimizing subgroup definitions on test; no new local objective without problem |
| W13 fresh external | P1 access-dependent | Common zero and signed results, frozen filters, fresh official data and cohort if available, appendix | Existing ATTOM 2025 inspected; no claims of prospective generalization |
| W14 CCAO shadow | P1 access-dependent | Official R workflow, exact assessment cutoffs/feature vintages, full eligible inventory vs sold outcomes, assessor review | No claim of actual deployment or tax incidence |
| W15 robust policy | P2 conditional | Compare minimum feasible, Nash, worst-period/uncertainty-aware across development origins if operational instability | Use common policy frontier; no proliferation of tuned selection rules |
| W16 exact boosting/MM | P2 theoretical/prototype | Practical-strength objective gap audit first; exact split/line search/MM only if material algorithmic issue and fixed-budget tests | Ideal Direct affine equivalence; no guaranteed better held-out equity from solver |
| W17 structured local objectives | P2 conditional | If fixed bins show persistent harms, predefine local moment features, shrinkage, attainable covariance range and cost | No unconstrained subgroup optimization, avoid sparsity and selection bias |
| W18 latent identification | P2 | Independent value proxy or valid instrument with credible exclusion, repeat-sale time/quality assumptions, sensitivity | Not identified by existing joint sales distribution |
| W19 tax simulation | P2 separate | Validated bills, levy/equalization/assessment/appeals/exemptions and district linkage under authorized institutional data | No causal burden claim from predicted price ratios alone |
| W20 advanced spatial/architectural | P2 | Only if simple as-of comparable features and standard models inadequate; justify incremental information vs capacity | No architecture sweep or speculative GNN contribution |
| W21 manuscript | P0 wording, P1 results | Exact v43 patches, claim/evidence map, compact body, appendix details and adverse evidence | No manuscript claims based on placeholders or synthetic-only CCAO hypotheses |
| W22 adversarial review | P1 final | Independent proof/code/evidence review, reproduce selected results, verify sign-offs and exposure, data authorization and archive | Review once material outputs exist, not another unrestricted conceptual sweep |

## 5. Execution order and decision rules

**Stage 0: preserve and authorize.** Back up in approved storage, verify public branch exposure, confirm permission. Gate A in execution protocol. No transfer of personal or licensed data to unapproved destinations. Author decisions: archive destination, publication authorization, operational margins, fresh access.

**Stage 1: prediction-only canonical closure.** W01/W02/3/4 audit, dCor, N1/N5/N6/N8, exact G for Table 17, signed external results. Reconstruct each historical comparator and level/shape/transfer from arrays. No new model fits. W09 proof/full-text review in parallel. Output before/after metric and claim tables. At this point all correction-only v1 defects should have either a resolution or explicit blocker.

**Stage 2: controlled principal experiment.** Sign off retrospective design and fresh protocol separately. W06/W08/W11/W12 integrate common bank. If existing same-origin earlier calibration predictions suffice, no base refits for historical comparisons; otherwise compact common T/C/V refits. Compare simple nonlinear map before extensive feature-aware or retuned work. Result interpretations:
- Simple map ties or wins on agreed equity/accuracy/transfer: make it central as efficient alternative; retain training objectives as useful options and theoretical characterization.
- Surrogate outperforms score-only but feature-aware comparator closes gap: evidence consistent with additional feature dependence/implementation, not causal information attribution.
- Surrogate beats both: incremental performance against those implementations, not universal guarantee; examine moment/transfer evidence and robust intervals.
- No practical equivalence/superiority: report unresolved tradeoff. No target changes to manufacture benefit.
- Direct differs substantially from affine: characterize direction/capacity/optimization drift and evaluation shift; no automatic claim of exact solver superiority.

**Stage 3: information and latent sensitivity.** W05 feature vintage gate, compact I0/I1 interaction if possible; W10 sensitivity and carefully scoped repeat-sale study. Stop if unavailable; report limitations. External and shadow coordination start early, execute only authorized. Fresh cohort outcome access after sealed freeze. If no fresh validation, report historical/retrospective scope openly.

**Stage 4: final paper.** W21/22 apply evidence-dependent changes and independent review; preserve old version, results and archival state. No need to complete P2 to close v2. Further work is justified only by specific unresolved material questions.

## 6. Manuscript changes mapped to actual v1 (minimum necessary wording + new verified results)

| Location | Exact change | Gate |
|---|---|---|
| Abstract/§1/§6.3 | Preserve CCAO headline PRB and price-scale gains with log-RMSE and direct exponentiation; clarify level effect, measured ratios vs actual tax, retrospective evaluation. Revise comparative headline only after W06. | Existing evidence + approved W01/06 |
| §1.1 related work | Retain Cheng/Paglin–Fogarty, Treder, Candogan and Smith already cited; add explicit McMillen/Singh link to calibrated slope, Amornsiripanitch and Hou (after full-text), current Liu version, distinction from fair regression and target-dependent residual correction | W09 |
| §2.3/Table 1/App A | Adopt exact final IAAO terminology and applicability, preserve historic point markers separately; beta as mechanism; G and common denom; level invariance and proxy decomposition concise | W01 + N1/N6/N8 |
| §3.1–3.4 | Keep objectives/scaling, describe upper bound not guaranteed surrogate descent; scope affine-closed global optimum, calibrated cost, shape law, conditional moment behavior and limits | Proof review N1–N4/T01–12 |
| §4.1 | Correct 2016 provenance only after verification; as-of feature and sale eligibility/overlap audit, exact source/row counts, no personal data | W02 |
| §4.2–4.3 | Distinguish historical v1 selection from v2 controlled/prospective protocol; common cohorts, frozen target, comparators and level handling, no false confirmation | W06 protocol |
| §5.1–5.4 | Preserve verified original paths and critical tradeoffs; update metric version/inference, shape law and full-frontier sensitivity; label historical budget breaches and overcorrection | W01/06/11 |
| §5.5–5.6 | Move principal matched comparator into main results; show mean-only, affine, quadratic/flexible, feature-aware, Direct and Surrogate native/exact matched; log loss, signed beta/transfer, VEI/PRB/COD, G/common gap and level decomposition. Report negative results. | W06/W08 |
| §5.7 | Add transfer decomposition and temporal/local uncertainty; no IID folds, no retrospective confirmation | W11/N5 |
| §5.8 | Concise external summary only as support, detailed multi-jurisdiction analysis appendix per author's preference; signed results, common origin and test-informed filter caveat | W13/W02 |
| §6.1–6.2 | Correct latent sensitivity with actual variance, distinguish observed and latent estimands; information enrichment, fresh shadow and data vintage limits; defer speculative algorithm/actual tax extensions | W05/10/14 |
| App B/C/D | Proofs of calibration identity, population cost, affine closure, N1–N4, weighted score sufficiency and transfer; exact gradient/diagonal Hessian and scope, no promise of full Newton convergence | Independent proof review |
| App E/F/G | Complete paths, original vs adopted inference, full candidate tables, shape/level/transfer, local group results, external details and calibration sensitivities | Verified artifacts |
| Data/code statement | Exact v43/commit, canonical data provenance and access restrictions, authorized aggregates, tests, archived private manifests and independent recomputation distinctions | W02/03 |

The body should remain concise and retain the existing style. Do not include every algebraic derivation, exploratory pilot or negative control as a main-text theorem. The principal results must support the story rather than reward methodological complexity.

## 7. Acceptance criteria for release

No unresolved P0 factual/implementation defect concealed. All claims linked to exact source and evidence or labelled unexecuted. Approved metric procedure and applicability verified; historical evidence preserved. Strong simple comparators included under matched and operational protocols. Both price/log scales, level, shape, realized slope, local equity and uncertainty reported. Practical significance decisions signed off or clearly described as exploratory. Source/data restrictions respected and backup restored. New cohort either genuinely sealed and frozen or absent explicitly. Theory assumptions and related work reviewed; no unsupported priority or dominance claims. Independent code and proof reviewer confirms main conclusions. Negative/null findings retained. Final manuscript version and manifest frozen before publication.

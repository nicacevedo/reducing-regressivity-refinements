# CCAO v2: consolidated completion contract

15 December 2026 | Author-review / execution specification, not publication authorization

## 1. One paper, three evidence tracks

**Central question:** When does covariance-guided training offer value beyond correction of an ordinary valuation score, and how does the answer depend on predictive accuracy, valuation level, the equity metric and market scope?

H = retrospective historical frozen predictions; P = controlled retrospective same-generator comparison (not yet executed); F = genuinely unseen evaluation, only if source access, as-of validity and non-exposure are established. Do not pool H and P, count overlapping periods as independent, or call new analyses of old cohorts confirmation. Prefer expanded H+P v2; release of H alone is an author decision. Do not optimize for ArXivSignals estimates or claim a score prediction.

Source hierarchy: original v43/arXiv bundle (private cluster; exact authoritative source); cluster manuscript revision (32 pages, private; not inspected here); consolidation commit 3f05c6a (parents 07059f9 and eee74b2); independent per-sale audit R28–R35; aggregate extensions in a06e764. The attached 26-page revision uses the earlier accessible 22-page historical-core source, not the private 32-page revision. Merge content into the latter, not the reverse. Never commit unpublished text, predictions, property IDs or restricted data to the public companion. Table 20 recovery is closed: 1,845 value-traced, 35 text/count, one documented error among 1,881 cells. Figure and manuscript-specific trace remains open.

## 2. Scientific hierarchy and what belongs where

| Claim | Strongest evidence now | Manuscript disposition | Remaining evidence for stronger claim |
|---|---|---|---|
| Pure squared-risk optimum has measured negative slope unless perfect | Projection identity | Main methods | No new experiment; distinguish sale-price from latent value |
| Ideal Direct affine solution | Population and fixed-space proofs | Main proposition, finite proof appendix | Not finite regularized LightGBM guarantee |
| Weighted Surrogate changes conditional optimum | Weighted projection, moment formula, score sufficiency | Main methods; spectral proof appendix | W08 only for actual conditional mechanism |
| Historical correction reduces PRB | Verified 336 arrays, selected and full paths | Main | Conditional inference; no fresh confirmation |
| Direct close to affine | D1 comparator and evaluation oracle, non-VEI paired intervals | Main | P flexible/calibration comparisons |
| Surrogate shape benefit | Matched raw G 15–26% lower at selected strengths, higher matched error | Main concise; full audit appendix | Does not establish need for training; quantify assessor-facing benefits |
| Standard attainment differs from mitigation | Approved Step 6, full range scorecard, PRB/VEI disagreement, COD gap | Main | Actual final assessments and official strata needed for compliance |
| Calibration changes ranking | Native/mean/median cost minima, Table 20 reproduction | Main + appendix | Same-generator calibration P |
| Countywide correction is incomplete | Proxy grouping sensitivity, paired township results | Main | Fixed grouping/common-proxy decomposition, spatial uncertainty P |
| Cross-cohort robustness | Common strength minimax and paired local changes | Appendix + brief sentence | V-only policy selection, separate E cohorts |
| Latent value, sold-stock, tax effects | Not identified | Limitations | Separate data/design, not v2 claims |

Three contribution categories only: (i) attainable correction and comparators; (ii) observed differences between trained directions, accuracy and shape; (iii) assessment measurement and operational tradeoffs. No firstness for covariance constraints, weighted conditional means, projections or skill-score decompositions. Related work must restore the relevant v1 references (Ren, Beheshti, Smith, Wang, Doksum–Samarov, Quintos, earlier IAAO standards, AVM and mass-appraisal standards), not just increase reference count. Wang et al. uses outcome-dependent skew plus residual sign; not a label-independent loss. Prior-art audit and human proof review are outstanding. No claim of full latent-value correction or actual tax-incidence change.

## 3. Formal theory contract

Use one notation: Y=log P, e=f-Y, B=Var(Y), k=Cov(f,Y), C=k-B, beta=C/B, W=Var(f), d=E[e]. Direct R+rho C²/2; Surrogate R+rho E[e²(Y-EY)²]. Preserve the n/2 implementation scaling and exact Hessian vs diagonal approximation. Equal rho does not mean equal correction. Distinguish population Bayes optimum, affine-closed class optimum, fixed finite subspace, and changing tree model.

- At pure risk optimum f0 in affine-closed class: E[f0]=EY, Cov(f0,Y)=Var(f0)=A0>0. At k*>0, Rmin=B-2k*+k*²/A0. Direct C=(A0-B)/(1+rho A0/2). Fraction q of initial beta magnitude removed costs q²(B-A0)²/A0, relative q²|beta0|/(1-|beta0|) if 0<A0<B. For constant feasible projection A0=0 in fixed linear space, no covariance correction is available. Nonpositive k cannot improve objective at pure optimum, penalty >=rho B²/2. No guarantee for finite regularized boosting or out-of-sample fitted score.
- Weighted optimum f_w=E[wY|X]/E[w|X] with w=1+rho(Y-EY)². Finite fourth moment sufficient. Conditional adjustment rho(2av+kappa3)/(1+rho(a²+v)), a=m-EY. Only variation of the adjustment at fixed ordinary conditional mean implies score insufficiency. For S=s(X), score optimum g_w=E[wY|S]/E[w|S]; weighted risk gap E[w(g_w-f_w)²], zero iff f_w is S-measurable. It does not order ordinary loss or equity. Finite projection and spectral path are explanatory, not new independent novelty categories.
- Shape: population G>=0; finite signed affine-preserving crossfit G can be negative. G(af+b)=a²G(f) under fixed operators annihilating 1,Y. Compare signed raw gap, historical truncated gap, common affine-denominator gap; avoid choosing noisy negative gaps. Use exact polarization; small interaction sign changes at weak penalties are observed grid points, not continuous bounds.
- Post-evaluation risk decomposition (useful for P when E achieved correction drifts). For frozen candidate f and frozen affine comparator g, positive k_f,k_g and A_j=k_j²/W_j, let g* be the evaluation-moment affine oracle of g matching f. Then R(f)-R(g)=k_f²(1/A_f-1/A_g)+(k_f-k_g)[(k_f+k_g)/A_g-2]+d_f²-d_g². This follows by substituting R_j=B-2k_j+k_j²/A_j+d_j². The three terms are direction association at matched covariance, covariance-transfer difference along g's direction, and level. It is descriptive, not a deployable map, causal attribution or extra primary endpoint. Recompute within paired bootstrap draws if used. No claim it is novel. In matched means/covariances only the first term remains.
- PRB: log proxy L=Y+ell/2+log cosh(ell/2), ell=e-log median(exp e). Exact decomposition needs E[Y²+e²+exp(2e)] finite, positive finite median ratio, positive finite Var(L). Negative exponential-ratio contribution is not a floor. Point-band and interval acceptance distinct. Step 6 acceptance is not equivalence or full compliance. R7 primary and R6 sensitivity, no MKI band.
- Local scope: comparing model-specific proxy bins changes memberships; common sale-price bins share members but outcome grouping is sensitive to noise. Thirty bins are descriptive, not VEI deciles. Sales-weighted township COD is not an exact additive decomposition. If local mechanism adds value, compute pooled PRB using common county proxy and normalized ratio, decompose Cov(L,R) into weighted within-township covariances and covariance of township means; do likewise for Var(L). Then pooled slope is weighted average of within and between slope components with variance weights, not average of locally re-normalized township PRBs. No identification of sale noise or latent value. This optional prediction-only diagnostic must not delay P.

## 4. Historical additions and repair gate

Use committed R28–R35 results: raw-prediction recompute, Table 20 two routes, tuning search 24 candidates / seven folds (earlier exploratory test exposure caveat), adopted range scorecard, all four selections adverse VEI, held-out Surrogate Nash PRB in range despite adverse VEI, no pooled COD range attained, native point and acceptance minima and joint criterion. For 2025 Direct the accepted VEI-only minimum rho 7.906 fails PRB; joint acceptance+PRB+level cost 0.770% at rho 10.481. Use common-strength sensitivity only as retrospective illustration: no common 2%-budget point-band strengths; native Direct acceptance minimax 1.493% at 10.481 vs native point minimax 2.214% at 18.421. Level oracles change feasibility. No threshold adjustment from E.

Paired township counts: Direct constrained and D1 affine improve absolute PRB in all 37/36 included townships; median paired changes Direct -0.0234/-0.0198, affine -0.0213/-0.0207; Surrogate Nash 32/37,31/36. Strong Direct 7.906 37/37,35/36, but COD often worsens. Avoid saying local PRB barely moves. Report distribution and exact denominators. No significance based on count.

Fix bootstrap R7: legacy extreme sizes disagree in variable-n PIN bootstrap. Fast point helper tested against canonical module (292 synthetic/cluster cases, 0 max discrepancy). Use new versioned runner; resample identical 999 PIN draws and stable occurrence order, recompute median/proxy, exact R7 point per draw. Verify non-VEI endpoints unchanged, complete unique replicate IDs and all finite, compare changed VEI intervals. Until completed do not use old paired VEI intervals; full-sample Step 6 remains valid. Correct Direct 7.906 versus Surrogate Nash RMSE cohort order -1.744% held-out/-1.234% forward, plus higher COD. Direct constrained vs fixed D1 affine +0.193% [+0.006,+0.395] held-out and -0.120% [-.345,+.100] forward; no equivalence claim, PRB favors Direct modestly. Use unrounded archived endpoints; don't conflate centered and raw RMSE. Preserve historical sale-bootstrap results and fixed-fit scope.

## 5. Track P execution contract (draft; not authorization)

Controlling protocol v0.3 R1–R10 plus accepted refinements in TRACK_P_IMPLEMENTATION_CLOSURE.md and V2_MANUSCRIPT_BLUEPRINT.md. Do not amend the substantive protocol from the historical exposed outcomes. Record actual author decisions and approvals. Previously discussed items 1–7 and strong Direct sensitivity require explicit dated freeze record; publication and archival permissions are separate; fresh_nonexposure=false when no fresh cohort. Private execution approval must be explicit; do not turn all signoffs true by default. Unknown keys, missing keys and wrong types fail closed. No public release until permission. Build one production path using the reviewed helpers, not a competing prototype.

### 5.1 Fit and split

| Origin | T | C | M | V | E |
|---|---:|---:|---:|---:|---:|
| Held-out primary | 223226 | 46658 | 43531 | 31150 | 38332 |
| 2025 forward | 269884 | 43531 | 35491 | 33991 | 26641 |
| Earlier 2022 | 134261 | 43621 | 45344 | 46658 | 43531 |

Use exact half-open dates R2, all 95 predictors from canonical mixed-vintage snapshot, identical eligibility and ordered sale IDs. Held-out E differs from v1 by 42 sales; not direct replication. Feature vocabularies/transformations learned only on T for base fits, C for maps. Freeze source commit and file hashes, data and canonical IDs, feature list/types, environment, parameters, seeds, dates, candidate families, tolerances, margins. Record actual byte hashes including serialized predictions and metadata; compare to independently rebuilt anchors. Private outputs resolve outside all Git roots including symlinks; immutable run_id/origin/seed/task. Never overwrite. No new training before approval; technical smoke <=20 trees labeled not-for-analysis.

Bank per origin/seed: native ordinary; custom-zero; D eight strengths .1,.233,.409,.954,1.677,2.223,5.964,13.895; S eight .1,.233,.409,.954,1.456,2.560,5.964,13.895. Use exact JSON not rounded strings. Primary 18 fits. Optional B-only stronger D coverage 18.420699693267164 and 24.420530945486497 (exact archived grid), preauthorized previously subject to recorded freeze and successful QC; never tune new strengths on E, disclose asymmetric sensitivity budget. This is NOT in the primary bank. No additional origin or seed until first origin passes QC. Check all 18 actual wrapper runs in technical smoke (not merely helper tests). Compute native/custom-zero parity, block counts, prediction hash lineage. Failed tasks explicitly listed; no missing comparators silently treated as success.

### 5.2 C/M fit, V select, E evaluate

For each r=.25 primary, .50 sensitivity, compute C-only target (1-r)beta_native,C and fit score maps on C; M target (1-r)beta_native,M. M positive affine rematch f to mean EY_M and covariance (1+beta*_M)B_M; tolerance <=1e-9 on mean and slope, fail nonpositive/infeasible covariance. No E-driven fit/selection. C-constrained/unconstrained quadratic and hinge (lambda=0,1,10,100; knots 5,9), isotonic, mean-only, affine, fixed-capacity score-only and score+feature residual LightGBM (7 leaves/100 rounds/lr .05/min200; actual ORIG_ROOT arg). Preserve native/level/rematched D/S. B also includes native C maps before rematching, both fractions, no-correction. If optional linear-feature map or half-budget residual sensitivity remains ambiguous relative to v0.1, record explicit freeze decision before fitting; do not silently omit required comparator. Equal capacity/rows for residual pair. C-map moment/slack/KKT and monotonicity on declared domain; record extrapolation.

A: eligible M-rematched forms only, reference affine matched separately at each r. V guard |betaV(g)-betaV(affine)|<=.02 primary (.01 sensitivity), log-RMSE<=1.02 affine. Report |betaV(affine)-beta*| and target-transfer failure. Within each family minimum V RMSE, then deterministic tie-break (slope deviation, stable ID). Empty family recorded infeasible with separately labelled reference fallback, never misreport passing. Report all candidates; shape-aware secondary only if frozen, don't optimize signed negative gaps.

B: all eligible operational candidate forms plus no correction; |PRB|<=.05, |VEI point|<=10, RMSE<=1.02 native, median in [.9,1.1], COD<=native+1pp. Rank V RMSE, RMS displacement from native, simplicity and stable ID. Native fallback if infeasible; record failure not success. Local/PRD/Step6 descriptive, not new eligibility guards without signed amendment. B is a research target not formal regulatory compliance. Track H guard used custom-zero, do not confuse with B native reference.

Selection reads C/M/V labels and predictions only; E outcomes stored in a separate private stage, no E finiteness or missingness may influence V selection. Hash and write immutable full candidate roster, failure status, V metrics, A/B selections and fallback artifacts first. Evaluator receives frozen selections and verified E artifact. E never triggers reselection. Report failed E prediction scoring transparently. All policies and candidate budgets frozen before E. No refitting on T+C+M+V in primary; if prespecified sensitivity, new generator calibration required or clearly different estimand.

### 5.3 Required tests and failure fixtures

| Test | Pass condition |
|---|---|
| Approval | Missing/extra/mistyped records rejected; fresh absent not falsely approved; distinct private vs release gates |
| Bank | Exact task IDs 0..17, one each, correct family/rho, origin, seed, protocol and actual byte hashes; missing/duplicate/wrong config/technical smoke rejected |
| Data | Counts and exact ordering, ID uniqueness, feature list/hash, no unauthorized root/symlink; mismatched outcomes rejected |
| C/M | Target sourced only from C; frozen C map; M rematch tolerance; map constraints and extrapolation checked |
| Wrapper | ORIG_ROOT present, both residual learners, both map constraint variants, both fractions, all 18 smoke tasks |
| Selection | Fixture with affine drift, infeasible family, deterministic ties, A excludes native/level, B uses all prescribed guards; E mutation cannot change V outputs |
| Output | Collision/replay refuses; selection hash written before E read; incomplete/malformed output fails; no publication in smoke |
| Inference | R7 parity under variable n, R6 sensitivity, paired draws, exactly 999 unique rep IDs, no silent invalid-draw deletion; fixed oracle re-estimated per replicate |
| Audit | Complete candidate ledger, fallback and failure counts, native parity, source hashes, runtime/compute budgets, exposure log |

Gate: run actual submission wrapper integration smoke, review logs, freeze approved production protocol, execute first origin/one seed, full R9 QC. Only then extend origins/seed refit-reselect sensitivity. Estimated compute is not an authorization; report actual jobs/time. If QC fails, stop and repair; no results claim until validated.

### 5.4 Endpoints and inference

A primary paired E log-MSE difference to frozen affine jointly with realized slope and target deviation. Show actual relative RMSE as interpretability, no E rematching except labelled diagnostics; decomposition above for transfer vs direction. B joint guard outcomes and failure/fallback rates, relative accuracy, observed targets. Primary Surrogate rematched vs affine; secondary vs strong score-only, feature-aware, Direct vs affine. Full candidate frontier and budgets; no best-E selection. Paired PIN percentile intervals 999 common draws; recompute ratios/median/proxy, shape diagnostics, target and levels as relevant. Fixed-fit scope. Township and month block sensitivity; origins not independent. Refit/reselect sensitivity three seeds separately from paired interval; record fixed seeds and selection variation. 90% two-sided interval wholly within ±signed practical margin for equivalence if prospectively adopted; one-sided 95% noninferiority upper; 0.5% relative RMSE maps to +1.0025% MSE (lower -0.9975%), not 0.25%. Other margins PRB .01, VEI 1pp, COD .5pp. Holm only with valid prespecified p-values; otherwise intervals unadjusted exploratory. No equivalence from failure to reject zero. Include uncertainty for both methods and comparator differences, not just independent per-model intervals. No causal interpretation from different fitting targets or features.

### 5.5 Outcome-dependent writing rules

| P result | Warranted conclusion | Not warranted |
|---|---|---|
| Score-only equals/exceeds retraining with practical margins and comparable correction | Simpler score correction sufficient for tested workflow | Universal no-value of retraining |
| Flexible score-only loses, feature-aware catches up | Non-score features or capacity/target matter under tested implementations; compare capacity-controlled pair | Pure information effect without matched information design |
| Surrogate improves matched risk or shape and operational metrics against strong comparators | Incremental benefit for tested protocol, margins and uncertainty | All settings/markets, latent equity, legal compliance |
| Shape benefit without practical metric benefit | Diagnostic mechanism, not operational advantage | Best intervention |
| Transfer fails or no feasible V policy | Explicit failure and native fallback; scientific negative result | Retune using E or suppress failures |
| Results vary by origin/seed | Heterogeneity, report each | Independent replicated universal improvement |

W08 only after principal bank/QC: matched-capacity score-only vs features; cross-fit moments with C time-aware folds, nuisance mean error effects on v and third moment, no causal variance/skewness claim absent conditional adjustment evidence. W05 genuine historical timestamps or drop/lag verified features; no treating current snapshot as historical as-of. W13 F only actual unseen, eligible, authorized data under frozen protocol and new exposure record. Retune ordinary sensitivity after P if motivated, fixed budget on development; no NN, synthetic sweeps, exact curvature algorithms, new loss families, or unrestricted search. External faithful replication only if data/design warranted; keep external appendix. CCAO shadow trial subject to institutional approval, no automatic deployment.

## 6. Final manuscript structure and exhibit plan

Use the actual 32-page private draft + v43 authorial source, reconcile this package and latest private rev2 through diff and source crosswalk. Preserve title, author list, labels and reference history. No competing rewrite. Aim roughly 15–19 body pages plus proof/evidence appendices; page count not a scientific requirement. Abstract about 200–250 words if feasible; update only after P results. H abstract must state retrospective evidence and limits; P abstract only actual controlled findings. Six main sections:
1. Introduction/related work: problem, information vs correction, three contributions, closest prior art.
2. Setting and measures: baseline original Figure 1; define slope, ratio metrics, level/accuracy, all ranges and scope.
3. Methods: ideal Direct and Surrogate, score sufficiency, finite implementation; proofs in appendix, no theorem-count inflation.
4. Data and design: provenance, 994 search caveat, H vs P chronology, fitting/selection, uncertainty. Add P design only when executed for submitted paper.
5. Results: H selected table + full paths (updated log-RMSE/VEI), joint criteria; H affine comparison + level sensitivity; proxy profiles and paired local analysis; shape/PRB mechanisms. After P, lead with the controlled same-generator comparison, then operational policies, transfer/local sensitivity; H paths supporting evidence. Don't mix H and P denominators. Use a compact comparison table with realized slope, log-MSE/RMSE, PRB, VEI, COD, median and uncertainty. Keep original v1 Figures 1/7; original sale-price grouping clearly labelled. New proxy profile complements rather than replaces all Nash evidence. Preserve multidimensional original path anchors and Appendix evidence. No redundant main figures for small shape algebra. Full external benchmark appendix only.
6. Discussion: what simpler calibration buys, tradeoffs, limitations (latent value, noisy price, as-of, sold-stock, retrospective, strata, actual assessment/ tax). No claims unsupported by P or F.

Formatting: consistent cohort labels and units, absolute vs signed percentage vs pp, exact named reference in every table, uncertainty type in captions, readable vector graphics, no cropped/rescaled unreadable tables, page inspection at actual size, avoid large [H] whitespace, numbered equations/propositions and crossrefs. Table 5 correction 0.948→0.967; external Surrogate cells St Louis 71.7, Allegheny 66.4, Miami–Dade 56.0. Correct dcor vs assessr attribution, MAPE definition, complete objective scaling. Include changes-from-v1 appendix. Reconcile old ED standard vs adopted 2026. All empirical values generated or traced, not transcribed in final local source.

## 7. Owners, gates and stop rules

| Gate | Owner | Evidence and disposition |
|---|---|---|
| H1: historical evidence | Cluster agent | R28–R35 closed numerically; R7 bootstrap rerun + independent audit of R36/R37 |
| H2: authoritative integration | Manuscript agent + authors | Actual private source, v43 and rev2 crosswalk, restored figs/biblio, generated tables, diff and SHA256 |
| H3: proof and source review | Independent human + author | Review actual assumptions, finite/popu distinction, prior art, every claim/figure trace; no unsupported firstness |
| H4: build and visual | Manuscript agent/author | Compile actual integrated source, no unresolved references, render all pages, inspect tables/figures, archive exact build |
| P0: production | Cluster agent | Fail-closed test matrix; private execution approval + frozen manifest; old runner defects not fixed by docs alone |
| P1: primary origin | Cluster agent | 18-fit full bank and both analyses; R9 QC; no further origins until pass |
| P2: complete P | Cluster agent | Approved extra strengths/sensitivities, 3 origins/3 seed refit-reselect, intervals and all failures |
| M: mechanism/as-of | Cluster + data custodian | W08, W05 conditional on valid inputs; no fabricated timestamps; no delay to primary P |
| F: fresh | CCAO/author | Verified prior non-exposure and permission, independent qualified data; absent -> retrospective only |
| R: release | Authors/coauthors/CCAO | Actual coauthor approval, relevant data/publication clearance, archive exact source/results and public aggregate-only artifacts |

No new standalone rewrite after authoritative integration. No extra theorem or sweep unless fixes a material defect or answers the central comparator question. A high-quality negative result is valuable. Strongest paper depends on actual evidence, not a predicted platform score. Explicitly mark pending gates; no invented author decisions or unexecuted results. This plan is a consolidation and proposed technical acceptance contract; does not supersede signed protocol values or authorize jobs.

## 8. Review notes, 2026-12-15 (proposed; not author decisions)

From `docs/reviews/2026-12-15_outcomes_1_2_assessment.md`:

- **(a) R7 bootstrap repair is done (FINDINGS R38).** VEI bounds move ≤ 0.042 pp and no conclusion changes. Report paired VEI intervals from `research/v2_r7_bootstrap_rerun_2026-12-15/out/pin_cluster_bootstrap_r7.csv`.
- **(b) The optional strong-Direct strengths in §5.1 are exposure-selected.** 18.4207 and 24.4205 were chosen as forward-2025 guard passers (`docs/research/V2_HISTORICAL_AGGREGATE_AUDIT.md:16`). They skip the grid points 15.9986 and 21.2095, and forward 2025 is a Track P E period. Author decision: drop them, or use the contiguous segment {15.9986, 18.4207, 21.2095, 24.4205}. Either way, label the results "exposure-informed, B-only coverage" in the freeze record.
- **(c) The score-sufficiency proposition is untested by the bank.** No comparator fits the weighted score-only target E[wY|S]/E[w|S]. Author decision: add one weighted score-only calibrator per Surrogate strength (C-fit, M-rematched), or disclaim and defer to W08.
- **(d) The §5.4 transfer-vs-direction decomposition is order-dependent.** Report both orderings or the symmetric split.
- **(e) Analysis B needs explicit decisions in the freeze record.** The COD reference and units (absolute COD points vs native) and the ordering (protocol §5 "smallest correction" vs R7 lexicographic) both need a dated decision.


**Update, 2026-12-15 (later):** items (b), (c) and (e) were decided by the author and recorded in `docs/TRACK_P_FREEZE_2026-12-15.md`:

- contiguous strong-Direct segment, labelled exposure-informed and B-only;
- weighted score-only calibrator added;
- Analysis B uses the contract rule, with COD ≤ native + 1 absolute point.

Item (d) is handled in reporting.

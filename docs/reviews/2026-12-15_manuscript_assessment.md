# Manuscript assessment — 15 December 2026

**Work package:** W02 (claim/number trace) and v2 manuscript planning.
**Branch:** `review/manuscript-assessment-2026-12-15`, based on `e222bb8` (`research/closure-stage2-2026-12-15`).
**Inputs assessed:**
1. External status memo: "Current repository status / Table 20 / Track P / workflow" (pasted, not in repo).
2. V2 editorial redesign package at `manuscript/v2_editorial_redesign/` (untracked; `SHA256SUMS` verified OK for all 17 files).

**Method.** I checked every numerical claim I could against the committed evidence:
- `research/canonical_data_map_2026-12-14/v1_table6_recomputation.csv`
- `research/closure_stage2_execution_2026-12-15/{w01_vei_approved_audit, prb_mechanism_summary, shape_polarization, level_slope_transfer}.csv`
- `research/closure_stage2_execution_2026-12-15/w02_v1_table_trace/`

I re-derived the main identities by hand. I compiled the draft with Tectonic in a scratch copy; pdfLaTeX is not installed here. I did not check the literature online, and I did not access the private v43 source, the original-paper repository or any cluster storage.

**Status labels:** *verified* = matches committed artifacts or re-derived; *unverifiable* = the evidence is not available to this reviewer; *error* = contradicted by committed evidence.

---

## 1. Status memo

| Element | Verdict | Notes |
|---|---|---|
| Remote state: `main` d8bac28, stage II e222bb8, PR #16 draft at abee3c4 | Verified | Original-paper repo commits (`5089a2f`, `1a84ebd`) not checked. |
| Commit `7409393` (Table 20 recovery) not public | Verified, and stronger than stated | The commit is also absent from this local clone. The recovery exists only wherever the research agent ran it. |
| "473 assertions", finalization package, historical aggregate reproduction | Unverifiable | Nothing in the repo supports these. The "Very high" confidence labels are not justified for artifacts the memo's author also could not inspect. |
| Table 20 count: "1,881/1,881 accounted; 1,880 consistent (99.947%)" | Arithmetic correct, categories merged | Committed trace: 1,835 value-traced, 35 text/count-verified, 10 untraced, 1 disagreement (27 normative cells excluded). If the recovery holds, the correct statement is **1,845 value-traced + 35 count-verified + 1 documented transcription error**. The 35 are not value matches and should not be folded into "consistent". |
| Calibration lineage ("scientifically appropriate") | Incomplete | Offsets are estimated on cross-validation fold models and applied to the final refits, so they transfer across generators. The redesign draft says this (§4); the memo does not. State it wherever the recovery is reported. |
| W02 numerical-trace closure vs claim/figure audit | Correct | Numerical traceability is not interpretive correctness. The figure and claim audits remain open. |
| Track P architecture (prepare → fit → residual/calibration → V selection → E evaluation → QC) | Consistent with protocol | 18 fits and T/C/M/V/E blocks match `CCAO_V2_PROTOCOL.md` §§5–6. The three added requirements are sound: separate execution from publication authorization, test failure paths, freeze before substantive fits. |
| "Already approved R10 items 1–7" | **Not recorded** | `HANDOFF.md` still lists R10 author sign-off as pending. Record approvals only from an actual author decision, with date and approver. This memo cannot be the record. |
| τ_β = 0.02 reference-relative, 0.01 sensitivity | Consistent | Matches the R6 fix range (0.01–0.02). It is still a sign-off value. |
| Strong-Direct coverage at ρ = 18.421 and 24.421 | Unverifiable | These values do not appear in the protocol or the evidence. Add their derivation before freeze. |
| Recommended next steps (§§5–6) | Appropriate | Within the current AGENTS.md scope (W01/W02/W04, then the frozen comparison). |

**Value:** moderate. The memo is a sound go-ahead, but it reports unverified results with high confidence and pre-records approvals. Use it as direction only, not as evidence.

---

## 2. Editorial redesign package

### 2.1 Verified correct

**Exhibit values.**
- All 10 rows × 11 fields of `exhibits/historical_selected.csv` match the committed Table 6 recomputation and the R7-stable approved-VEI audit, with ρ matching exactly. Maximum difference is below 1e-9.
- All 10 rows have status `outside_regressive`.
- `historical_table.tex` rounds the CSV correctly.

**Abstract numbers.**
- Surrogate Nash |PRB| reduction: 48.6 % held-out, 39.4 % 2025.
- Surrogate Nash log-RMSE increase: +3.05 %, +1.67 %.

**Matched comparison (v1 Table 17, from the cell trace):**
- Affine has lower log-RMSE than Direct at 4/5 targets and than Surrogate at 5/5.
- Surrogate has lower ΔNL than affine at 5/5, lower COD at 5/5 and lower dCor at 4/5.

**Mechanism numbers.**
- PRB ratio remainder: −0.0291 to −0.0390 over the 12 audited rows. These include two post-hoc maps per cohort, not only the trained models.
- Moment-matched Gaussian ratio term: |·| ≤ 0.002.
- Surrogate raw-gap minima: 0.859 held-out, 0.7595 for 2025.
- Direct ρ = 1.677 in 2025: the drop in squared log error is driven by level. Mean residual² falls from 0.00113 to 0.00044, while variance rises slightly.

**Counts.**
- 344,607 + 38,290 = 382,897.
- Track P block counts in `TRACK_P_INSERTION.md` match protocol §5.
- The 42-sale held-out difference (38,332 vs 38,290) is correct.

**Mathematics.** All re-derived with the repository's coefficient conventions (Direct J = E[e²] + ρC²/2; Surrogate weights 1 + ρc²):
- Calibrated-predictor identity and Bayes slope −E Var(Y|X)/Var Y.
- Affine-closed Direct frontier. The proof only needs affine closure plus global optimality, which gives A_f ≤ A₀ for every member.
- Direct covariance C_ρ = (A₀ − B)/(1 + ρA₀/2).
- Cost ΔR/R₀ = q²|β₀|/(1 − |β₀|). The example (q = 0.5, |β₀| = 0.15) gives +4.41 % MSE and +2.18 % RMSE.
- Surrogate conditional shift ρ(2av + κ₃)/(1 + ρ(a² + v)), with derivative ≥ 3/4 in the symmetric homoskedastic case.
- G(a + bf) = b²G(f), with the normalized-gap derivative 2bG(B − bk)/D² peaking at slope neutrality.
- Exact PRB decomposition, including L = Y + ℓ/2 + log cosh(ℓ/2).
- Direction/spread/level decomposition.
- Unequal-target bridge identity.
- Latent-covariance shift and the threshold Var(U) < −(C₀ + C₁)/2.
- RMSE→MSE margin conversion: 1.005² = 1.010025.

**Structure.** I agree with the strongest elements:
- The research question moves from "reduce regressivity while preserving R²" to training-time vs calibration-based correction.
- Two manuscript states: H (historical core now) and P (after Track P).
- The claim ledger with prohibited claims.
- The outcome-conditioned abstract table in `TRACK_P_INSERTION.md`.
- External counties move to an appendix.
- Table 20 is promoted.
- The P0 corrections: adopted IAAO standard, MKI 0.948→0.967 and band removal, mixed vintages, R² "improvement" relabeling.

### 2.2 Errors and required changes (ranked)

1. **The headline is selective. Fix the abstract and §5.1.**
   - The abstract reports only Surrogate Nash, which is the costliest selection.
   - The Direct selections cut |PRB| by 26.0 % / 23.6 % (constrained) and 29.9 % / 27.0 % (Nash). Their log-RMSE changes are +0.22 % / +0.07 % held-out and **−0.39 % / −0.36 % in 2025**.
   - Leading with "accuracy cost" therefore misstates the Direct evidence, which the proposed figure itself shows.
   - Report both families with signed log-RMSE changes.
2. **Error, draft l. 127:** "Moderate Direct settings have … weaker reductions in PRB." This is false in 2025: Direct constrained 23.6 % and Direct Nash 27.0 % vs Surrogate constrained 22.0 %. It is true on held-out only. Rephrase per cohort.
3. **Error, draft l. 164:** "For Surrogate, the interaction is negative over the audited paths." The committed cross term reaches +0.034·G₀ (held-out) and +0.020·G₀ (2025) at some strengths. Write "predominantly negative" and give the range (−0.48 to +0.03 held-out; −0.74 to +0.02 in 2025).
4. **Theory vs evidence gap.**
   - The ideal cost formula is relative to a calibrated optimum. The CCAO custom-zero fit is not at one: mean log residual is −0.058 held-out and −0.034 in 2025.
   - That is why observed Direct and affine costs fall below the ideal q² law, and are negative in 2025.
   - Say this explicitly next to the cost result. The draft only touches it in §5.3 (l. 162).
5. **Material omission:** the linear benchmark.
   - R20: on held-out data the linear benchmark is *acceptable* under Step 6 (VEI −11.57 %, interval [−13.62, −9.52] overlaps the band). In 2025 it is unacceptable (−17.30 %).
   - Every LightGBM configuration is unacceptable on both cohorts.
   - Draft l. 57 mentions only that LightGBM has lower error and more negative equity. Add one qualified sentence, keeping the feature-processing caveat.
6. **The 10 untraced Table 20 cells go into a main-text table.** The rows are Direct ρ = 2.223 and Surrogate ρ = 0.409, columns c_med, median and smeared. Label them "published values; recomputation pending" until `7409393` (or its equivalent) is committed and inspected. The package already lists this as a gate; keep it blocking.
7. **Compilation claim.** Tectonic (XeTeX) reports one overfull hbox (11.7 pt, ll. 109–111). The "no overfull boxes" claim is for pdfLaTeX, which I could not run. Minor.
8. **Proposition wording (l. 80):** change "an affine minimizer has covariance" to "there is a minimizer of the stated affine form, with covariance", to match the existence-only proof.

### 2.3 Value judgements

- **Unequal-target bridge (§10 of the memo, `PROOF_AND_REVIEW_GATES` §4).** It is correct, but it follows by adding and subtracting one term. Since A_f = B·corr²(f, Y), the "direction" term is a correlation comparison. A 256-fixture numerical check adds nothing for an algebraic identity. Keep it appendix-only and conditional, as proposed, and do not list it as a contribution.
- **Affine shape law.** G(a + bf) = b²G(f) is a one-line linearity fact. What deserves prominence is the executed signed polarization (R23) and the normalized-gap peak. The identity should stay a supporting step.
- **Title.** Keeping "Reducing Regressivity" is defensible for arXiv continuity. However, every selected configuration remains unacceptably regressive under the adopted standard. The abstract qualification (measured, mitigation vs attainment) is therefore mandatory, not optional.
- **The Track P insertion contract and claim ledger** are the highest-value parts of the package. They prevent outcome-driven rewriting.
- **Page target, section map, deletions:** reasonable, and author choice.
- **Literature positioning** (Treder precedent, Smith information vs correction, Candogan as a distinct construction): appropriate. I did not check the citations online, and the Hou priority check remains open.

---

## 3. Repository handling (decision needed)

`manuscript/` is untracked and contains:
- `CCAO_v2_editorial_redesign.zip`, a duplicate of the extracted folder;
- `.DS_Store`;
- a complete proposed v2 manuscript rewrite.

AGENTS.md excludes unpublished author drafts from this public repo, and the package README itself says "no public repo changes". Recommendation:
- Do not commit `working_draft.tex` or the ZIP until the authors decide on publication scope.
- The registers (`CLAIM_LEDGER.csv`, `CHANGE_REGISTER.csv`), `PROOF_AND_REVIEW_GATES.md` and `TRACK_P_INSERTION.md` are planning documents comparable to existing `research/*/candidate_*` files. They could be committed if the authors agree.
- Never commit `.DS_Store`.

## 4. Proposed manuscript changes (for the v43 integration)

Apply items 1–6 and 8 of §2.2 to the working draft before using it as a source of candidate text. All other package recommendations stand as written.

**Tests run:**
- SHA256 check of the package.
- Exhibit-vs-evidence join: 0 mismatches.
- Recomputation of all quoted percentages and counts.
- Hand re-derivation of all identities.
- Tectonic compile of a scratch copy.

**Not run:** pdfLaTeX, literature verification, inspection of `7409393`, v43 crosswalk.

---

## Dated correction — 2026-12-15 (later the same day)

The original text above is kept unchanged. After the [editorial-closure review](2026-12-15_editorial_closure_review.md), three statements in it are corrected:

1. **§1, strong-Direct coverage.** "These values do not appear in the protocol or the evidence" is wrong for the evidence. ρ = 18.421, 21.210 and 24.421 are in the committed `level_slope_transfer.csv` and `w01_vei_approved_audit.csv` at `e222bb8`. In 2025 they meet the three historical necessary guards under the native level convention. They are absent only from the protocol text.
2. **§2.2 item 5.** "Every LightGBM configuration is unacceptable on both cohorts" should read "every **selected** v1 Table 6 configuration". Stronger path members attain the VEI point band.
3. **§2.2 item 6.** Of the 10 untraced Table 20 cells, **8** appear in the compact main-text exhibit; the two `c_med` constants are not displayed.

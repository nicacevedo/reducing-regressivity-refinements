# Canonical evidence status for W01, W02 and W04 (2026-12-14)

**Purpose.** This file records what canonical evidence exists, what is publicly verifiable and what is blocked. Facts come from this repository, the v1 PDF and **read-only** inspection of public pages and repositories on 2026-12-14. Nothing was downloaded except the IAAO standard PDF, which was hashed and not committed. No access to restricted data is assumed or implied. The controlling analysis plan is [CCAO_V2_PROTOCOL.md](CCAO_V2_PROTOCOL.md).

Status codes:

- **AVAILABLE**: in this repo or verified locally;
- **PUBLIC**: publicly verifiable, not yet used;
- **BLOCKED**: needs the authors or CCAO;
- **NOT DONE**: possible now but not executed.

## 1. IAAO 2026 Standard on Ratio Studies: AVAILABLE (hash only)

- `https://www.iaao.org/wp-content/uploads/Standard_on_Ratio_Studies.pdf` served, on 2026-12-14, a PDF with SHA-256 `bd1c4b556b19479636129f17e3d5a85bcd7b21909159ef87dfcfdc3ad8f0b0ad`.
  - Its text reads "Approved September 2026", ISBN 978-0-88329-208-2.
  - It is byte-identical to the copy used in the 2026-12-14 reviews.
  - This resolves the earlier concern that the endpoint served an older cover.
- Verified provisions: §8.2.1 (VEI preferred), §11.2.6 (±10% band) and Table E.3.1 grouping (20–50 halves, 51–500 quartiles, ≥501 deciles).
- The file is copyrighted. It is **not committed**; record the URL, date and hash only.

## 2. Canonical metric implementation: PUBLIC; parity NOT DONE

- `ccao-data/assessr`: public, `DESCRIPTION` version 0.6.0, latest default-branch commit `ff5ec8b` (2026-10-29).
  - `R/formulas.R` implements `cod`, `prd`, `prb`, `ki`, `mki` and the `*_met` range checks (COD 5–15, PRD 0.98–1.03, PRB ±0.05, median ratio 0.90–1.10).
  - There is **no VEI function**.
  - Its documentation cites the IAAO standard by a generic URL and PRB as "Section 9.2.7", which is earlier numbering. It does not reference the 2026 edition.
- `assessr` PRB regresses (ratio − median)/median on log2(((assessed/median) + sale)/2). The repo's `metrics` and `vei_2026.py` use log2(proxy/median(proxy)). The centering differs, which leaves the OLS slope unchanged; this should be **confirmed numerically**.
- The repo's `research/consolidated/vei_2026.py` passed its boundary and scale-invariance tests (HANDOFF). Its tie handling and group-boundary rules still need a written check against Table E.3.1 text.
- **Blocker for parity runs here:** R is not installed in the project environment. Installing R and running `assessr` 0.6.0 on synthetic ratios is a small, unblocked task.

## 3. Published v1 source, configuration and code: partly AVAILABLE; canonical source BLOCKED

- v1 PDF (arXiv:2611.27009v1): SHA-256 `55b642a9…`, verified in the 2026-12-14 review.
- Repository research pilots: all original pilot scripts carry matching Git blob hashes. The exact 77-file restoration ZIP has SHA-256 `359f7869…` (see HANDOFF). These are pilots, **not** the CCAO pipeline.
- **Missing:**
  - the v1 manuscript source;
  - the "separate Python research translation" that produced the CCAO numbers (v1 §2.1), with its commit, configs, seeds and LightGBM version;
  - data-extract manifests.

  All are needed for W02.
- **Public context, not the v1 code:**
  - `ccao-data/model-res-avm` is public (AGPL-3.0), with year branches.
  - Pinned versions: `2024-assessment-year` LightGBM 4.3.0 / R 4.3.2; `2025-assessment-year` LightGBM 4.5.0 / R 4.4.2; `master` LightGBM 4.7.0 / R 4.6.1 (latest commit `e58a361`, 2026-12-09).
  - v1 states that the Direct objective (`mse cov`) was merged there, with `lightsnip` support. v1 also states its numbers do not come from that R implementation.

## 4. CCAO predictions and training data: BLOCKED

- **v1 data:** "the final residential-modeling extract provided directly by CCAO" (v1 §4.1), held by the authors. It is not public, not in this repo and must not be committed.
- **Public alternative (not verified, not downloaded):** the model-res-avm README describes public input files in bucket `ccao-data-public-us-east-1` under `models/inputs/res/<year>/` for 2021–2026.
  - Run outputs (predictions) are not published.
  - Cook open-data pages `wvhk-k5uv` (Parcel Sales), `x54s-btds` (Residential Improvement Characteristics) and `uzyt-m557` (Assessed Values) exist.
  - These would form a **different extract**. Using them requires a reconciliation audit against v1 counts (Table 3) before any comparison claim.
- **Stored predictions:** the repo has none. Whether the authors retain v1 per-sale predictions for the ordinary, Direct and Surrogate fits is **unknown**. This is the key question to ask.

## 5. Splits and test-exposure history: AVAILABLE (as published)

The v1 splits (Table 3) are:

| Cohort | Period | Sales |
|---|---|---|
| Development | 2016-01-01 to 2023-11-09 | 344,607 |
| Held-out | 2023-11-09 to 2024-12-31 | 38,290 |
| Full refit | 2016–2024 | 382,897 |
| 2025-forward | 2025-01-01 to 2025-12-29 | 26,641 |

- Both test cohorts have been inspected (v1 tables and reviews), so they are **exploratory only**.
- To this repo's knowledge, no analysis has touched 2026 sales.
  - They are the **leading candidate** for fresh CCAO validation, subject to access and verification of prior exposure, feature availability, assessment cutoff and qualification.
  - They are not the only possible cohort: later unseen periods or qualified external cohorts are alternatives.
  - Any cohort must be designated and frozen before outcome inspection.
- The exact split code, the same-PIN overlap share and the as-of feature audit are **missing** (W02).

## 6. Objective parity: pilot AVAILABLE; canonical BLOCKED

- **Pilot parity (E01):** native weighted Surrogate vs custom objective, max |Δprediction| about 9.97e-9 on one synthetic configuration. Reproduced in the 2026-12-14 review.
- **Not done:** canonical CCAO native vs custom-zero parity, and weighted-objective scaling parity. Both need the canonical configuration and data.

## 7. Analysis feasibility by input

| Analysis (CCAO_V2_PROTOCOL) | Stored per-sale predictions (ordinary/Direct/Surrogate on C, V, test) + Y | Needs new fits |
|---|---|---|
| Metrics, W01 parity, VEI grouping | yes | no |
| A: mean-only, affine, monotone, flexible score-only maps (3–5) | yes | no |
| Score + features maps (6) | yes, if as-of features for C/V/test are also available | no |
| Nonlinear residual correction (7) | features required | small LightGBM fits on C |
| Direct, Surrogate native/level/rematched (8–9) | yes, if stored at all strengths | otherwise retrain on T |
| B operational selection | yes | no |
| Paired bootstrap | yes | no |
| Refit and seed uncertainty, PIN-disjoint sensitivity, W04 parity | no | yes |
| W08 moments | yes, with C features | no |

## 8. Minimum executable next steps

1. **Ask the authors (blocking):**
   - Do per-sale v1 predictions exist for T/C/V/test splits or for the v1 splits, and for which strengths?
   - Can the Python research translation (commit, configs, LightGBM version) and the extract manifest be shared privately or by hash?
   - Is a 2026 cohort obtainable?
   - Who signs off the margins in [SIGN-OFF]?
2. **W01 (unblocked):**
   - install R;
   - run `assessr` 0.6.0 `cod`/`prd`/`prb` against the repo implementations on synthetic and public (King/Ames) ratios;
   - add tie and grouping tests for `vei_2026.py` against Table E.3.1;
   - commit aggregate results only.
3. **W02 (partly unblocked):** claim-to-evidence trace for v1 tables using the published PDF; list every number lacking a code or config source.
4. **W04 (blocked until item 1):** canonical native vs custom-zero parity.
5. **Freeze CCAO_V2_PROTOCOL v1.0** when the §9 conditions hold. Only then run analyses on stored predictions, starting with the A analysis on development cohorts, which are exploratory.

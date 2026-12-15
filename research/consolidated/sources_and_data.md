# Priority literature and data register

## Directly relevant prior art (read/verify full texts before claiming priority)
- Treder et al. (2021), correlation-constrained regression: https://doi.org/10.3389/fpsyt.2021.615754 — exact scaling; Direct/affine relationship.
- Lee and Chen (2026), Outcome-Calibrated Regression: https://arxiv.org/abs/2605.29255 — hard mean and slope constraints; compare soft formulation.
- Kuo et al. (2021), covariance-related neural regression loss: https://doi.org/10.3389/fpsyt.2021.626677 — compare scalar penalty explicitly, not assumed identical.
- Candogan, Han, Lu, Achieving Fairness and Accuracy in Regressive Property Taxation — closest domain comparator, K-segment; already cited in v1.
- Yang et al. (2021), Delving into Deep Imbalanced Regression: https://proceedings.mlr.press/v139/yang21m.html — density/label smoothing control for Surrogate.
- Agarwal et al. (2019), Fair Regression: https://proceedings.mlr.press/v97/agarwal19d.html — group fairness distinct from outcome-conditioned moments.
- Amornsiripanitch (2022), Why Are Residential Property Tax Rates Regressive?: https://www.philadelphiafed.org/consumer-finance/mortgage-markets/why-are-residential-property-tax-rates-regressive — IV, measurement error and omitted information. Compare Berry (2021), McMillen/Singh (2023), Clapp (1990), and IAAO 2023 task force; do not conflate estimands.
- Hou (November 2026), A Theory of the Contributors to Estimated Regressivity in Property Assessment: https://www.maxwell.syr.edu/research/center-for-policy-research/research-publications/working-papers/a-theory-of-the-contributors-to-estimated-regressivity-in-property-assessment — full derivation comparison outstanding.
- Smith et al. (2026), Tradeoffs are Domain Dependent, and Hidden Errors in Big Data — already cited; richer information and commercial-record error. Liu (2026), revised Fairness Drift — compare dated versions.
- Bidanset et al. (2017), geographically, temporally, characteristically weighted regression: https://researchexchange.iaao.org/jptaa/vol14/iss2/1/ ; Cohen, Coughlin, Zabel (2020): https://doi.org/10.1007/s11146-019-09718-8 ; Bidanset et al. (2025) spatial clustering already cited. Local comparable modeling is established.
- Roberts et al. (2017), structured CV; Meyer et al. (2018), target-oriented validation — distinguish future prediction from spatial extrapolation.
- Wang, Fang, Liu (2017), stochastic compositional gradient descent: https://arxiv.org/abs/1411.3803 ; Lian et al. (2017): https://proceedings.mlr.press/v54/lian17a.html — stochastic compositional objectives; U-statistics established.
- Sigrist, GPBoost / Gaussian process boosting — dependent-data Newton/GLS leaf updates; closest algorithmic overlap for nonseparable Hessian. McGaffin/Fessler, diagonal majorizer design — row absolute sum construction is established. Sherman–Morrison, Woodbury, MM and Laplacian penalties are not new general mathematics.
- Duan (1983), Smearing Estimate — calibration; Case/Shiller repeat-sales heteroskedastic model, Handbook on Residential Property Price Indices (2013), Tamer (2010) Partial Identification — repeat-price variation is not automatically transaction noise.
- IAAO Standard on Ratio Studies, approved September 2026: https://www.iaao.org/wp-content/uploads/Standard_on_Ratio_Studies.pdf ; Standard on Mass Appraisal (2025) and AVM standard (2018). Archive exact versions; endpoint cache inconsistent.

## Data priorities (availability of portal verified, actual downloads/joins not completed)
| Source | Access | Best use | Critical limitation |
|---|---|---|---|
| Cook County sales | https://datacatalog.cookcountyil.gov/d/wvhk-k5uv | public replication, qualification and PIN linkage | different extract; historical availability and missing records |
| Cook characteristics | https://datacatalog.cookcountyil.gov/d/x54s-btds ; https://datacatalog.cookcountyil.gov/d/nj4t-kc8j | spatial features/full inventory | historical characteristics may be backfilled, especially before 2013 |
| Cook assessment stages | https://datacatalog.cookcountyil.gov/d/uzyt-m557 | shadow and assessed-value changes | distinguish model, notices, certified and appeal outcomes |
| King official sale extract | https://www5.kingcounty.gov/sdc?Layer=rpsale_extr | larger verified real sales, repeat-sale qualification | building/history versions, non-arm's-length filters and permits |
| Philadelphia | https://opendataphilly.org/datasets/philadelphia-properties-and-assessment-history/ | assessment history, transfers, administrative replication | deed joins and classification/vintage |
| NYC | https://www.nyc.gov/site/finance/property/property-annualized-sales-update.page | separate large market, assessment rolls | co-ops/condos, class rules and address/PIN joins |
| Massachusetts | https://www.mass.gov/info-details/massgis-data-property-tax-parcels | parcel geography and town replication | heterogeneous assessment dates, longitudinal coverage |
| England/Wales PPD | https://www.gov.uk/government/statistical-data-sets/price-paid-data-downloads | geospatial/temporal generalization; EPC linkage | transaction date versus disclosure, EPC timing, property match |
| FHFA HPI | https://www.fhfa.gov/data/hpi | market-time adjustments, vintage sensitivity | aggregate index not independent latent value or noise measure |

Use licensing/terms and a frozen data manifest. Prioritize public Cook plus official King; fresh data holdouts cannot be selected after outcomes observed. For latent value, require dated independent appraisals or verified repeat pairs, permits, quality-adjusted indices, selection sensitivity. Never treat naive repeat variance as an identified noise share.

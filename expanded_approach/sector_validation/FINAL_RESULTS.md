# Sector validation findings

28 November 2026. **Keep expanded-geography R1 FULL_RAW as the primary benchmark. Its aggregate advantage survives the earlier repeated validation, and the new HQ-role sensitivities do not change Atlanta's overall conclusion. Sector shortfalls need much more caution: none of the 21 Atlanta sectors passes the predeclared negative-gap screening gates.**

## What was tested

All 21 sectors across six fivefold metro partitions, plus the separate four-region stress test. Original 49 development metros are the primary comparison. Atlanta stays out of every training fit. Each sector is compared with an employment-proportional baseline learned only from that outer training set. Losses are averaged within metro before the paired bootstrap. We also reviewed all 500 historical sector/industry assignments, all 15 Atlanta HQ records against dated primary filings, the top 10 predicted Atlanta firm contributions against the publisher records, and five additional HQ-role exceptions. Four isolated scenarios were retuned and refitted using the provided split and non-Atlanta final training set.

## Prediction quality differs by sector

R1 has lower point-estimate MAE than the sector employment baseline in **17/21** sectors. The paired 95% interval is wholly below zero in **9/21**. Those intervals are exploratory and unadjusted for multiple sector comparisons; rare sectors need particular caution. Full results, support counts, probability losses and regional stress losses are in [the sector table](reports/sector_validation_summary.csv).

| Sector | R1 MAE | Employment MAE | MAE difference, 95% interval | Atlanta observed / expected |
| --- | --- | --- | --- | --- |
| Health Care | 0.661 | 0.797 | -0.136 [-0.227, -0.057] | 0 / 1.00 |
| Financials | 1.202 | 1.459 | -0.256 [-0.469, -0.065] | 2 / 2.18 |
| Technology | 1.165 | 1.242 | -0.077 [-0.297, +0.106] | 0 / 1.67 |
| Transportation | 0.349 | 0.369 | -0.020 [-0.051, +0.011] | 3 / 0.32 |

Health Care and Financials have clearer predictive advantages over the simple baseline. Technology's point estimate improves, but the interval includes no improvement. Transportation's small average advantage is also uncertain. Aggregate HQ accuracy therefore does not establish equal sector accuracy.

## Atlanta gap stability does not establish a shortfall

- **Technology:** 0 observed, 1.67 expected. Ordinary refits expect 0.87–1.95; regional refits 1.06–1.82. The empirical sector error radius is 4.95 HQs, much larger than this negative gap.
- **Health Care:** 0 observed, 1.00 expected. Ordinary refits expect 0.80–1.12; regional refits 0.87–1.35. The error radius is 1.75, again larger than the gap.
- **Financials:** 2 observed, 2.18 expected. The residual changes sign across refits, so the small apparent shortfall is unstable.
- **Transportation:** 3 observed, 0.32 expected. This positive specialization persists across ordinary, regional and feature-removal refits and exceeds the descriptive upper error envelope (1.64). R1 tends to underpredict this local cluster. This is a retention-research lead, not proof that incentives caused or would preserve it.

Technology ranks as the largest negative gap in 90% of ordinary refits; Technology and Health Care occupy the first two positions in every ordinary refit. Their ordering is fairly stable, but the magnitude is not unusually large relative to held-out errors.

Every positive probability produces a negative residual when observed count is zero. Thus Technology and Health Care have 100% negative-sign stability without having a demonstrated unusual shortfall. The 95% error envelope uses worst-across-repeat absolute errors for each original metro; it is a diagnostic, **not a confidence interval or a formally validated prediction interval**. See [all sector assessments](reports/atlanta_sector_assessment.csv), [refits](reports/atlanta_sector_refits.csv) and [rank stability](reports/atlanta_gap_rank_stability.csv). No negative sector gap lies below its error envelope, even before applying the other gates.

## HQ-role and classification findings

All 500 broad sectors and detailed industries match the retained Fortune 2025 ranking. All 15 Atlanta records have supporting 2025 primary office/HQ evidence. Important qualifications remain: ICE has Atlanta and New York headquarters; Kraft Heinz has Chicago and Pittsburgh co-headquarters; Block has no formal HQ; and QVC's parent changed its principal office on 29 May 2025. The saved QVC supplementary SEC route points to its operating subsidiary rather than the Fortune parent. This ledger corrects that interpretation without rewriting publisher-derived labels.

| Scenario | Provided-split MAE | Atlanta expected |
| --- | --- | --- |
| Frozen FULL_RAW | 2.879 | 10.962 |
| Exclude Block everywhere | 2.870 | 10.959 |
| QVC later-2025 office | 2.921 | 10.719 |
| GuideWell as Health Care | 2.879 | 10.963 |
| All three changes | 2.881 | 10.718 |

The original 15 Atlanta selected points remain 15 in every scenario. Expected counts stay about 10.72–10.96. Thus the aggregate finding survives these reviewed ambiguities. The scenario MAEs use the **same provided partition**, not the six-partition mean of 3.072. Excluding Block also changes the candidate population and truth in its selected metro, so its small MAE change is not evidence of a better algorithm.

Classification meaning matters more than these small numerical changes. Global Payments is Business Services despite its payments technology functions. Thermo Fisher and Uber are Technology in this publisher taxonomy. GuideWell is Financials despite its detailed managed-care industry label; reclassifying it as Health Care has negligible aggregate impact. Atlanta's zero Technology count does not mean it lacks technology-related business activity. A historical coverage paragraph also calls Lululemon Apparel, while the retained ranking/cohort correctly say Retailing; Lululemon is excluded from supervised training, so that prose discrepancy has no model effect. Details and sources are in [the classification review](CLASSIFICATION_REVIEW.md).

## What to do before feasibility weighting

1. Keep FULL_RAW, the consistent historical publisher taxonomy, the 498-company roster and the existing two HQ-role exclusions as the primary comparator. Retain Block exclusion and QVC timing as labeled robustness scenarios. Do not choose labels by which version has lower MAE.
2. Define the policy function being targeted: whole-company selected HQ, payments/software functions, life-science activity or a specific investment project. Preserve the publisher sectors for benchmarking and add a separate documented policy-function mapping only where needed. Do not silently move firms between sectors.
3. Proceed with independently evidenced incentive-feasibility scores as a separate overlay, carrying these uncertainty flags and scenario ranges. Do not describe Technology or Health Care as validated shortages or translate expected-minus-observed directly into firms incentives could attract.
4. Investigate Transportation's existing cluster as a potential retention priority, with firm/project evidence on actual location needs, mobility and incentive response. The current 2025 HQ stock cannot itself distinguish new attraction, retention, historical advantage or incentive effectiveness. Causal claims require relocation/project histories, incentive exposure and a credible comparison design.

[Methods and limits](METHODS.md) · [Reproduction and output guide](README.md) · [Validation checks](reports/validation.json)

# HQ roles and industry classifications

The primary benchmark remains a consistent historical publisher-selected location. The full ranking audit finds **500/500 sector matches and 500/500 detailed-industry matches**. Dated primary filings support all 15 Atlanta records. The [21-row evidence ledger](tables/hq_role_review.csv) covers 20 firms and provides filing dates, URLs and section locators. The [review population](tables/review_population.csv) shows which records received independent HQ-role review versus publisher identity/taxonomy review only.

## Role findings that affect interpretation

| Case | Evidence and implication | Treatment |
| --- | --- | --- |
| Block | Its 2025 annual filing explicitly distinguishes the required Oakland executive-office address from a formal HQ under distributed work. | Flag the physical-HQ interpretation; test whole-roster exclusion. Preserve the frozen publisher point in the primary comparator. |
| QVC Group | The Fortune parent is CIK **1355096**. Its office changed to West Chester, Pennsylvania on **29 May 2025**. The saved supplementary CIK **1254699** annual filing belongs to operating subsidiary QVC, Inc. | Correct the entity-route interpretation in the new ledger. Test a later-2025 Philadelphia point; preserve the publisher's Denver snapshot. |
| ICE | Its annual filing describes headquarters in both Atlanta and New York. | Atlanta is a supported HQ. A selected Atlanta point does not establish absence of a New York HQ. |
| Kraft Heinz | Its filing names Chicago and Pittsburgh co-headquarters, with Pittsburgh as the principal executive address. | Preserve publisher-selected Chicago. Do not add co-HQ labels within this study. |
| Lululemon | Executive/administrative offices are in Vancouver; Sumner is identified as a distribution center. | Preserve its existing exclusion from supervised training in all metros. |
| Autoliv | The 2025-issued filing identifies principal executive offices in Stockholm. | Preserve the existing exclusion; later SEC address metadata does not settle the 2025 US HQ role. |
| Assurant / Global Payments | Dated filings support Atlanta parent executive/HQ locations. | Retain both local selected points. |
| Asbury / AGCO | Duluth is within the Atlanta MSA. Asbury also planned a move to Sandy Springs during 2025, inside the same metro. | Retain Atlanta CBSA; a within-metro move does not alter this target. |
| Newell / UPS / PulteGroup | Atlanta is supported; additional corporate or functional offices are described elsewhere. | Distinguish those roles from the selected parent location. |

The reviewed evidence does not justify removing any of Atlanta's 15 selected points. It does show why a selected-point zero elsewhere cannot establish absence of all HQ or office functions. We have not broadened the target into corporate footprint.

Key primary sources: [Block 2025 annual filing](https://www.sec.gov/Archives/edgar/data/1512673/000162828025007376/sq-20241231.htm), [QVC parent 2025 second-quarter filing](https://www.sec.gov/Archives/edgar/data/1355096/000155837025010714/qvcga-20250630x10q.htm), [QVC operating-subsidiary filing](https://www.sec.gov/Archives/edgar/data/1254699/000125469925000014/qvc-20241231.htm), [ICE annual filing](https://www.sec.gov/Archives/edgar/data/1571949/000157194925000003/ice-20241231.htm), [Kraft Heinz annual filing](https://www.sec.gov/Archives/edgar/data/1637459/000163745925000011/khc-20241228.htm). All other firm sources are linked in the ledger.

## Industry findings that affect policy use

Global Payments belongs to **Business Services / Financial Data Services** in the historical ranking, while its own [2025 filing](https://www.sec.gov/Archives/edgar/data/1123360/000112336025000011/gpn-20241231.htm) describes payments technology and software operations. The consistent Financial Data Services subgroup has eight eligible firms and one Atlanta selected HQ, versus 0.155 expected. This is a descriptive subgroup result without a separately validated industry-level error model. It demonstrates that the zero in the broad Technology sector is not a measure of all technology-related activity.

Thermo Fisher and Uber both belong to the ranking's **Technology** sector. Amazon belongs to **Retailing**. Those source labels are preserved even when functions might be relevant to life sciences, transportation or software policy. Any policy-function classification should be an additional documented mapping, applied consistently across the full cohort and justified independently of Atlanta's result.

GuideWell is the sole retained ranking/map detailed-industry disagreement. The ranking industry says **Health Care: Insurance and Managed Care**, while the map says **Insurance: Life, Health (stock)**. The ranking broad sector is nevertheless **Financials**, and the training data correctly reproduce it. The alternate Health Care refit is a functional interpretation sensitivity, not a source correction. It changes Atlanta total expected HQs by less than 0.002.

One historical prose paragraph in `study_1/expanded_500/OMISSIONS_AND_COVERAGE.md` calls Lululemon Apparel. The ranking and cohort correctly classify it as **Retailing**. This is a documentation discrepancy only: it is excluded from all supervised fits. The new addendum records the correction while preserving earlier frozen files and checksums.

## How to use these findings

Retain the historical taxonomy for model comparisons. Before feasibility weighting, identify whether the policy seeks whole-company HQs, a particular function, or an investment project. Apply feasibility evidence to that defined object. Do not reinterpret a zero publisher-sector count as absence of sector-related functions, and do not select a taxonomy because it creates a desired gap. See [the scenario results](reports/sensitivity_scores.csv) and [Atlanta sensitivities](reports/sensitivity_atlanta.csv).

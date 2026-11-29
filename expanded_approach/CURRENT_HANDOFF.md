# Current expanded-benchmark handoff

Updated 28 November 2026 after the incentive-feasibility research phase. Read the [cross-study handoff](../RESEARCH_HANDOFF.md) for the full discussion, rationale and remaining work. This is the current entry point for this folder; older run READMEs/reports are preserved phase records.

## Current selection and why

Retain **expanded R1 FULL_RAW** with 498 eligible firms, 99 non-Atlanta development metros, 42 raw inputs, whole-metro nested tuning and raw probabilities. Atlanta is reserved for assessment. This predicts the historical publisher-selected HQ stock, not relocation/incentive probabilities.

The original supplied-partition expansion comparison found MAE **3.564 → 2.879 (19.2%)** on the identical original49 metros. The later six-partition comparison gives the more conservative summary **3.551 → 3.072 (13.5%)**, with all six layouts favoring expansion. The same original49 population is primary; easier added-zero metros must not supply the headline gain. [Initial expansion](FINAL_RESULTS.md), [repeated validation](calibration_analysis/FINAL_RESULTS.md)

| Follow-up | Decision | Reason |
| --- | --- | --- |
| Size-adjusted reporting | Keep | Gives comparable rates/errors per 100,000 private jobs without changing the fit |
| Held-out permutation diagnostics | Keep | Explains model reliance; original and expanded supplied-partition diagnostics are complete |
| Sigmoid / size-aware calibration | Do not adopt tested corrections | Improved pooled totals did not improve held-out predictive performance |
| Remove entry/exit rates | Keep as lean alternative, retain FULL_RAW primary | Repeat MAE 3.028 versus 3.072; 0.044 gain below frozen 0.05 practical minimum |
| Remove management-company share | Reject removal | MAE worsens to 3.459, with all six partitions worse |
| Localized company/metro grouping | Retain global benchmark | Earlier grouping study did not improve the original R1 comparison |
| Broader corporate footprint | Deferred | User explicitly prioritized a consistent outcome over uncertain office/co-HQ coverage |
| PCA | Not run or required | Policy mechanisms remain clearer in interpretable source groups |
| Incentive weighting | Research specification complete; numerical implementation pending | Evidence must connect programs to exact factor changes at relevant scale |

## Atlanta interpretation that must carry forward

Final FULL_RAW expects **10.962 HQ points versus 15 observed**, approximately 0.433 versus 0.593 per 100,000 private jobs. The selected-point benchmark provides no overall Atlanta deficit finding. Positive residuals do not establish policy success. Refit ranges and empirical error envelopes are sensitivity/error diagnostics, not formal confidence intervals.

Sector validation is **complete**, superseding the calibration report's next-step recommendation to perform it. None of the 21 sectors passes the exploratory negative-gap screen. Technology **0/1.670** and Health Care **0/0.999** are stable apparent deficits, but their magnitudes lie within large held-out sector errors. Transportation **3/0.324** is a persistent positive concentration and a retention-research lead, without evidence of incentive causation. [Sector results](sector_validation/FINAL_RESULTS.md)

Taxonomy and bounded HQ-role review are also complete. All 500 source classifications match the historical ranking; all 15 Atlanta records have supporting 2025 office/HQ evidence. Preserve the documented Block, QVC parent/timing, co-HQ and exclusion qualifications. GuideWell's actual source broad sector is Financials; its Health Care alternative is a sensitivity. Tested role/taxonomy scenarios leave Atlanta expectations near **10.72–10.96**. [Evidence review](sector_validation/CLASSIFICATION_REVIEW.md)

## What the permutation results do and do not settle

The existing expanded diagnostics cover the provided outer partition, both matched original49 and all99. Scale, industry structure, occupations and management concentration have useful predictive signals. Individual and group importances overlap; do not sum them, infer their direction, or treat them as incentive elasticities.

Six-partition model validation is complete. **Six-partition non-overlapping grouped permutation analysis is still a proposed follow-up**, not an already completed extension. The feasibility register has ten non-overlapping source domains plus four dependent interactions. Those domains are a reporting proposal and do not yet have new group-importance estimates. [Implementation plan](../incentive_weighting/IMPLEMENTATION_PLAN.md)

## Next work after the research-only phase

1. Specify the policy function/outcome, eligible geography, program scope, budget and horizon.
2. Extract causal/implementation evidence and estimate attainable changes in the exact measured variable. City intervention reach is not automatically metro reach.
3. Evaluate source-group reliance and uncertainty without changing the selected comparator.
4. Combine signal and feasible-change ranges as an investigation overlay; examine sensitivity and keep missing evidence explicit.
5. Use longitudinal project/relocation evidence for attraction, retention or incentive-effect estimates.

No numerical feasibility weights, weighted predictions/ranking, PCA or broadened office labels exist at this stage. The latest instruction updated documentation only. [Weighting handoff](../incentive_weighting/RESEARCH_HANDOFF.md)

## Preservation and reproducibility

`README.md`/`FINAL_RESULTS.md` are frozen inputs to calibration analysis. `RESEARCH_STATUS.md` is the earlier pre-incentive-research snapshot consumed by the weighting research and included in the sector manifest. They are intentionally unchanged. This addendum records the later state without rebaselining their hashes. A regenerated historical report should not be mistaken for the newest cross-study handoff.

Recorded checks: initial expansion **500**, expanded permutation **22**, calibration **1,470**, sector/HQ review **251**. Current model/data artifacts are unchanged by the documentation update. Use each study's README and launcher for deliberate verification/reproduction, and avoid invoking retired entry points or rerunning source collection just to inspect results.

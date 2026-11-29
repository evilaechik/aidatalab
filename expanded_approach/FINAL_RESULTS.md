# Expanded R1 benchmark results

Completed November 28, 2026. All 500 validation checks passed.

## Recommendation

Use **expanded-geography R1 logistic regression** as the preferred development
benchmark for this fixed headquarters outcome. On the identical 49 original
held-out metros, MAE falls from 3.564 to 2.879, a
**19.2% reduction**. RMSE falls 15.4%.
The paired count-MAE change is -0.685 HQs per metro, with a
95% fixed-prediction bootstrap interval of -1.318 to -0.162.
31 of 49 original metros improve.

This is a related development experiment, not an independent temporal test.
The intervals retain fitted predictions and omit refitting, tuning, family
selection, source error and spatial dependence. The frozen recommendation rule
requires both lower original-49 MAE and a wholly negative descriptive paired
interval; expansion meets that rule. Atlanta outcomes did not select the winner.

## Comparison on the same original 49 test metros

| Model | Count MAE | RMSE | Rate MAE per 100,000 jobs | Log loss | Brier | Atlanta-focus MAE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original employment baseline | 4.016 | 5.961 | 0.321 | 0.08153 | 0.016624 | 4.051 |
| Original R1 | 3.564 | 4.697 | 0.297 | 0.08036 | 0.016546 | 3.812 |
| Expanded employment baseline | 4.169 | 6.231 | 0.323 | 0.08165 | 0.016638 | 4.149 |
| Expanded R1 | 2.879 | 3.975 | 0.272 | 0.07992 | 0.016521 | 2.873 |

All methods retain 498 companies and the same original test labels and folds.
Both logistic models use the same R1 42-input specification. Expansion adds comparison metros, not firms
or feature types. Hyperparameters use the same three C values and nested
whole-metro tuning. Employment baselines use the corresponding training metros.
All expanded outer folds and the final model select C=0.01.

The rate-MAE point improvement is 8.6%, but its paired
interval (-0.063 to 0.011) includes zero. Log loss
also improves modestly; the Brier difference has an interval including zero.
The fixed original Atlanta-focus weights give MAE 3.812 versus
2.873, a 24.6% reduction.

The expanded model's pooled 99-metro MAE is 1.826, and added-metro MAE is 0.793.
Those easier populations are explicitly separate from the primary comparison;
neither supplies the headline improvement. Added metros include 31 true zero-HQ
metros. The original size bands all improve in point count MAE, with the largest
reduction among the 14 original metros above 1.5 million private jobs. The small
original-metro band contains only three observations.

## Stage 1: size-adjusted reporting for unchanged R1

The five original outer fits reproduce the saved R1 company probabilities to
within 1e-10. Original prediction accuracy remains unchanged. Reporting counts
per 100,000 2024 private jobs changes units, not the logistic target or fit.

Atlanta's 15 observed selected HQs equal **0.593 per 100,000 private jobs**.
Original R1 predicts 9.173 HQs, or **0.362 per 100,000**, for a residual of
**+0.230 per 100,000**. The employment baseline predicts 0.568 per 100,000.
These denominators use the inherited private-employment exposure; they are not
Artem's 2022 workforce or documented-regional-HQ numerator.

## Stage 1: held-out permutation diagnostics for original R1

| Factor or joint block | Increase in held-out count MAE | Descriptive 95% interval |
| --- | ---: | --- |
| GROUP_regional_scale | 2.580 | 1.299 to 4.169 |
| log_msa_gdp | 0.688 | 0.004 to 1.614 |
| log_msa_population | 0.646 | 0.007 to 1.503 |
| transit_commute_share_2024 | 0.591 | -0.072 to 1.685 |
| GROUP_occupations | 0.553 | -0.147 to 1.372 |
| log_msa_private_employment | 0.543 | -0.056 to 1.300 |
| GROUP_industry_structure | 0.531 | 0.072 to 1.024 |
| cbp_management_employment_share_2023 | 0.468 | 0.167 to 0.803 |
| log_msa_private_average_pay | 0.378 | 0.052 to 0.800 |

Regional scale is the strongest combined predictive block. Management-sector
employment share has a positive incremental signal in this fitted benchmark.
The entry/exit-rate block has no positive mean incremental count signal in this
diagnostic, even though the earlier three-feature bundle improved prediction.
This does not establish that those rates should be removed: correlated inputs,
the fitting objective and the diagnostic perturbations can affect importance.

Diagnostics cover 38 original input factors and five joint groups, using 30
permutations per fold. Derived interactions are recalculated, not independently
shuffled. Regional values move between held-out metros as whole blocks; company
values move between companies consistently across metros. No model is refitted
after a shuffle. Negative importance remains visible. Joint groups overlap with
individual factors, so their numbers must not be added or normalized as causal
policy weights. The intervals resample metros after averaging permutations;
Monte Carlo standard deviations are retained separately.

These diagnostics explain **original R1**. They are not automatically the factor
ranking of the newly selected expanded fit. No feature deletion or incentive
weighting follows this analysis.

## Stage 2: expanded geography and Atlanta assessment

The public roster contains all 50 original metros plus 50 added metros. The same
498 eligible firms contribute 462 selected HQ positives in the enlarged frame,
versus 435 in the original frame. Added metros supply 27 positives. Companies
whose HQ remains outside the enlarged frame remain valid all-zero rows.

All 1,700 original regional predictor cells reproduce from official sources
within declared rounding tolerance. Original values, labels and folds are
preserved in the training tables. Consequently, no additional source-refresh
control is needed or fitted. The 100 county-membership checks pass; BEA's seven
Virginia combined county/city GDP areas are counted once with all constituent
counties inside the corresponding metro. Six regional cells remain explicitly
missing, including historical Connecticut county-growth gaps and suppressed
occupation values. Imputation remains fitted only within training folds.

The final expanded model predicts **10.96 Atlanta HQs**
against 15 observed: a **+4.04** residual. Its expected rate
is **0.433** per 100,000 jobs, compared with
0.593 observed. Its heuristic 90% error band is
**3.32 to 18.60** HQs, containing 15.
This provides no overall Atlanta HQ-deficit finding. A positive residual is not
proof of exceptional policy performance. The band uses original-49 outer errors
and is not a confidence interval for expected HQs or a formal coverage guarantee.

## Reproduction and limits

Five original replay fits and 6 expanded outer/final
fits are retained, with 75 inner candidate fits for the expanded procedure.
Expanded training/reporting took 13.5
seconds; original replay/permutation diagnostics took
60.3 seconds, excluding collection and
preparation. Numerical computation uses one thread and the original pinned
packages. Source-study fingerprints remain unchanged.

This is a retrospective spatial benchmark of selected headquarters stock.
It does not observe attraction, retention decisions, ordinary offices, jobs at
named sites, or incentive effects. Reference years, release dates and revisions
remain distinct. See [README.md](README.md), [PROCESS.md](PROCESS.md),
[SOURCES.md](SOURCES.md), the complete [metrics](reports/model_comparison.csv),
[paired comparisons](reports/paired_comparisons.csv),
[importance diagnostics](reports/permutation_importance.csv), and
[validation checks](reports/validation_checks.csv).

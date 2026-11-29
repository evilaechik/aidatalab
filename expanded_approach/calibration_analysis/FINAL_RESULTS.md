# Calibration and repeated-validation results

Completed November 28, 2026. **1470 verification checks pass.**

## Decision

Retain **FULL_RAW**, the current uncalibrated expanded R1, as the
main development benchmark under the predeclared practical adoption rules.
Removing the two entry/exit-rate inputs produces the best raw point estimate,
but its gain is smaller than the frozen 0.05-HQ-per-metro practical threshold.
It is a credible lean alternative, not a substantial accuracy upgrade. Neither
calibration procedure earns adoption; removing management-sector share hurts.

The three feature families, two calibration adjustments, six whole-metro
partitions and regional stress test were fixed before fitting. No outcome,
company roster, original economic input or upstream model/report was changed.
The recommendation and final settings were frozen before Atlanta predictions.

## Repeated validation on the same original 49 metros

The six partitions comprise the supplied layout plus five new seeded layouts.
The table averages each metro's losses across these fitted procedures. It does
not score an ensemble of their averaged predictions or count repeated metros as
independent observations. Lower error is better; positive changes are worse.

| Procedure | Mean count MAE | Split range | Change vs full | Descriptive 95% interval | Partitions improved |
| --- | ---: | --- | ---: | --- | ---: |
| Current expanded R1 | 3.072 | 2.785-3.469 | reference | - | - |
| Remove entry/exit rates | 3.028 | 2.726-3.370 | -0.044 | -0.078 to -0.017 | 5/6 |
| Remove management-sector share | 3.459 | 3.035-3.686 | +0.387 | +0.135 to +0.666 | 0/6 |
| Full R1 + sigmoid calibration | 3.169 | 2.809-3.547 | +0.097 | -0.049 to +0.286 | 1/6 |
| Full R1 + size-aware calibration | 3.423 | 3.020-3.772 | +0.351 | -0.097 to +1.016 | 0/6 |

Expanded R1's mean MAE is **3.072** versus **3.551** for original
50-metro R1: **13.5% lower**, with improvement in all six
partitions. The paired difference is -0.479, with a
descriptive interval of -0.871 to -0.119.
The previous 19.2% improvement describes the supplied layout; the repeated mean
provides a more conservative summary. Original-49 RMSE is 4.732;
fixed Atlanta-focus MAE is 3.113, versus 3.796 for old R1.

These intervals bootstrap the 49 repeat-mean paired losses. Refitting occurs
across partitions, but the intervals do not capture full selection uncertainty,
source errors or spatial dependence. Repeated layouts reuse the same economies
and are not an independent confirmation cohort.

## Calibration: better totals did not mean better predictions

The following totals are averages across the six held-out prediction layouts,
not the earlier single supplied-layout totals:

| Version | Original metros: observed / expected | Added metros: observed / expected | All: observed / expected |
| --- | --- | --- | --- |
| Current expanded R1 | 420 / 370.8 | 27 / 51.3 | 447 / 422.1 |
| Full R1 + sigmoid calibration | 420 / 400.1 | 27 / 51.2 | 447 / 451.2 |
| Full R1 + size-aware calibration | 420 / 407.2 | 27 / 45.9 | 447 / 453.1 |

Both corrections move total predicted counts closer to observed counts. The
size-aware adjustment reduces some of the original/added imbalance. Nevertheless,
original-49 count MAE increases from 3.072 to
3.169 for sigmoid and
3.423 for size-aware calibration. Original-49 log loss
also moves from 0.080712 to
0.080728 and
0.080985, respectively. All-99 log loss and Brier
scores also worsen in point estimates. Neither correction demonstrates a
transferable prediction improvement; their count-error intervals include zero.

Do not add an adjustment just to force a pooled total to match. Preserve the
conditional-bias flags: added metros remain overpredicted on average, and
original metros remain underpredicted. A residual is a conditional benchmark
difference, not evidence of missing recruitable firms or policy performance.

Calibration uses only inner held-out predictions from the outer training
metros, after base-C selection. Standardization and calibration parameters never
see outer test labels. The size-aware model uses only base logit probability
and log private employment; cohort/metro IDs never enter. Diagnostic bins use
outer outcomes only for evaluation and are never fitted back to predictions.

## Feature-removal tests

**Remove entry/exit rates:** MAE falls by 0.044
HQs per metro (1.4%). The paired
interval is -0.078 to -0.017, with five of
six partitions improving. Log loss improves slightly, and regional stress MAE
is 3.263 versus 3.397.
It passes every adoption gate except the prespecified minimum practical gain.
Retain it as a documented 40-input alternative if parsimony is valuable; do not
claim the full model decisively outperforms it or move the threshold after results.

**Remove management-sector share:** MAE increases by
0.387 (12.6%),
with a paired interval of 0.135 to 0.666.
All six partitions worsen. Retain this input for descriptive HQ-stock prediction.
Its value can reflect historical corporate concentration; it remains a context
measure, not an independent causal incentive lever.

The four calibrated/ablated combinations are also reported in the CSV tables.
None qualifies for the preferred-development recommendation. All base models
are independently retuned inside the same splits; feature removal is not
implemented by zeroing a coefficient or reusing a fitted full model.

## Geographic stress and Atlanta stability

The regional test holds out all Northeast, Midwest, South or West metros,
assigning cross-region metros by their first named state. Current expanded R1
has original-49 stress MAE **3.397**, versus
**3.544** for original R1. This is a demanding,
separate transfer check, not a seventh random repeat or a temporal forecast.

Final current R1 still expects **10.96 Atlanta HQs** versus 15
observed, a residual of **+4.04**. Its 30 ordinary outer refits
give expectations from **9.27 to 12.51**.
That range describes fit sensitivity, not a confidence or prediction interval.
The no-rates final fit expects 10.93; removing
management expects 10.80. These changes do
not create an overall Atlanta HQ-shortfall finding. A positive residual does not
establish exceptional policy performance, particularly with conditional bias.

## Recommended next steps

1. Freeze current expanded R1 as the main reference, with the 40-input no-rates
   fit retained as a transparent, nearly equivalent simplification alternative.
2. Keep raw probabilities. Publish count, size-adjusted error and cohort/size
   calibration diagnostics together; avoid treating pooled count alignment as
   sufficient probability validation.
3. Before targeting industries, validate sector-level errors and gap stability.
   This follow-up provides sector calibration totals, not a validated industry
   opportunity ranking. Review influential HQ-role/classification ambiguities
   before external policy claims.
4. Build feasibility weights around named interventions and documented authority,
   mechanism, delivery cost/time and evidence. Predictive importance is research
   context, not an estimate of an incentive's impact. Program/project evidence
   remains necessary for causal effectiveness claims.

No broader model search is justified by these tests. A later untouched period
or genuinely independent cohort would strengthen confirmation. Existing HQ
presence is not attraction/retention activity, and a metro result does not
measure City of Atlanta program performance.

## Artifacts and verification

The run used 34 outer splits, 136 retained outer base fits and three final base
fits, with cached inner preprocessing, the same small C grid and one numerical
CPU thread. Fitting/report preparation took 249.9 seconds.
The wide compressed prediction table has 345,114 company-metro-partition rows;
predictions for original-only references are explicitly missing in added metros.

Verification reloads all outer/final models, independently recalculates scores,
reconstructs an outer training OOF calibration fixture, reproduces all final
calibrators, checks metro-level separation and confirms upstream fingerprints.
See [METHODS.md](METHODS.md), [repeated metrics](reports/repeated_comparison.csv),
[paired comparisons](reports/paired_comparisons.csv),
[calibration bins](reports/calibration_bins.csv),
[adoption gates](reports/recommendation_gates.csv), and
[all validation checks](reports/validation_checks.csv).

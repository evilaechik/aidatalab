# Calibration and repeated-validation protocol

Frozen November 28, 2026, before this follow-up's fitting and comparisons.

## Scope and fixed inputs

Retain the existing 100-metro, 498-company, 2025 publisher-selected HQ outcome.
The 99 non-Atlanta metros have 447 positives: 420 in the original 49 and 27 in
the added 50. No collection, label revision, office outcome, new industry
interaction or incentive weight is introduced. Prior source files, models and
reports remain unchanged. All new artifacts stay in calibration_analysis.

## Validation populations

Use the existing supplied five folds as an anchor and five additional seeded
five-fold partitions (seeds 20261129 through 20261133). Balance the original
and added metros across folds using IDs and seed only, never HQ labels.
Original-50 and expanded models share the same original test metros in every
partition. All rows from a metro stay together. Atlanta is always excluded.

A separate four-fold stress test holds out Census regions. Assign multi-state
metros by their first named/principal state and document that convention.
Within an outer training population, inner tuning likewise holds out whole
remaining regional blocks. This is a more demanding geographic-transfer test,
not an interchangeable additional random repeat or independent time test.

## Feature families and calibration

Fit only these three expanded logistic specifications:

- FULL: the current 42 inputs.
- NO_RATES: remove the two BDS establishment entry/exit rates; 40 inputs.
- NO_MANAGEMENT: remove CBP management-sector employment share; 41 inputs.

Keep the original-50 full logistic and training-population employment baselines
as references. Every logistic model retains the original preprocessing,
natural prevalence and C grid {0.01, 0.1, 1}. Choose C by inner whole-metro
count MAE, then RMSE, then original candidate order.

For each expanded family, evaluate three probability versions:

- RAW: unchanged base probabilities.
- SIGMOID: logistic recalibration on standardized logit(base probability).
- SIZE: logistic recalibration on standardized logit(base probability) and
  log 2024 private employment. Size is an allowed economic input; collection
  cohort, metro IDs and HQ counts are never calibration predictors.

After choosing C inside the outer training population, fit recalibrators on
that candidate's inner out-of-fold probabilities, not in-sample predictions.
The scaler and recalibrator see only outer training rows. The sigmoid models
use fixed C=1e6, no class weights, lbfgs, max_iter=1500 and tol=1e-8. Choosing
base C and fitting calibration reuse outer training data; no outer test label
enters either operation. All nine prespecified expanded combinations are shown.
Combinations do not constitute additional evidence independent of their parts.

## Scoring and recommendation rule

Primary performance is equal-metro absolute HQ-count error on the original 49.
Report added-50 and all-99 results separately. Also report RMSE, Poisson
deviance, log loss, Brier, rate error, fixed original Atlanta-focus weights,
cohort/size/sector calibration totals and fixed probability bins.

For repeated validation, average each metro's losses across the six partitions
first. Do not average predictions before scoring and call that single-model
performance. Paired 2,000-draw whole-metro bootstrap intervals resample those
repeat-mean losses; repeat ranges separately describe refitting/split variation.
Repeated appearances of the same metro are not independent observations.

A new expanded candidate earns a preferred-development recommendation only if:

1. Original-49 mean MAE improves by at least 0.05 HQs versus FULL_RAW;
2. The descriptive paired 95% MAE interval is wholly below zero;
3. It improves MAE in at least four of the six partitions;
4. Mean original-49 log loss does not increase; and
5. Its original-49 regional stress MAE is no more than 10% above FULL_RAW.

Otherwise retain FULL_RAW. Among qualifying candidates choose lower mean MAE,
then log loss, fewer base inputs, then RAW/SIGMOID/SIZE order. These are practical
development gates, not multiplicity-adjusted hypothesis tests or independent
confirmation. Report calibration bias even when it does not change selection.

Freeze the family/version verdict and final development settings before
predicting Atlanta. Fit final recalibrators using whole-metro cross-fitted
probabilities from the 99 development metros. Report Atlanta expectations and
their repeated-fit variation; do not select the method using Atlanta's known
15 HQs. The main benchmark is not overwritten.

## Acceptance and limits

Record input/code hashes, row/fold audits, inner candidate scores, calibrator
parameters, outer bundles, wide compressed company predictions and flat metro
losses. Verify source preservation, exact label/roster preservation, disjoint
outer/inner metros, all candidate predictions, independent score reconstruction,
calibration fitted only to training OOF rows and final model reloads.

These tests follow earlier inspected results. They assess development stability
and calibration of HQ stock, not future attraction/retention or incentive impact.
Intervals omit source errors, spatial dependence and full selection uncertainty.

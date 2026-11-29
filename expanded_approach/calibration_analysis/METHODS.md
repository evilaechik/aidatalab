# Methods and reproduction

## Commands

From the repository root, using the existing pinned Python 3.12 runtime:

```sh
sh expanded_approach/calibration_analysis/run.sh run
sh expanded_approach/calibration_analysis/run.sh verify
sh expanded_approach/calibration_analysis/run.sh report
```

The launcher delegates to the parent runtime/thread configuration. No package
installation, new data collection or upstream source change is required. For a
portable environment use the parent's requirements.txt and invoke the scripts
directly. A deliberate rerun overwrites only this folder's generated outputs;
preserve the completed folder before changing experimental choices.

## Inputs and outcome

The analytical matrix comes from ../tables/expanded_company_metro.csv; original
R1 data come from study_1/feature_refinement. The original comparison preserves
the inherited row order and predictor values. All 498 company identities,
selected 2025 HQ labels and exclusions remain fixed. Development comprises
99 metros, 49,302 pairs and 447 positives; Atlanta's 498 rows remain assessment
only. IDs, collection cohort and known HQ locations never enter an estimator.

Metadata and hashes are copied into this folder, rather than duplicating the
parent's large source matrix. The source snapshot covers prior delivered files
and directly used source helpers. All existing artifacts are checked unchanged.

## Repeated and geographic partitions

The supplied five-fold layout is retained as an anchor. Five additional seeded
partitions balance the original and added metros across five folds using IDs
only. The integer seeds 20261129-20261133 are identifiers, not calendar dates.
All company rows from a metro stay in one fold. Both training populations use
the identical original test metros within each partition.

The region-block test holds out Northeast, Midwest, South and West. State
membership follows the [Census region definitions](https://www.census.gov/programs-surveys/economic-census/guidance-geographies/levels.html).
Cross-region metros are assigned by their first named state, a documented
stress-test convention rather than a claim that their entire MSA lies in that
region. No county is removed or reassigned in the predictor data. Inner tuning
in the blocked test holds out remaining whole regions.

## Fitting and calibration

Three expanded base families are fitted independently: all 42 current inputs,
40 inputs without the two BDS entry/exit rates, and 41 inputs without CBP
management-sector employment share. Only those named inputs are removed.
The original-50 full model and employment baselines supply reference procedures.

Each outer fit caches training-only imputation/encoding/scaling for its inner
folds. The inherited logistic estimator and C grid {0.01,0.1,1} are unchanged.
Candidates are selected by equal-metro inner count MAE, RMSE, then candidate
order. The selected candidate's inner OOF probabilities are retained for
calibration, and the base pipeline is fitted to the full outer training set.

Sigmoid recalibration uses standardized logit(base probability). Size-aware
recalibration adds log 2024 private employment. Both are logistic models with
fixed C=1e6, natural prevalence and no class balancing. Scalers and recalibrators
are fitted only to the selected inner OOF predictions and outer training labels.
Recalibration never uses the base model's in-sample predictions or any outer test
label. Base-C selection and calibration share outer training data; the untouched
outer test evaluates that complete procedure.

The size-aware adjustment is a conditional prediction correction, not an
incentive feasibility weight or a different outcome. It uses an existing allowed
economic predictor, never cohort membership or location IDs. Numerical logit
conversion clips input probabilities to [1e-12,1-1e-12]; the saved final
probabilities remain finite and strictly inside (0,1).

All three raw and six calibrated expanded combinations are reported, including
unfavorable results. This is a bounded development comparison following earlier
inspected diagnostics, not an analyst-blind confirmatory experiment.

## Metrics, calibration and uncertainty

Sum probabilities across 498 companies before scoring each metro's HQ count.
Primary comparison uses the same original 49 metros. Added metros and pooled
populations are separate. Report MAE, RMSE, Poisson deviance, company log loss,
Brier score, rate MAE and fixed original Atlanta-focus evaluation weights.
Those focus weights do not become training weights or select hyperparameters.

Compute losses per metro and partition first. Repeated means average losses
across six partitions, not predictions; scoring averaged predictions would
instead describe an ensemble. Paired intervals resample the 49 repeat-mean
metro losses 2,000 times. Split ranges expose refitting variation, but the
bootstrap still omits full selection/source uncertainty and spatial dependence.
It does not turn repeated appearances of one metro into independent economies.

Fixed risk bins and cohort/size/sector totals are diagnostic summaries of outer
predictions. Display totals averaged across partitions retain the single-roster
observed count. The additional pooled bin display explicitly flags repeated
observations; its row count is not an independent sample size. No diagnostic
bin or observed cohort total is fed back into a correction.

## Recommendation and Atlanta

The frozen protocol requires at least 0.05 lower mean original-49 count MAE,
a wholly negative descriptive paired interval, improvement in at least four
partitions, no increase in original-49 log loss, and at most 10% degradation in
regional stress MAE. These are practical development criteria, not a universal
scientific threshold or multiplicity-adjusted significance test.

The recommendation is frozen before final fitting/Atlanta assessment. Final
calibrators use whole-metro cross-fitted predictions from all 99 development
metros at the selected C. Final candidate fits and all outer bundles are saved.
The known Atlanta outcome is used only for assessment, never selection. Outer
refit prediction ranges describe fit sensitivity and are not confidence or
prediction intervals. The parent benchmark is not overwritten.

## Verification and sources

The verifier reconstructs metrics from the wide compressed company predictions,
checks all group splits and source hashes, reloads every outer/final pipeline,
independently reproduces one outer OOF calibration fixture and all final
calibrator fits, and verifies calibration-bin counts and freeze timestamps.

- [Scikit-learn probability calibration](https://scikit-learn.org/stable/modules/calibration.html): calibration data must be separated from fitting data; small-sample and imbalance limitations remain relevant.
- [Scikit-learn grouped validation](https://scikit-learn.org/stable/modules/cross_validation.html): groups remain whole and held-out groups do not enter training.
- [Parent source guide](../SOURCES.md): predictor definitions, source years/vintages, geography and missingness.
- [Frozen protocol](PROTOCOL.md): exact comparisons and acceptance criteria.

This work evaluates retrospective HQ-stock benchmarking. It does not measure
future attraction, retention, ordinary offices, named-site jobs or causal
incentive effects. Sector totals are not validated sector-opportunity rankings.

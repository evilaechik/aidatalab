# Expanded R1 benchmark protocol

Frozen November 28, 2026, before the new fits and diagnostic results.

The outcome remains one publisher-selected 2025 headquarters point for each
of the existing 498 eligible Fortune companies. Atlanta remains assessment
only. No office outcomes, broader corporate footprint, incentive weights,
new interactions, class balancing, or model-family search are introduced.

## Stage 1: inspect the unchanged benchmark

Replay the five original outer logistic fits using their frozen selected C
values, exact original row order, 42 inputs, preprocessing and package versions.
Require their predictions to reproduce the saved R1 out-of-fold probabilities.
Retain original employment-baseline predictions. Report counts and observed,
expected and residual HQs per 100,000 2024 private jobs. Rate reporting does
not change fitting or the primary equal-metro count-MAE objective.

Permutation diagnostics use those outer models on their held-out metros only,
30 seeded permutations per factor/group. Regional values move as complete
metro blocks across all 498 company rows. Company values move as complete
company blocks across metros. Recalculate the four preset interactions whenever
their inputs change; never shuffle derived interactions independently. Inspect
34 regional and four company fields, plus prespecified joint groups (regional
scale, occupations, industry structure, business dynamics and company scale).
Joint groups keep their internal row relationships. All values, including
negative importance, remain visible. No feature selection follows this analysis.
Report count MAE, rate MAE, log loss and Brier changes. Whole-metro bootstrap
intervals on repeat-averaged error changes are descriptive fixed-model intervals;
Monte Carlo standard deviations are not statistical confidence intervals.

## Stage 2: expand geography without changing the question

Use Artem's top-100-by-2023-establishments roster, which contains the existing
50 metros. Preserve the existing company identities, exclusions, selected HQ
CBSA assignments, original 50-metro predictor values and original folds.
Collect the same 34 R1 regional predictors for the additional metros using the
same periods, units and source definitions. Preserve suppressed/missing cells.
Audit freshly extracted overlap values against the original 50; disclose source
vintage or extraction differences rather than silently replacing old values.
If necessary, add a harmonized 50-metro control to distinguish input-refresh
effects from geography effects. Do not use Artem's 2022 factors as substitutes.

Assign added metros to five folds by deterministic CBSA hash, balanced without
HQ labels. In each outer fold, exclude all metros assigned to that fold; Atlanta
is always excluded. Tune C in {0.01, 0.1, 1} within the remaining whole-metro
folds, retaining training-only preprocessing and natural prevalence. Compare
expanded R1 with original R1 on the identical 49 original test metros. Added
test metros are reported separately, never pooled to manufacture improvement.
Retain employment baselines fitted on the corresponding training populations.

Primary geography verdict: paired equal-metro count MAE on the original 49,
with RMSE, probability scores, size-adjusted errors, fixed original Atlanta-focus
weights, size bands, and 2,000 whole-metro paired bootstrap draws as diagnostics.
Freeze that verdict and final C before assessing Atlanta. Its previously known
outcome prevents an analyst-blind claim. More metros do not establish causal
effects, and the original/expanded runs are related development experiments.

## Reproducibility

All new files stay in expanded_approach. Source-study inputs are read-only and
hash checked. Source routes, periods, geography decisions, schemas, missingness,
tuning, splits, model artifacts and validation results accompany the tables.
Only the logistic model and employment baseline are fitted. Use the existing
pinned Python 3.12 training packages, one numerical CPU thread, cached public
downloads, and shared original fitting functions.

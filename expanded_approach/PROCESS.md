# Process and reproduction

## Environment and commands

Run from the repository root:

```sh
sh expanded_approach/run.sh diagnostics
sh expanded_approach/run.sh prepare
sh expanded_approach/run.sh train
sh expanded_approach/run.sh verify
sh expanded_approach/run.sh report
```

The first stage precedes new-geography fitting. Preparation downloads only
missing public payloads and otherwise runs offline. Diagnostics/training
overwrite only this folder's generated outputs; verification reads saved
models without refitting and rewrites its own check reports. Preserve this
completed folder before deliberately making a new experimental version.

The launcher uses the existing Python 3.12 runtime and Study 1's pinned local
packages. It also points the macOS OpenMP loader to the existing sklearn library,
because the inherited shared fitting helper imports XGBoost even though this
experiment does not fit trees. For portable use, install requirements.txt in an
isolated Python 3.12 environment and invoke the scripts directly. No dependency
installation, source-study code change or global system change was needed here.

## Data construction

1. Read Artem's 100-MSA roster. Preserve all original 50 CBSA codes and original
   folds. Assign the added 50 to balanced folds by a seeded CBSA hash, without HQ
   labels. Atlanta is always assessment-only.
2. Compare July 2023 physical county membership with the official CBP reference
   for every metro. Preserve program-native qualifications rather than claim
   that matching a CBSA code independently re-geocodes each source.
3. Extract the same 34 R1 regional features from official public bulk files.
   Q4 growth uses the average of all three months and fixed counties. Require
   complete county totals; retain suppressed or missing cells as nulls.
4. Handle BEA's Virginia combined county/city GDP areas as whole units. Never
   allocate their GDP across constituent cities or count it multiple times.
5. Audit 50 x 34 original cells against fresh extraction. All match within
   rtol=1e-8, atol=1e-10. Keep inherited values in the original metros to avoid
   floating-point and source-refresh changes. Refresh-control fits are skipped.
6. Reuse the same 498 eligible company identities and four primary traits. Join
   each company to each metro, derive its selected-HQ label from the existing
   reported CBSA, and recalculate the four existing interactions. Preserve the
   original excluded firms and outside-frame zero treatment.

The result is 100 metro profiles and 49,800 company-metro rows. Only the 42
allowed input columns reach the estimator. HQ location and source metadata
remain available for audit but are prohibited predictors. Source hashes are in
config/source_registry.csv; feature definitions and per-cell lineage are in
tables/regional_feature_dictionary.csv and tables/regional_feature_lineage.csv.

## Size-adjusted reporting

Sum 498 probabilities into an expected metro HQ count first. Then divide both
observed and predicted counts by the same 2024 private-employment exposure and
multiply by 100,000. Rate residuals and errors follow from those same counts.
This changes reporting units, not the binary target, probability prevalence,
training weights or model objective. Do not put a workforce-divided binary
target into logistic regression.

## Held-out permutation diagnostic

Replay each original outer fit at its recorded C and require reproduction of
the saved R1 probabilities. For each held-out fold, repeat 30 seeded shuffles
of each of 34 regional and four company factors, plus five joint groups. Move
regional values between unique metros and company values between unique firms;
broadcast the shuffled entity values across their repeated rows. Preserve all
columns within a joint group under the same mapping. Recompute interactions.

Keep the fitted estimator unchanged. Compare per-metro absolute count error,
rate error, company log loss and Brier score before/after each shuffle. Average
within metro over repeats and use 2,000 whole-metro bootstrap draws for descriptive
fixed-model intervals. Standard deviations across random shuffles describe
Monte Carlo variation only. Negative importance remains in the outputs.

These are diagnostic permutations, not treatment assignments. Correlated
features can substitute for each other; isolated shuffles can create unusual
combinations. Joint groups help inspect that sensitivity but do not eliminate
it. The overlapping importances cannot be added to derive policy effects.

## Expanded-geography experiment

Retain logistic regression, its 42 input columns, natural prevalence, original
preprocessing and C grid {0.01, 0.1, 1}. Reuse the original fitting functions.
For each outer fold, exclude every original and added metro assigned to that
fold. Fit preprocessing and tune C only in the remaining whole-metro inner
folds. Each training population supplies its own employment baseline.

Report original-49 errors as the primary comparison, added-50 errors separately,
and pooled-99 errors as a diagnostic. Inner tuning uses equal-metro MAE across
the available training population, so expansion also expands its tuning
population. Reuse identical, previously frozen Atlanta-focus validation weights
for the original metros; they do not become training weights.

The recommendation rule was recorded before expanded fitting: recommend
expansion only if original-49 count MAE is lower and its paired descriptive 95%
bootstrap interval is wholly negative. Freeze the verdict and final settings
before predicting Atlanta. The previously known Atlanta count prevents an
analyst-blind claim. No new feature search, history window, model family,
incentive weighting or corporate-footprint outcome was introduced.

## Verification and limitations

verify.py checks source hashes, original feature/label preservation, roster and
join cardinalities, genuine zeros, missingness, source geography, held-out
separation, model reloads, probability/count reconciliation, independent metric
recalculation, a permutation fixture and pre-assessment selection timestamps.
Detailed checks and summary are under reports/validation_checks.csv and
reports/validation.json. Passing checks establishes computational consistency,
not causal identification or independent confirmation.

The bootstrap retains fitted predictions and does not include refitting/tuning,
selection uncertainty, spatial dependence or source errors. The Atlanta band is
heuristic, calculated from original-49 absolute outer errors. This retrospective
benchmark concerns 2025 publisher-selected HQ stock with later-release economic
inputs; it does not test future moves, all offices, retention events or incentives.

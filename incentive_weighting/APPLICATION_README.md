# Implemented incentive direction assessment

28 November 2026. Start with [DIRECTION_RECOMMENDATIONS.md](DIRECTION_RECOMMENDATIONS.md) or the [filterable review table](reports/incentive_direction_recommendations.html). The earlier README and research handoffs are preserved historical inputs; this addendum records the authorized implementation.

The deliverable contains 23 program-to-factor pathways: 19 local/scoped cases and four external references. It includes exact factor definitions, predictive signal/intervals, attainable-change low/base/high fields, evidence quality/alignment, all eight review dimensions, eligibility, full-cost requirements, horizon, recommendation conditions and ranking stability. Unknown values are explicit. No empirical numerical local feasibility effect met the admission rule. One numerical government-assumption planning scenario and two separate capacity illustrations are labeled accordingly. There is no supported cross-program numerical ranking yet, and no spending allocation.

## Five-step status

| Step | Work performed | Remaining evidentiary limit |
| --- | --- | --- |
| 1. Define comparison | Dated protocol fixes outcome/context, scopes, planning conventions and gates. | Actual project addresses, appropriations and agency commitments are not supplied. |
| 2. Populate evidence | Sixteen newly inspected primary-source records are registered; 16 structured extraction records distinguish rules, forecasts, scenarios and external studies. | Mature local cohorts, counterfactuals and complete public costs were not available from the bounded public review. No independent second reviewer is claimed. |
| 3. Translate effects | Original/log/SD conversion, discrete job-credit dose, full-liability cost scenarios and source-consistent occupational capacity illustrations implemented. | Empirical local low/base/high net effects remain unknown. Capacity is not converted into an empirical weight. |
| 4. Assess signal/dependence | 34 saved FULL outer fits replayed; 38 factors + ten non-overlapping domains, 30 shuffles per fold, six partitions plus regional stress. Correlations use 99 unique metros. | Diagnostics remain associational and post-selection; group signal does not identify a member intervention. |
| 5. Publish and assess stability | Detailed CSV and filterable HTML, evidence/coverage tables and 243 explicit scenario-grid cases. | Only one compatible quantified planning scenario exists, so rank ranges/top-three frequencies are not identifiable and are left blank. |

## File roles

| File | Role |
| --- | --- |
| [APPLICATION_PROTOCOL.md](APPLICATION_PROTOCOL.md) | Frozen assessment/evidence rules before new diagnostics and combined scores |
| [APPLICATION_EVIDENCE.md](APPLICATION_EVIDENCE.md) | Search scope, new findings, access limitations and numerical assumptions |
| [config/pathways.json](config/pathways.json) | Curated pathway definitions, eight dimensions, eligibility, costs and scenario assumptions |
| [sources/application_evidence.json](sources/application_evidence.json) | Curated primary-source findings and extraction records |
| [tables/incentive_direction_recommendations.csv](tables/incentive_direction_recommendations.csv) | Complete detailed deliverable; one row per scoped program-to-factor pathway |
| [reports/incentive_direction_recommendations.html](reports/incentive_direction_recommendations.html) | Search/filter view of the same table with expandable details and source anchors |
| [tables/application_evidence_records.csv](tables/application_evidence_records.csv) | Populated extraction records; original blank templates untouched |
| [sources/application_sources.csv](sources/application_sources.csv) | New and inherited source registry with URLs, locators, limits and review dates |
| [tables/application_factor_coverage.csv](tables/application_factor_coverage.csv) | All 42 inputs accounted for; unlinked context and interactions retained |
| [tables/application_domains.csv](tables/application_domains.csv) | Ten non-overlapping source groups |
| [tables/reference_scales.csv](tables/reference_scales.csv) | Observed unique-metro reference scales and frozen Atlanta benchmark values |
| [tables/application_data_dictionary.csv](tables/application_data_dictionary.csv) | Deliverable column and missing-value definitions |
| [reports/predictive_signals.csv](reports/predictive_signals.csv) | Factor/domain signal, intervals, partition signs and separate regional stress; original49/added50/all99 |
| [reports/signal_metro_changes.csv](reports/signal_metro_changes.csv) | Shuffle-averaged per-metro/partition losses sufficient to reconstruct summaries |
| [reports/signal_partition_summary.csv](reports/signal_partition_summary.csv) | Six separate partition means |
| [reports/signal_replay.csv](reports/signal_replay.csv) | Reproduction of saved probabilities in 34 outer fits |
| [reports/signal_mc_variation.csv](reports/signal_mc_variation.csv) | Monte Carlo variation, distinct from metro-bootstrap intervals |
| [reports/signal_first_shuffle.csv](reports/signal_first_shuffle.csv) | Small independent numerical verification fixture |
| [reports/regional_correlations.csv](reports/regional_correlations.csv) | Unique-metro Spearman correlations and observed pair counts |
| [reports/planning_scenarios.csv](reports/planning_scenarios.csv) | Explicit job-credit assumption grid; not empirical effects or ranking confidence |
| [reports/capacity_illustrations.csv](reports/capacity_illustrations.csv) | Announced technical opportunities translated only as conditional scale illustrations |
| [reports/application_evidence_gaps.csv](reports/application_evidence_gaps.csv) | Row-specific records needed for future empirical estimates; no external contacts made |
| [config/application_input_snapshot.csv](config/application_input_snapshot.csv) | Hashes of 244 pre-existing artifacts, never silently rebaselined |
| [reports/application_validation.json](reports/application_validation.json) | Independent computational/source checks and limitations |
| [reports/application_manifest.csv](reports/application_manifest.csv) | New application file hashes; excludes itself |

## Commands and update rules

From the repository root:

```sh
sh incentive_weighting/run.sh diagnostics
sh incentive_weighting/run.sh build
sh incentive_weighting/run.sh verify
```

The launcher reuses the existing pinned environment and one numerical thread. It installs nothing and creates no new models. The diagnostics stage takes about 12 minutes on the recorded machine; it rewrites only application diagnostic outputs. To rebuild summaries from retained metro losses without new permutations, use `sh incentive_weighting/run.sh diagnostics summarize`. `build` is offline and regenerates application evidence tables and reports from the two curated JSON inputs. `verify` reads the results, preserves all older fingerprints and rewrites only its application check reports/manifest.

Keep original research tables/templates and benchmark artifacts unchanged. Do not invoke `scripts/prepare_and_check.py` as an importer: it recreates headers-only templates. New evidence belongs in the application evidence JSON with sources, units, review-depth grade and limitations. Update pathway assumptions explicitly and rebuild; label a changed policy/evidence protocol as a new version rather than silently altering the frozen protocol. New empirical effects must satisfy the admission rule before replacing unknown values or government scenarios. Rerun diagnostics only for a deliberate diagnostic specification/source change.

The primary scored population is original49, but the permutation pool includes all metros in each held-out fold. This operational choice is recorded in the findings and differs from the older original49-only permutation pool. Do not claim old/new importance changes isolate a model improvement. Company-bundle count importance is mathematically invariant to roster permutation; machine-precision sign noise is excluded with a 1e-12 sign tolerance while raw values remain retained.

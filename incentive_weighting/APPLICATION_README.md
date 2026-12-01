# Application guide: version 2

30 November 2026. The current framework creates two review-ready tables from existing R1 diagnostics and documented qualitative program assessments. See [README](README.md), [results](DIRECTION_RECOMMENDATIONS.md), [source provenance](SCORING_SOURCES.md) and [consolidated study findings](../findings/results.md).

## Inputs and outputs

| Location | Role |
| --- | --- |
| config/scoring_rubric.json | Frozen criteria, anchors, equal base weights, four alternatives, gates and interpretation |
| config/program_profiles.json | Shared official-source program facts and base judgments |
| sources/scoring_sources.json | Standard source set, locators, scope and access limitations |
| tables/parameter_assessment.csv | Preserved 42-input context/control register; existing candidate programme links |
| reports/predictive_signals.csv; signal_partition_summary.csv | Existing raw factor/domain diagnostics; unchanged |
| tables/factor_predictive_strength.csv | Deliverable 1 data |
| tables/factor_practical_priorities.csv | Deliverable 2 data |
| tables/pathway_feasibility_scores.csv | All 100 candidates, including 33 failed gates and two non-R1 pathways |
| tables/scoring_dimension_audit.csv | Eight source-linked dimension judgments per candidate |
| reports/scoring_scenarios.csv; scoring_stability.csv | 240 scenario cases and factor ranking summaries |
| reports/scoring_summary.json | Totals, evidence/route coverage and input hashes |
| reports/application_validation.json; application_validation_checks.csv | Current numerical/source/link verification |
| reports/application_manifest.csv | Current application hashes, excluding the manifest itself and archive contents |
| config/scoring_input_snapshot.csv | Immutable benchmark and reused diagnostic inputs; checked on build/verify |
| archive/2026-11-28_application_v1.zip | Full prior application/findings with original paths and hash manifest |

## Reproduce

```sh
sh incentive_weighting/run.sh build
sh incentive_weighting/run.sh verify
```

The launcher uses the pinned Python runtime and existing local packages, creates no model and writes only in incentive_weighting and findings. Build regenerates both HTML/CSV deliverables and the quantitative recommendation summary. It uses the complete source-factor layer, not overlapping domain/member importance together. No new internet query or external contact occurs during reproduction.

`sh incentive_weighting/run.sh diagnostics` remains the deliberate reproduction command for the earlier 12-minute permutation study; it is unnecessary for this update. Preserve/version diagnostic inputs before deliberately rerunning. The old preparation generator is retired; its original is in the archive.

To update scoring, edit the shared profiles/rubric and source notes explicitly. Unknown base dimensions must not be omitted or renormalized. A changed rubric is a new analytical version, not a source fact correction. Run build and verify, then synchronize the narrative findings with the resulting tables. No independent second reviewer, agency certification or causal validation is claimed.

# Sector validation and HQ-role review

Start with [findings and next steps](FINAL_RESULTS.md). [Methods](METHODS.md) explain the calculations and limits; [classification review](CLASSIFICATION_REVIEW.md) explains the source decisions. The [protocol](PROTOCOL.md) includes the source-check amendment. The parent [research status](../RESEARCH_STATUS.md) is the current overview alongside the frozen earlier reports.

## Reproduce

From the repository root, using the existing pinned runtime:

```sh
sh expanded_approach/sector_validation/run.sh run
sh expanded_approach/sector_validation/run.sh review
sh expanded_approach/sector_validation/run.sh report
sh expanded_approach/sector_validation/run.sh verify
```

`run` recomputes diagnostics from retained probabilities/models and refits four sensitivity scenarios. It writes only within this study. `review` reproduces the manually reviewed primary-source evidence ledger, with URLs and locators for independent checking. It does not automatically re-fetch or reinterpret filings. `report` writes findings, rank stability and the new parent status addendum. `verify` independently reconciles aggregations and baselines, checks source hashes and exclusion of Atlanta, reloads all 24 scenario models and saved refit predictions, and writes the output manifest. Existing parent and calibration verifiers remain applicable.

The corrected full run took about 58 seconds on the pinned single-thread runtime. No new dependencies, corporate footprint labels or feasibility weights were introduced. The source snapshot must match on rerun; a changed upstream source requires an explicitly documented new study version rather than silently overwriting this one.

## Main tables

| File | Purpose |
| --- | --- |
| `reports/sector_validation_summary.csv` | All 21 sectors, original49 / added50 / all99, count and probability errors, baselines, intervals and regional stress |
| `reports/oof_sector_metro.csv` | Every held-out sector/metro result across seven partitions |
| `reports/repeat_mean_sector_metro.csv` | One repeat-mean loss per sector/metro for inference |
| `reports/atlanta_sector_assessment.csv` | Final gaps, refit ranges, empirical error envelopes and screening gates |
| `reports/atlanta_sector_refits.csv` | All 34 outer refits for FULL and NO_RATES |
| `reports/atlanta_gap_rank_stability.csv` | Ordinary-refit gap ranking stability by family |
| `reports/atlanta_company_contributions.csv` | All 498 final Atlanta contributions and publisher identity fields |
| `reports/atlanta_industry_descriptive.csv` | Descriptive detailed-industry totals, without industry validation claims |
| `reports/taxonomy_audit.csv` | All 500 firms compared to retained ranking sector and industry |
| `tables/hq_role_review.csv` | Dated primary-source evidence for 20 firms, including QVC entity correction |
| `tables/review_population.csv` | Explicit review scope for local firms, top predicted contributions and flagged cases |
| `tables/publisher_industry_conflicts.csv` | Ranking/map detailed-industry conflict, preserved separately |
| `tables/sensitivity_changes.csv` | Exact scenario input changes |
| `reports/sensitivity_*.csv` | Scenario metro scores, Atlanta counts, held-out predictions, tuning and inner split audits |
| `models/` | Five outer models and one final model for each scenario |
| `config/source_snapshot.csv` | SHA-256 of frozen source data, inherited code and model files |
| `reports/validation.json`, `validation_checks.csv`, `output_manifest.csv` | Check outcome, detailed checks and output hashes |

`archive/noop_guidewell/` retains the initial Financials-to-Financials no-op artifacts described in the protocol amendment. They are not substantive scenario results. The current scenario is `GUIDEWELL_HEALTH_SECTOR`.

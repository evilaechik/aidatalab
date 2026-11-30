# Deliverables

This folder holds the current review-ready outputs and will house future tables and charts. The study overview is in [process.md](../process.md); consolidated findings and interpretation are in [results.md](../results.md).

| ID | Deliverable | Format | Snapshot |
| --- | --- | --- | --- |
| 1 | [Evidence-informed incentive direction recommendations](deliverable_1_incentive_direction_recommendations.html) | Searchable/filterable HTML table with expandable details and source links | Assessment completed 28 November 2026; copied here 29 November 2026 |
| 1 | [Complete recommendation data](deliverable_1_incentive_direction_recommendations.csv) | CSV containing all detailed fields | Same assessment; byte-for-byte copy of the original CSV |
| 2 | [Poster conclusions](../POSTER_CONCLUSIONS.md) | Poster-ready interpretation and claim guardrails | Prepared 30 November 2026 from the current benchmark and incentive-screen outputs |
| 2 | `figures/` | Seven static Matplotlib PNG/SVG figures: validation, Atlanta benchmark, sector context, incentive status, U.S. prediction map, residual violin plot, and policy-evidence matrix | Rebuild with `python3 findings/scripts/make_poster_figures.py` |

Deliverable 1 contains 23 program-to-factor pathways: 13 conditional directions, four with insufficient evidence, two ineligible/unavailable cases and four external references. No pathway earns Supported direction under the frozen rules. One numerical net-effect planning scenario is labeled as assumption-based; empirical local feasibility weights and cross-program ranking stability remain unresolved. U/blank values retain unknown or not-applicable status as defined in the source dictionary.

## Sources and maintenance

The analytical originals remain in [incentive_weighting](../../incentive_weighting/APPLICATION_README.md): [source HTML](../../incentive_weighting/reports/incentive_direction_recommendations.html), [source CSV](../../incentive_weighting/tables/incentive_direction_recommendations.csv), [data dictionary](../../incentive_weighting/tables/application_data_dictionary.csv), [evidence records](../../incentive_weighting/tables/application_evidence_records.csv) and [source registry](../../incentive_weighting/sources/application_sources.csv). Scripts and supporting data are maintained there. The HTML copy changes its title/navigation to work from this folder; recommendation rows, values, filters and source anchors are preserved.

Use a clear deliverable number and descriptive filename for future outputs. Record the analytical date separately from the publication/copy date. When refreshing a deliverable after an analytical update, preserve the original methods, evidence labels and uncertainty in the exported version, and update this catalog. Add subsequent charts/tables here without duplicating training data or model artifacts.

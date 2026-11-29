"""Write human-readable findings, lineage and a hashed deliverable inventory."""
import csv
import json

import pandas as pd

from common import *


def feature_metadata():
    base = read(BASE/'tables/feature_dictionary.csv')
    extra = read(R1/'tables/refinement_feature_dictionary.csv')
    records = base.to_dict('records')
    for r in extra.to_dict('records'):
        records.append(dict(feature_name=r['feature_name'], definition=r['scope'], unit=r['unit'],
                            reference_period=r['reference_period'], source_program='CBP' if r['feature_name'].startswith('cbp') else 'BDS',
                            formula=('CBP NAICS 55 employment / CBP all-industry employment' if r['feature_name'].startswith('cbp') else
                                     'Published BDS all-industry '+r['metric_id']+' in percent units'), role='allowed_predictor'))
    dictionary = pd.DataFrame(records)
    assert set(dictionary.feature_name) == set(REGIONAL)
    save('regional_feature_dictionary', dictionary, 'tables')
    macro = read(ROOT/'tables/expanded_metro_inputs.csv')
    records = []
    for m in macro.itertuples():
        for f in dictionary.itertuples():
            if m.cohort == 'original':
                source = 'study_1/feature_refinement/tables/training_atlanta_2025.csv' if m.cbsa == ATL else 'study_1/feature_refinement/tables/training_development_2025.csv'
            elif f.feature_name.startswith('soc_'): source = 'expanded_approach/tables/oews_inputs_2024.csv; raw_inputs/oews_national_2024.zip'
            elif f.feature_name.startswith('cbp_'): source = 'expanded_approach/tables/cbp_sector_inputs_2023.csv'
            elif f.feature_name.startswith('bds_'): source = 'expanded_approach/tables/bds_inputs_2023.csv'
            elif 'gdp' in f.feature_name: source = 'expanded_approach/tables/gdp_county_inputs_2024.csv; reports/gdp_combination_audit.csv'
            elif 'population' in f.feature_name: source = 'expanded_approach/raw_inputs/population_2024.csv'
            elif 'growth_q4' in f.feature_name: source = 'expanded_approach/tables/qcew_fixed_county_inputs.csv'
            elif f.feature_name == 'regional_price_parity_2024': source = 'expanded_approach/raw_inputs/rpp.zip:MARPP_MSA_2008_2024.csv:LineCode=1'
            elif f.feature_name == 'bachelors_plus_share_2024': source = 'expanded_approach/raw_inputs/acs_b15003_2024.dat'
            elif f.feature_name == 'log_median_household_income': source = 'expanded_approach/raw_inputs/acs_b19013_2024.dat'
            elif f.feature_name == 'log_median_gross_rent': source = 'expanded_approach/raw_inputs/acs_b25064_2024.dat'
            elif f.feature_name == 'transit_commute_share_2024': source = 'expanded_approach/raw_inputs/acs_b08301_2024.dat'
            else: source = 'expanded_approach/tables/qcew_annual_inputs_2024.csv'
            value = getattr(m, f.feature_name)
            records.append(dict(cbsa=m.cbsa, cohort=m.cohort, feature=f.feature_name, value=value,
                                unit=f.unit, reference_period=f.reference_period, source=source,
                                value_status='source_missing_or_suppressed; retain_null' if pd.isna(value) else 'observed_or_derived'))
    save('regional_feature_lineage', records, 'tables')


def main():
    validation = json.loads((ROOT/'reports/validation.json').read_text())
    assert validation['passed'], 'Verify numerical artifacts before publishing results'
    scores = read(ROOT/'reports/model_comparison.csv')
    scores = scores[scores.population.eq('original_49')].set_index('method')
    old, new = scores.loc['ORIGINAL_50'], scores.loc['EXPANDED_100']
    paired = read(ROOT/'reports/paired_comparisons.csv')
    delta = paired[paired.candidate.eq('EXPANDED_100') & paired.reference.eq('ORIGINAL_50') & paired.metric.eq('mae')].iloc[0]
    rate_delta = paired[paired.candidate.eq('EXPANDED_100') & paired.reference.eq('ORIGINAL_50') & paired.metric.eq('rate_mae')].iloc[0]
    atl = read(ROOT/'reports/atlanta_assessment.csv').set_index('method')
    importance = read(ROOT/'reports/permutation_importance.csv')
    runtime = json.loads((ROOT/'reports/training_metadata.json').read_text())
    diagnostic_runtime = json.loads((ROOT/'reports/diagnostics_metadata.json').read_text())
    feature_metadata()
    table = ['| Model | Count MAE | RMSE | Rate MAE per 100,000 jobs | Log loss | Brier | Atlanta-focus MAE |',
             '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    for key, label in [('EMP_ORIGINAL_50', 'Original employment baseline'), ('ORIGINAL_50', 'Original R1'),
                       ('EMP_EXPANDED_100', 'Expanded employment baseline'), ('EXPANDED_100', 'Expanded R1')]:
        r = scores.loc[key]
        table.append(f'| {label} | {r.mae:.3f} | {r.rmse:.3f} | {r.rate_mae:.3f} | {r.log_loss:.5f} | {r.brier:.6f} | {r.focus_mae:.3f} |')
    imp_table = ['| Factor or joint block | Increase in held-out count MAE | Descriptive 95% interval |', '| --- | ---: | --- |']
    for r in importance.head(9).itertuples():
        imp_table.append(f'| {r.factor} | {r.count_mae_increase:.3f} | {r.count_mae_ci_low:.3f} to {r.count_mae_ci_high:.3f} |')
    expanded_atl = atl.loc['EXPANDED_100']
    report = f'''# Expanded R1 benchmark results

Completed November 28, 2026. All {validation['checks']} validation checks passed.

## Recommendation

Use **expanded-geography R1 logistic regression** as the preferred development
benchmark for this fixed headquarters outcome. On the identical 49 original
held-out metros, MAE falls from {old.mae:.3f} to {new.mae:.3f}, a
**{100*(1-new.mae/old.mae):.1f}% reduction**. RMSE falls {100*(1-new.rmse/old.rmse):.1f}%.
The paired count-MAE change is {delta.difference:.3f} HQs per metro, with a
95% fixed-prediction bootstrap interval of {delta.ci_low:.3f} to {delta.ci_high:.3f}.
{int(delta.metros_improved)} of 49 original metros improve.

This is a related development experiment, not an independent temporal test.
The intervals retain fitted predictions and omit refitting, tuning, family
selection, source error and spatial dependence. The frozen recommendation rule
requires both lower original-49 MAE and a wholly negative descriptive paired
interval; expansion meets that rule. Atlanta outcomes did not select the winner.

## Comparison on the same original 49 test metros

{chr(10).join(table)}

All methods retain 498 companies and the same original test labels and folds.
Both logistic models use the same R1 42-input specification. Expansion adds comparison metros, not firms
or feature types. Hyperparameters use the same three C values and nested
whole-metro tuning. Employment baselines use the corresponding training metros.
All expanded outer folds and the final model select C=0.01.

The rate-MAE point improvement is {100*(1-new.rate_mae/old.rate_mae):.1f}%, but its paired
interval ({rate_delta.ci_low:.3f} to {rate_delta.ci_high:.3f}) includes zero. Log loss
also improves modestly; the Brier difference has an interval including zero.
The fixed original Atlanta-focus weights give MAE {old.focus_mae:.3f} versus
{new.focus_mae:.3f}, a {100*(1-new.focus_mae/old.focus_mae):.1f}% reduction.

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

{chr(10).join(imp_table)}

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

The final expanded model predicts **{expanded_atl.expected:.2f} Atlanta HQs**
against 15 observed: a **+{expanded_atl.residual:.2f}** residual. Its expected rate
is **{expanded_atl.expected_per_100k_jobs:.3f}** per 100,000 jobs, compared with
0.593 observed. Its heuristic 90% error band is
**{expanded_atl.band90_lower:.2f} to {expanded_atl.band90_upper:.2f}** HQs, containing 15.
This provides no overall Atlanta HQ-deficit finding. A positive residual is not
proof of exceptional policy performance. The band uses original-49 outer errors
and is not a confidence interval for expected HQs or a formal coverage guarantee.

## Reproduction and limits

Five original replay fits and {runtime['outer_and_final_fits']} expanded outer/final
fits are retained, with 75 inner candidate fits for the expanded procedure.
Expanded training/reporting took {runtime['elapsed_seconds']:.1f}
seconds; original replay/permutation diagnostics took
{diagnostic_runtime['elapsed_seconds']:.1f} seconds, excluding collection and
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
'''
    (ROOT/'FINAL_RESULTS.md').write_text(report)
    (ROOT/'README.md').write_text('''# Expanded R1 benchmarking

Completed November 28, 2026. Start with [FINAL_RESULTS.md](FINAL_RESULTS.md).
Expanded R1 reduces held-out count MAE from 3.564 to 2.879 on the same original
49 metros. Original Study 1 and Artem files remain unchanged.

## Contents

| Location | Purpose |
| --- | --- |
| [PROTOCOL.md](PROTOCOL.md) | Frozen pre-run scope and evaluation design |
| [PROCESS.md](PROCESS.md) | Data construction, fitting, diagnostics and reproduction |
| [SOURCES.md](SOURCES.md) | Official source routes, definitions and geography |
| [tables/](tables/) | 100 metro profiles, 498-company inputs, 49,800-row joined matrix, source slices, dictionary and 3,400-cell lineage |
| [reports/](reports/) | Original diagnostics, paired comparisons, predictions, rates, source audits and verification |
| [config/](config/) | Input/source hashes, diagnostic/training contracts and pre-Atlanta selection |
| [models/](models/) | Five original outer models; five expanded outer models and the expanded final model |
| [scripts/](scripts/) | Lean preparation, diagnostics, training, verification and reporting modules |
| raw_inputs/ | Cached official public downloads, ignored by Git; regenerate with preparation |

The corporate footprint and incentive-feasibility extensions are outside this run.
Company probabilities concern a fixed roster's reported HQ points; they are not
future relocation or incentive-acceptance probabilities.
''')
    paths = [p for p in ROOT.rglob('*') if p.is_file() and 'raw_inputs' not in p.parts and p.name != 'output_manifest.csv']
    inventory = []
    for path in sorted(paths):
        row = dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size, sha256=sha(path))
        if path.suffix == '.csv':
            with path.open(newline='') as handle: row['rows'] = max(0, sum(1 for _ in csv.reader(handle))-1)
        inventory.append(row)
    save('output_manifest', inventory)
    print(f'Wrote results, feature lineage and inventory for {len(paths)} delivered files.', flush=True)


if __name__ == '__main__':
    main()

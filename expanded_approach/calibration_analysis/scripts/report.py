"""Document the frozen comparisons and their practical next-step implications."""
import csv
from scipy.special import xlogy

from helpers import *

LABELS = {
    'FULL_RAW': 'Current expanded R1',
    'FULL_SIGMOID': 'Full R1 + sigmoid calibration',
    'FULL_SIZE': 'Full R1 + size-aware calibration',
    'NO_RATES_RAW': 'Remove entry/exit rates',
    'NO_MANAGEMENT_RAW': 'Remove management-sector share',
    'OLD50_RAW': 'Original 50-metro R1',
}


def main():
    validation = json.loads((ROOT/'reports/validation.json').read_text())
    assert validation['passed']
    summary = read(ROOT/'reports/repeated_comparison.csv')
    original = summary[summary.population.eq('original_49')].set_index('method')
    paired = read(ROOT/'reports/paired_comparisons.csv')
    stress = read(ROOT/'reports/partition_scores.csv')
    stress = stress[stress.partition.eq('region_block') & stress.population.eq('original_49')].set_index('method')
    selection = json.loads((ROOT/'config/selection_frozen.json').read_text())
    runtime = json.loads((ROOT/'reports/run_metadata.json').read_text())
    atlas = read(ROOT/'reports/atlanta_assessment.csv').set_index('method')
    refits = read(ROOT/'reports/atlanta_refit_stability.csv')
    full, old = original.loc['FULL_RAW'], original.loc['OLD50_RAW']

    def difference(method, reference='FULL_RAW'):
        return paired[(paired.candidate == method) & (paired.reference == reference) & paired.metric.eq('mae')].iloc[0]

    # Supplement the primary tables with the prespecified count-deviance metric.
    losses = read(ROOT/'reports/oof_metro_losses.csv')
    losses['poisson_deviance'] = 2*(xlogy(losses.observed, losses.observed/losses.expected)-losses.observed+losses.expected)
    deviance = []
    for (partition, method), group in losses.groupby(['partition', 'method']):
        for population in ['original_49', 'added_50', 'all_available']:
            g = group if population == 'all_available' else group[group.cohort.eq('original' if population == 'original_49' else 'added')]
            if len(g): deviance.append(dict(partition=partition, method=method, population=population, poisson_deviance=g.poisson_deviance.mean()))
    save('poisson_deviance_comparison', deviance)
    check_rows = []
    for (method, cohort, band), g in losses[losses.kind.eq('repeat') if 'kind' in losses else losses.partition.ne('region_block')].groupby(['method', 'cohort', 'size_band']):
        check_rows.append(dict(method=method, cohort=cohort, size_band=band, metros=g.cbsa.nunique(),
                               mae=g.mae.mean(), rate_mae=g.rate_mae.mean(), observed=g.groupby('partition')['observed'].sum().mean(),
                               expected=g.groupby('partition')['expected'].sum().mean()))
    save('size_calibration_summary', check_rows)
    # Collapse fixed bins across repeated fits only for display, never as extra
    # independent observations or as data used to train a correction.
    bins = read(ROOT/'reports/calibration_bins.csv')
    bins = bins[bins.partition.ne('region_block')]
    means = bins.groupby(['method', 'group_type', 'group', 'bin'], as_index=False)[['n', 'observed', 'expected']].sum()
    means['mean_probability'] = means.expected/means.n
    means['observed_rate'] = means.observed/means.n
    means['repeat_count'] = 6
    means['interpretation'] = 'Pooled display across repeated predictions; rows are not independent new company-metro observations.'
    save('calibration_bin_display', means)

    table = ['| Procedure | Mean count MAE | Split range | Change vs full | Descriptive 95% interval | Partitions improved |',
             '| --- | ---: | --- | ---: | --- | ---: |']
    for method in ['FULL_RAW', 'NO_RATES_RAW', 'NO_MANAGEMENT_RAW', 'FULL_SIGMOID', 'FULL_SIZE']:
        r = original.loc[method]
        if method == 'FULL_RAW': delta, ci, wins = 'reference', '-', '-'
        else:
            d = difference(method)
            delta, ci, wins = f'{d.difference:+.3f}', f'{d.ci_low:+.3f} to {d.ci_high:+.3f}', f'{int(d.partitions_improved)}/6'
        table.append(f'| {LABELS[method]} | {r.mae:.3f} | {r.mae_min:.3f}-{r.mae_max:.3f} | {delta} | {ci} | {wins} |')
    calibration = ['| Version | Original metros: observed / expected | Added metros: observed / expected | All: observed / expected |',
                   '| --- | --- | --- | --- |']
    for method in ['FULL_RAW', 'FULL_SIGMOID', 'FULL_SIZE']:
        a = summary[summary.method.eq(method)].set_index('population')
        cells = [f'{a.loc[p,"observed"]:.0f} / {a.loc[p,"expected"]:.1f}' for p in ['original_49', 'added_50', 'all_available']]
        calibration.append(f'| {LABELS[method]} | '+ ' | '.join(cells)+' |')
    geographic_difference = difference('FULL_RAW', 'OLD50_RAW')
    rate_difference = difference('NO_RATES_RAW')
    management_difference = difference('NO_MANAGEMENT_RAW')
    chosen = atlas.loc[selection['selected']]
    chosen_refits = refits[refits.method.eq(selection['selected']) & refits.partition.ne('region_block')].expected
    report = f'''# Calibration and repeated-validation results

Completed November 28, 2026. **{validation['checks']} verification checks pass.**

## Decision

Retain **{selection['selected']}**, the current uncalibrated expanded R1, as the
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

{chr(10).join(table)}

Expanded R1's mean MAE is **{full.mae:.3f}** versus **{old.mae:.3f}** for original
50-metro R1: **{100*(1-full.mae/old.mae):.1f}% lower**, with improvement in all six
partitions. The paired difference is {geographic_difference.difference:.3f}, with a
descriptive interval of {geographic_difference.ci_low:.3f} to {geographic_difference.ci_high:.3f}.
The previous 19.2% improvement describes the supplied layout; the repeated mean
provides a more conservative summary. Original-49 RMSE is {full.rmse:.3f};
fixed Atlanta-focus MAE is {full.focus_mae:.3f}, versus {old.focus_mae:.3f} for old R1.

These intervals bootstrap the 49 repeat-mean paired losses. Refitting occurs
across partitions, but the intervals do not capture full selection uncertainty,
source errors or spatial dependence. Repeated layouts reuse the same economies
and are not an independent confirmation cohort.

## Calibration: better totals did not mean better predictions

The following totals are averages across the six held-out prediction layouts,
not the earlier single supplied-layout totals:

{chr(10).join(calibration)}

Both corrections move total predicted counts closer to observed counts. The
size-aware adjustment reduces some of the original/added imbalance. Nevertheless,
original-49 count MAE increases from {full.mae:.3f} to
{original.loc['FULL_SIGMOID','mae']:.3f} for sigmoid and
{original.loc['FULL_SIZE','mae']:.3f} for size-aware calibration. Original-49 log loss
also moves from {full.log_loss:.6f} to
{original.loc['FULL_SIGMOID','log_loss']:.6f} and
{original.loc['FULL_SIZE','log_loss']:.6f}, respectively. All-99 log loss and Brier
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

**Remove entry/exit rates:** MAE falls by {abs(rate_difference.difference):.3f}
HQs per metro ({100*(1-original.loc['NO_RATES_RAW','mae']/full.mae):.1f}%). The paired
interval is {rate_difference.ci_low:.3f} to {rate_difference.ci_high:.3f}, with five of
six partitions improving. Log loss improves slightly, and regional stress MAE
is {stress.loc['NO_RATES_RAW','mae']:.3f} versus {stress.loc['FULL_RAW','mae']:.3f}.
It passes every adoption gate except the prespecified minimum practical gain.
Retain it as a documented 40-input alternative if parsimony is valuable; do not
claim the full model decisively outperforms it or move the threshold after results.

**Remove management-sector share:** MAE increases by
{management_difference.difference:.3f} ({100*(original.loc['NO_MANAGEMENT_RAW','mae']/full.mae-1):.1f}%),
with a paired interval of {management_difference.ci_low:.3f} to {management_difference.ci_high:.3f}.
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
has original-49 stress MAE **{stress.loc['FULL_RAW','mae']:.3f}**, versus
**{stress.loc['OLD50_RAW','mae']:.3f}** for original R1. This is a demanding,
separate transfer check, not a seventh random repeat or a temporal forecast.

Final current R1 still expects **{chosen.expected:.2f} Atlanta HQs** versus 15
observed, a residual of **+{chosen.residual:.2f}**. Its 30 ordinary outer refits
give expectations from **{chosen_refits.min():.2f} to {chosen_refits.max():.2f}**.
That range describes fit sensitivity, not a confidence or prediction interval.
The no-rates final fit expects {atlas.loc['NO_RATES_RAW','expected']:.2f}; removing
management expects {atlas.loc['NO_MANAGEMENT_RAW','expected']:.2f}. These changes do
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
CPU thread. Fitting/report preparation took {runtime['elapsed_seconds']:.1f} seconds.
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
'''
    (ROOT/'FINAL_RESULTS.md').write_text(report)
    (ROOT/'README.md').write_text(f'''# Calibration and validation follow-up

Completed November 28, 2026. Start with [FINAL_RESULTS.md](FINAL_RESULTS.md).
Preferred development reference remains **{selection['selected']}**.

This folder contains the repeated validation, two feature removals and
training-only calibration comparisons requested after the expanded R1 run.
All upstream study data, models and reports remain unchanged.

| Location | Contents |
| --- | --- |
| [PROTOCOL.md](PROTOCOL.md) | Pre-fit populations, variants, calibration design and adoption rules |
| [METHODS.md](METHODS.md) | Reproduction, fitting and uncertainty details |
| [tables/](tables/) | Metro metadata, seven fixed partitions and final calibration-training OOF vectors |
| [config/](config/) | Feature definitions, code/input hashes and frozen recommendation |
| [reports/](reports/) | Wide compressed probabilities, losses, calibration diagnostics, comparisons and verification |
| [models/](models/) | Outer bundles and final full/ablated models with their trained calibrators |
| [scripts/](scripts/) | Small shared helpers, experiment runner, verifier and reporter |

No new public data collection, broader corporate footprint or incentive weighting
was performed. The outcome remains the fixed 498-company selected-HQ stock.
''')
    paths = sorted(p for p in ROOT.rglob('*') if p.is_file() and p.name != 'output_manifest.csv')
    inventory = []
    for path in paths:
        item = dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size, sha256=sha(path))
        if path.suffix == '.csv':
            with path.open(newline='') as handle: item['rows'] = max(0, sum(1 for _ in csv.reader(handle))-1)
        inventory.append(item)
    save('output_manifest', inventory)
    print(f'Wrote report, practical next steps and inventory for {len(paths)} artifacts.', flush=True)


if __name__ == '__main__':
    main()

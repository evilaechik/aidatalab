"""Inspect saved expanded R1 outer models without refitting or selecting inputs.

The original-49 run uses the original row order and random stream, making its
shuffles identical to the earlier R1 diagnostic. A separate all-99 run describes
the wider population; its importance scale is not a direct before/after test.
"""
import importlib.metadata
import json
import time
from datetime import datetime, timezone

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from common import *
from diagnostics import losses_by_metro, permutation_groups


def summarize(changes, population):
    rows = []
    for factor, group in changes.groupby('factor', sort=False):
        row = dict(population=population, factor=factor, entity=group.entity.iloc[0],
                   metros=group.cbsa.nunique(), permutations_per_fold=30)
        for metric in ['count_mae', 'rate_mae', 'log_loss', 'brier']:
            field = metric+'_increase'
            mean, low, high = paired_interval(group.groupby('cbsa')[field].mean())
            row.update({field: mean, metric+'_ci_low': low, metric+'_ci_high': high,
                        metric+'_permutation_sd': group.groupby('repeat')[field].mean().std(ddof=1)})
        rows.append(row)
    return pd.DataFrame(rows).sort_values('count_mae_increase', ascending=False)


def main():
    started = time.perf_counter()
    groups = permutation_groups()
    prior = json.loads((ROOT/'config/permutation_contract.json').read_text())
    assert all(importlib.metadata.version(k) == v for k, v in prior['versions'].items())
    inputs = [ROOT/'tables/expanded_company_metro.csv', ROOT/'reports/oof_company_probabilities.csv',
              ROOT/'reports/permutation_metro_changes.csv', ROOT/'reports/permutation_importance.csv',
              ROOT/'config/selection_frozen.json', R1/'tables/training_company_hq_development_2025.csv',
              *sorted((ROOT/'models/EXPANDED_100').glob('*.joblib'))]
    digests = {str(p.relative_to(REPO)): sha(p) for p in inputs}
    write_json(ROOT/'config/expanded_permutation_contract.json', dict(frozen_utc=datetime.now(timezone.utc).isoformat(),
               purpose='Diagnostic follow-up to selected expanded R1; no refitting, tuning, feature selection or incentive weights.',
               repeats=30, groups=groups, versions=prior['versions'],
               populations={'original_49_matched': SEED, 'all_99': SEED+1}, input_hashes=digests,
               comparisons='Original-49 importance differences use identical permutations and whole-metro paired bootstrap; all-99 is a distinct diagnostic population.'))
    original = read(R1/'tables/training_company_hq_development_2025.csv')
    full = read(ROOT/'tables/expanded_company_metro.csv')
    full = full[full.cbsa.ne(ATL)]
    expected = read(ROOT/'reports/oof_company_probabilities.csv')
    expected = expected[expected.method.eq('EXPANDED_100')].set_index(['company_id', 'cbsa'])
    summaries, all_changes, replay = [], [], []
    models = {fold: joblib.load(ROOT/f'models/EXPANDED_100/outer_{fold}.joblib') for fold in range(5)}
    for population, frame, seed in [('original_49_matched', original, SEED), ('all_99', full, SEED+1)]:
        rng = np.random.default_rng(seed)
        pieces = []
        for fold in range(5):
            test = frame[frame.validation_fold.eq(fold)].copy()
            bundle = models[fold]
            assert ATL not in set(test.cbsa) and set(test.cbsa).isdisjoint(bundle['training_metros'])
            model = bundle['pipeline']
            p = model.predict_proba(test[SPEC['primary_predictors']])[:, 1]
            reference = expected.loc[pd.MultiIndex.from_frame(test[['company_id', 'cbsa']])].probability.to_numpy()
            discrepancy = float(np.max(np.abs(p-reference)))
            assert discrepancy < 1e-10
            replay.append(dict(population=population, fold=fold, metros=test.cbsa.nunique(),
                               probability_discrepancy=discrepancy, **metrics(test, p)))
            baseline = losses_by_metro(test, p)
            for factor, (entity, fields) in groups.items():
                entity_id = 'cbsa' if entity == 'regional' else 'company_id'
                distinct = test.drop_duplicates(entity_id).set_index(entity_id)
                for repeat in range(30):
                    altered = test.copy()
                    moved = distinct[fields].iloc[rng.permutation(len(distinct))].copy()
                    moved.index = distinct.index
                    altered[fields] = moved.reindex(test[entity_id]).to_numpy()
                    interactions(altered)
                    probabilities = model.predict_proba(altered[SPEC['primary_predictors']])[:, 1]
                    # Score against original exposures, not shuffled job denominators.
                    delta = losses_by_metro(test, probabilities)-baseline
                    delta.columns = [field+'_increase' for field in delta.columns]
                    pieces.append(delta.reset_index().assign(factor=factor, entity=entity, fold=fold, repeat=repeat, population=population))
            print(f'Expanded permutation: {population}, held-out fold {fold} complete.', flush=True)
        changes = pd.concat(pieces, ignore_index=True)
        summaries.append(summarize(changes, population))
        all_changes.append(changes)
    changes = save('expanded_permutation_metro_changes', pd.concat(all_changes, ignore_index=True))
    summary = save('expanded_permutation_importance', pd.concat(summaries, ignore_index=True))
    save('expanded_permutation_fold_checks', replay)
    prior_changes = read(ROOT/'reports/permutation_metro_changes.csv')
    matched = changes[changes.population.eq('original_49_matched')]
    paired = matched.merge(prior_changes, on=['factor', 'cbsa', 'fold', 'repeat'],
                           suffixes=('_expanded', '_original'), validate='one_to_one')
    assert len(paired) == 49*43*30
    comparison = []
    for factor, group in paired.groupby('factor', sort=False):
        row = dict(factor=factor, metros=49, interpretation='Difference in model reliance, not a causal effect or a new feature-selection test.')
        for metric in ['count_mae', 'rate_mae', 'log_loss', 'brier']:
            field = metric+'_increase'
            difference = group[field+'_expanded']-group[field+'_original']
            mean, low, high = paired_interval(difference.groupby(group.cbsa).mean())
            row.update({metric+'_importance_change': mean, metric+'_ci_low': low, metric+'_ci_high': high})
        comparison.append(row)
    save('permutation_importance_comparison', comparison)

    # Verify preserved inputs, complete populations and independent first-shuffle fixtures.
    checks = [dict(check='unchanged_'+path, passed=sha(REPO/path) == digest) for path, digest in digests.items()]
    checks += [dict(check='complete_'+pop, passed=len(changes[changes.population.eq(pop)]) == count*43*30)
               for pop, count in [('original_49_matched', 49), ('all_99', 99)]]
    for population, frame, seed in [('original_49_matched', original, SEED), ('all_99', full, SEED+1)]:
        test = frame[frame.validation_fold.eq(0)].copy()
        field = REGIONAL[0]
        distinct = test.drop_duplicates('cbsa').set_index('cbsa')
        moved = distinct[field].to_numpy()[np.random.default_rng(seed).permutation(len(distinct))]
        altered = test.copy()
        altered[field] = altered.cbsa.map(dict(zip(distinct.index, moved)))
        model = models[0]['pipeline']
        before = model.predict_proba(test[SPEC['primary_predictors']])[:, 1]
        after = model.predict_proba(altered[SPEC['primary_predictors']])[:, 1]
        calculated = losses_by_metro(test, after)-losses_by_metro(test, before)
        retained = changes[changes.population.eq(population) & changes.fold.eq(0) & changes.factor.eq(field) & changes['repeat'].eq(0)].set_index('cbsa')
        for metric in calculated:
            checks.append(dict(check=population+'_first_shuffle_'+metric,
                               passed=np.allclose(calculated[metric], retained.loc[calculated.index, metric+'_increase'], atol=1e-12)))
    save('expanded_permutation_validation_checks', checks)
    assert all(r['passed'] for r in checks)
    write_json(ROOT/'reports/expanded_permutation_validation.json', dict(passed=True, checks=len(checks),
               elapsed_seconds=time.perf_counter()-started, fitted_new_models=0, source_and_benchmark_artifacts_unchanged=True,
               original_49_identical_permutations=True, caveat='Fixed-model, post-selection diagnostic; no causal interpretation or independent confirmation.'))
    print(f'Expanded permutation diagnostics completed; {len(checks)} checks passed.', flush=True)


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        main()

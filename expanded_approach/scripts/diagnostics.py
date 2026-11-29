"""Replay frozen R1 folds, then inspect their genuinely held-out predictions."""
import importlib.metadata
import json
import time
import warnings

import joblib
import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.pipeline import Pipeline
from threadpoolctl import threadpool_limits

from common import *


def permutation_groups():
    groups = {field: ('regional', [field]) for field in REGIONAL}
    groups.update({field: ('company', [field]) for field in COMPANY})
    groups.update({
        'GROUP_regional_scale': ('regional', REGIONAL[:3]),
        'GROUP_occupations': ('regional', [f for f in REGIONAL if f.startswith('soc_')]),
        'GROUP_industry_structure': ('regional', [f for f in REGIONAL if f.startswith('cbp_')]),
        'GROUP_business_dynamics': ('regional', [f for f in REGIONAL if f.startswith('bds_')]),
        'GROUP_company_scale': ('company', COMPANY[:2]),
    })
    return groups


def losses_by_metro(frame, p):
    """Return one loss row per economy, never treat repeated regional rows as independent."""
    y = frame.reported_hq_presence.to_numpy()
    work = frame[['cbsa']].assign(y=y, p=p, **core.probability_losses(y, p))
    sums = work.groupby('cbsa')[['y', 'p']].sum()
    out = work.groupby('cbsa')[['log_loss', 'brier']].mean()
    out['count_mae'] = np.abs(sums.y - sums.p)
    jobs = frame.drop_duplicates('cbsa').set_index('cbsa').log_msa_private_employment.pipe(np.exp)
    out['rate_mae'] = out.count_mae / jobs.loc[out.index] * 1e5
    return out


def main():
    start = time.perf_counter()
    frozen = json.loads((R1 / 'reports/training/selection_frozen.json').read_text())
    versions = json.loads((R1 / 'reports/training/run_metadata.json').read_text())['versions']
    assert all(importlib.metadata.version(k) == v for k, v in versions.items()), 'Use the pinned R1 runtime'
    dev = read(R1 / 'tables/training_company_hq_development_2025.csv')
    macro = read(R1 / 'tables/training_development_2025.csv')
    reference = read(R1 / 'reports/training/r1/oof_company_probabilities.csv')
    reference = reference[reference.model.eq('B_logistic')].set_index(['company_id', 'cbsa']).probability
    assert len(dev) == 24402 and ATL not in set(dev.cbsa)
    source_paths = [p for base in [R1 / 'tables', R1 / 'config', R1 / 'reports/training', R1 / 'models/r1']
                    for p in base.rglob('*') if p.is_file()]
    source_paths += [REPO / 'study_1/scripts/train_hq_2025.py', REPO / 'grouping study/reports/oof_metro_predictions.csv']
    save('source_snapshot', [dict(path=str(p.relative_to(REPO)), sha256=sha(p)) for p in sorted(set(source_paths))], 'config')
    groups = permutation_groups()
    write_json(ROOT / 'config/permutation_contract.json', dict(seed=SEED, repeats=30, groups=groups, versions=versions,
               frozen_outer_params=frozen['outer_params'], protocol_sha256=sha(ROOT / 'PROTOCOL.md')))
    (ROOT / 'models/original').mkdir(parents=True, exist_ok=True)
    attempts, predictions, changes, scores = [], [], [], []
    rng = np.random.default_rng(SEED)
    for fold in sorted(dev.validation_fold.unique()):
        train, test = dev[dev.validation_fold.ne(fold)], dev[dev.validation_fold.eq(fold)].copy()
        key = f'outer_{int(fold)}_B_logistic'
        params = frozen['outer_params'][key]
        features, prep, _ = core.model_parts('B_logistic', SPEC, PLAN)
        model = Pipeline([('preprocess', prep), ('model', core.estimator('B_logistic', params, PLAN, train.reported_hq_presence))])
        with warnings.catch_warnings():
            warnings.simplefilter('error', ConvergenceWarning)
            model.fit(train[features], train.reported_hq_presence)
        p = model.predict_proba(test[features])[:, 1]
        expected = reference.loc[pd.MultiIndex.from_frame(test[['company_id', 'cbsa']])].to_numpy()
        discrepancy = float(np.max(np.abs(p - expected)))
        assert discrepancy < 1e-10, (fold, discrepancy)
        joblib.dump(dict(pipeline=model, features=features, C=params['C'], train_metros=sorted(train.cbsa.unique())), ROOT / f'models/original/outer_{int(fold)}.joblib', compress=3)
        attempts.append(dict(fold=int(fold), C=params['C'], training_metros=train.cbsa.nunique(), test_metros=test.cbsa.nunique(), max_probability_discrepancy=discrepancy))
        predictions.append(test[['company_id', 'cbsa', 'reported_hq_presence']].assign(probability=p, fold=int(fold)))
        base = losses_by_metro(test, p)
        scores.append(dict(fold=int(fold), **metrics(test, p)))
        for name, (entity, fields) in groups.items():
            id_field = 'cbsa' if entity == 'regional' else 'company_id'
            unique = test.drop_duplicates(id_field).set_index(id_field)
            for repeat in range(30):
                altered = test.copy()
                shuffled = unique[fields].iloc[rng.permutation(len(unique))].copy()
                shuffled.index = unique.index
                altered[fields] = shuffled.reindex(test[id_field]).to_numpy()
                interactions(altered)
                altered_p = model.predict_proba(altered[features])[:, 1]
                delta = losses_by_metro(test, altered_p) - base
                delta = delta.rename(columns={c: c + '_increase' for c in delta})
                changes.append(delta.reset_index().assign(factor=name, entity=entity, fold=int(fold), repeat=repeat))
        print(f'Original R1 fold {int(fold)} reproduced; held-out permutations completed.', flush=True)
    predictions = save('original_oof_company_probabilities', pd.concat(predictions, ignore_index=True))
    changes = save('permutation_metro_changes', pd.concat(changes, ignore_index=True))
    summary = []
    for factor, group in changes.groupby('factor', sort=False):
        row = dict(factor=factor, entity=group.entity.iloc[0], metros=group.cbsa.nunique(), permutations_per_fold=30)
        for metric in ['count_mae', 'rate_mae', 'log_loss', 'brier']:
            field = metric + '_increase'
            mean, low, high = paired_interval(group.groupby('cbsa')[field].mean())
            row.update({field: mean, metric + '_ci_low': low, metric + '_ci_high': high,
                        metric + '_permutation_sd': group.groupby('repeat')[field].mean().std(ddof=1)})
        summary.append(row)
    save('permutation_importance', pd.DataFrame(summary).sort_values('count_mae_increase', ascending=False))
    save('original_fold_checks', attempts)
    save('original_fold_metrics', scores)
    counts = read(R1 / 'reports/training/oof_metro_predictions.csv')
    counts = counts[counts.feature_set.eq('R1') & counts.model.isin(['B_logistic', 'A_employment'])]
    rates = save('original_size_adjusted_oof', size_report(counts, macro))
    size_rows = []
    for (model, band), g in rates.groupby(['model', 'size_band']):
        size_rows.append(dict(model=model, size_band=band, metros=len(g), count_mae=g.residual.abs().mean(), rate_mae=g.residual_per_100k_jobs.abs().mean()))
    save('original_size_band_metrics', size_rows)
    atl_counts = read(R1 / 'reports/training/atlanta_assessment.csv')
    atl_counts = atl_counts[atl_counts.feature_set.eq('R1') & atl_counts.model.isin(['B_logistic', 'A_employment'])].copy()
    atl_counts['cbsa'] = ATL
    # The inherited assessment uses different names from the OOF table.
    if 'expected' not in atl_counts: atl_counts['expected'] = atl_counts['expected_hq_count']
    if 'observed' not in atl_counts: atl_counts['observed'] = atl_counts['observed_hq_count']
    save('original_size_adjusted_atlanta', size_report(atl_counts, read(R1 / 'tables/training_atlanta_2025.csv')))
    write_json(ROOT / 'reports/diagnostics_metadata.json', dict(versions=versions, outer_fits=5, elapsed_seconds=time.perf_counter()-start,
               importance_is_causal=False, source_files_unchanged=all(sha(REPO / r.path) == r.sha256 for r in read(ROOT / 'config/source_snapshot.csv').itertuples())))


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        main()

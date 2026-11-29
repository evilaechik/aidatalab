"""Thirty held-out entity permutations across six partitions plus region stress.

No fits or writes outside incentive_weighting. Store shuffle-averaged per-metro
loss changes, fold Monte Carlo summaries, baseline replays and one raw fixture.
"""
import importlib.metadata
import time

import joblib
from threadpoolctl import threadpool_limits

from application_common import *


def summarize(changes, metric_columns):
    """Summarize retained metro deltas; ignore floating-point dust in sign counts."""
    rows, split_rows = [], []
    for population, select in [('original49', changes.cohort.eq('original')), ('added50', changes.cohort.eq('added')), ('all99', changes.cbsa.notna())]:
        for signal, data in changes[select].groupby('signal_id', sort=False):
            repeated = data[data.partition.isin(REPEATS)]
            per_metro = repeated.groupby('cbsa')[metric_columns].mean()
            split = repeated.groupby('partition')[metric_columns].mean()
            row = dict(population=population, signal_id=signal, signal_type=data.signal_type.iloc[0],
                       metros=len(per_metro), partitions=6, permutations_per_fold=30,
                       split_min=split.count_mae.min(), split_max=split.count_mae.max(),
                       positive_partitions=int((split.count_mae > 1e-12).sum()))
            for metric in metric_columns:
                mean, low, high = interval(per_metro[metric])
                row.update({metric:mean, metric+'_low':low, metric+'_high':high,
                            metric+'_region_stress':data.loc[data.partition.eq('region_block'), metric].mean()})
            rows.append(row)
            split_rows.extend(dict(population=population, signal_id=signal, partition=p, **vals.to_dict())
                              for p,vals in split.iterrows())
    save('predictive_signals', rows)
    save('signal_partition_summary', split_rows)


def main():
    started = time.perf_counter()
    specs = diagnostic_specs()
    versions = json.loads((EXPANDED/'config/permutation_contract.json').read_text())['versions']
    assert all(importlib.metadata.version(k) == v for k, v in versions.items())
    contract = dict(protocol_sha256=sha(ROOT/'APPLICATION_PROTOCOL.md'), specs=specs,
                    permutations_per_fold=30, partitions=PARTITIONS, seed=SEED, versions=versions,
                    baseline='FULL_RAW', retrained_models=0)
    write_json(ROOT/'config/application_diagnostics.json', contract)
    save('application_domains', [dict(**{k:v for k,v in s.items() if k != 'fields'}, fields=';'.join(s['fields']))
                                 for s in specs[:10]], 'tables')
    frame = read(EXPANDED/'tables/expanded_company_metro.csv')
    dev = frame[frame.cbsa.ne(ATL)].reset_index(drop=True)
    meta = dev.drop_duplicates('cbsa').set_index('cbsa')
    folds = read(CALIBRATION/'tables/fold_assignments.csv')
    reference = read(CALIBRATION/'reports/oof_company_probabilities.csv.gz').set_index(['partition', 'company_id', 'cbsa']).FULL_RAW
    regional = meta[benchmark.REGIONAL]
    corr = regional.corr(method='spearman')
    save('regional_correlations', [dict(factor_a=a, factor_b=b, spearman=corr.loc[a,b],
                                      pairwise_metros=int(regional[[a,b]].dropna().shape[0]))
                                   for i,a in enumerate(corr) for b in corr.columns[i+1:]])
    save('reference_scales', [dict(factor=f, reference_population='99 unique non-Atlanta metros',
                                  n=int(regional[f].notna().sum()), reference_sd=regional[f].std(ddof=0),
                                  transformed_atlanta_value=float(frame.loc[frame.cbsa.eq(ATL), f].iloc[0]))
                              for f in benchmark.REGIONAL], 'tables')
    means, mc, replay, fixture = [], [], [], []
    for partition in PARTITIONS:
        mapping = folds[folds.partition.eq(partition)].set_index('cbsa').validation_fold
        current = dev.assign(validation_fold=dev.cbsa.map(mapping))
        for fold in sorted(mapping.unique()):
            fold = int(fold)
            test = current[current.validation_fold.eq(fold)].copy().reset_index(drop=True)
            outer = joblib.load(CALIBRATION/f'models/{partition}_outer_{fold}.joblib')
            bundle = outer['models']['FULL']
            assert ATL not in set(bundle['training_cbsa'])
            assert set(test.cbsa).isdisjoint(bundle['training_cbsa'])
            assert set(test.cbsa) == set(outer['test_cbsa'])
            model = bundle['pipeline']
            base_p = model.predict_proba(test[FEATURES])[:, 1]
            idx = pd.MultiIndex.from_arrays([[partition]*len(test), test.company_id, test.cbsa])
            discrepancy = float(np.max(np.abs(base_p-reference.loc[idx].to_numpy())))
            assert discrepancy < 1e-10
            replay.append(dict(partition=partition, fold=fold, test_metros=test.cbsa.nunique(),
                               train_metros=len(bundle['training_cbsa']), max_probability_discrepancy=discrepancy))
            base = losses_by_metro(test, base_p)
            for sidx, spec in enumerate(specs):
                entity = 'cbsa' if spec['entity'] == 'regional' else 'company_id'
                unique = test.drop_duplicates(entity).set_index(entity)
                rng = np.random.default_rng(shuffle_seed(partition, fold, sidx))
                deltas = []
                for repeat in range(30):
                    altered = test.copy()
                    moved = unique[spec['fields']].iloc[rng.permutation(len(unique))].copy()
                    moved.index = unique.index
                    altered[spec['fields']] = moved.reindex(test[entity]).to_numpy()
                    benchmark.interactions(altered)
                    delta = losses_by_metro(test, model.predict_proba(altered[FEATURES])[:, 1])-base
                    deltas.append(delta.to_numpy())
                    if partition == 'provided' and fold == 0 and sidx == 0 and repeat == 0:
                        fixture = delta.reset_index().assign(partition=partition, fold=fold, signal_id=spec['signal_id'])
                values = np.stack(deltas)
                averaged = pd.DataFrame(values.mean(axis=0), columns=base.columns, index=base.index).reset_index()
                means.append(averaged.assign(partition=partition, fold=fold, signal_id=spec['signal_id'],
                                              signal_type=spec['signal_type'], cohort=averaged.cbsa.map(meta.cohort)))
                mc.append(dict(partition=partition, fold=fold, signal_id=spec['signal_id'],
                               count_mae_mc_sd=float(values[:,:,list(base.columns).index('count_mae')].mean(axis=1).std(ddof=1))))
            print(f'Incentive diagnostics: {partition} fold {fold} complete (48 signals).', flush=True)
        save('signal_metro_changes', pd.concat(means, ignore_index=True))
        save('signal_replay', replay)
    changes = pd.concat(means, ignore_index=True)
    save('signal_mc_variation', mc)
    save('signal_first_shuffle', fixture)
    summarize(changes, list(base.columns))
    write_json(ROOT/'reports/application_diagnostics_run.json', dict(passed=True, signal_count=48,
               outer_models_replayed=34, permutations=48*34*30, elapsed_seconds=time.perf_counter()-started,
               protocol_sha256=contract['protocol_sha256'], fitted_models=0,
               interval='Descriptive fixed-prediction bootstrap of shuffle/partition-averaged metro losses; spatial/source/selection uncertainty omitted.'))


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        if sys.argv[1:] == ['summarize']:
            summarize(read(ROOT/'reports/signal_metro_changes.csv'), ['log_loss','brier','count_mae','rate_mae'])
        else:
            main()

"""Run the frozen, leakage-safe calibration and feature-removal comparisons."""
import gzip
import importlib.metadata
import time
from datetime import datetime, timezone

import joblib
import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits

from helpers import *


def prepare():
    """Create only metadata/folds here; reuse the existing analytical matrix."""
    for folder in ['config', 'tables', 'reports', 'models']:
        (ROOT/folder).mkdir(exist_ok=True, parents=True)
    paths = [PARENT/r.path for r in read(PARENT/'reports/output_manifest.csv').itertuples()]
    paths += [upstream.R1/'tables/training_company_hq_development_2025.csv', REPO/'study_1/scripts/train_hq_2025.py',
              REPO/'grouping study/reports/oof_metro_predictions.csv']
    save('source_snapshot', [dict(path=str(p.relative_to(REPO)), sha256=sha(p)) for p in sorted(set(paths))], 'config')
    versions = json.loads((PARENT/'config/permutation_contract.json').read_text())['versions']
    assert all(importlib.metadata.version(k) == v for k, v in versions.items())
    metro = read(PARENT/'tables/expanded_metro_inputs.csv')
    state_region = {state: region for region, states in REGIONS.items() for state in states}
    metro['principal_state'] = metro.metro_name.str.rsplit(',', n=1).str[-1].str.strip().str[:2]
    metro['region'] = metro.principal_state.map(state_region)
    assert metro.region.notna().all()
    metro['private_jobs_2024'] = np.exp(metro.log_msa_private_employment)
    metro['size_band'] = pd.cut(metro.private_jobs_2024, [0, 500000, 1500000, np.inf],
                                labels=['under_500k', '500k_to_1_5m', 'over_1_5m']).astype(str)
    save('validation_metros', metro, 'tables')
    development = metro[metro.cbsa.ne(ATL)]
    partitions = [dict(name='provided', kind='repeat', seed=None, folds=5)]
    assignments = [development[['cbsa', 'validation_fold']].assign(partition='provided')]
    for i, seed in enumerate(range(20261129, 20261134)):
        rng = np.random.default_rng(seed)
        mapping = {}
        for cohort in ['original', 'added']:
            ids = sorted(development.loc[development.cohort.eq(cohort), 'cbsa'])
            mapping.update({code: rank % 5 for rank, code in enumerate(rng.permutation(ids))})
        name = f'random_{i+1}'
        assignments.append(development[['cbsa']].assign(validation_fold=development.cbsa.map(mapping), partition=name))
        partitions.append(dict(name=name, kind='repeat', seed=seed, folds=5))
    mapping = {region: i for i, region in enumerate(REGIONS)}
    assignments.append(development[['cbsa']].assign(validation_fold=development.region.map(mapping), partition='region_block'))
    partitions.append(dict(name='region_block', kind='geographic_stress', seed=None, folds=4))
    save('fold_assignments', pd.concat(assignments), 'tables')
    save('feature_contract', [dict(family=family, feature=field, included=field not in removed)
                             for family, removed in REMOVALS.items() for field in FEATURES['primary_predictors']], 'config')
    write_json(ROOT/'config/execution_contract.json', dict(created_utc=datetime.now(timezone.utc).isoformat(),
               protocol_sha256=sha(ROOT/'PROTOCOL.md'), versions=versions, partitions=partitions, removals=REMOVALS,
               calibration_modes=['RAW', 'SIGMOID', 'SIZE'], seeds=list(range(20261129, 20261134)),
               data_sha256=sha(PARENT/'tables/expanded_company_metro.csv'),
               code_hashes={p.name: sha(p) for p in (ROOT/'scripts').glob('*.py')}))
    full = read(PARENT/'tables/expanded_company_metro.csv')
    keep = ['company_id', 'cbsa', 'reported_hq_presence', 'cohort', *FEATURES['primary_predictors']]
    full = full[keep].merge(metro[['cbsa', 'region', 'size_band']], on='cbsa', validate='many_to_one')
    original = read(upstream.R1/'tables/training_company_hq_development_2025.csv')
    original = original[[c for c in keep if c != 'cohort']].assign(cohort='original')
    original = original.merge(metro[['cbsa', 'region', 'size_band']], on='cbsa', validate='many_to_one')
    return metro, full, original, partitions


def employment_probability(train, test):
    totals = train.groupby('cbsa').reported_hq_presence.sum()
    jobs = np.exp(train.drop_duplicates('cbsa').log_msa_private_employment).sum()
    return totals.sum()/jobs*np.exp(test.log_msa_private_employment.to_numpy())/498


def bin_tables(test, probability, method, partition):
    """Diagnostic bins are never fitted back to held-out predictions."""
    data = test[['cohort', 'size_band', 'company_broad_industry', 'reported_hq_presence']].copy()
    data['probability'] = probability
    data['all'] = 'all'
    data['bin'] = pd.cut(probability, [0, .005, .01, .02, .05, .1, .2, 1], include_lowest=True).astype(str)
    bins = []
    for field in ['all', 'cohort', 'size_band']:
        group = data.groupby([field, 'bin'], observed=True).agg(n=('probability', 'size'), observed=('reported_hq_presence', 'sum'), expected=('probability', 'sum')).reset_index()
        group = group.rename(columns={field: 'group'})
        bins.append(group.assign(group_type=field, method=method, partition=partition))
    sectors = data.groupby('company_broad_industry').agg(n=('probability', 'size'), observed=('reported_hq_presence', 'sum'), expected=('probability', 'sum')).reset_index()
    return pd.concat(bins), sectors.assign(method=method, partition=partition)


def compact(bundle):
    """Outer calibrator training vectors need not be duplicated in every model file."""
    return {k: v for k, v in bundle.items() if k != 'inner_probability'}


def comparisons(losses, partition_meta):
    """Compare repeat-mean metro losses; region-block errors remain separate."""
    kinds = {r['name']: r['kind'] for r in partition_meta}
    losses['kind'] = losses.partition.map(kinds)
    focus = read(REPO/'grouping study/reports/oof_metro_predictions.csv')
    focus = focus[focus.method.eq('R1_GLOBAL')].set_index('cbsa').raw_focus_weight
    scores = []
    for (partition, method), group in losses.groupby(['partition', 'method']):
        for population in ['original_49', 'added_50', 'all_available']:
            g = group if population == 'all_available' else group[group.cohort.eq('original' if population == 'original_49' else 'added')]
            if g.empty: continue
            row = dict(partition=partition, kind=kinds[partition], method=method, population=population, metros=len(g),
                       mae=g.mae.mean(), rmse=np.sqrt(g.squared_error.mean()), rate_mae=g.rate_mae.mean(),
                       log_loss=g.log_loss.mean(), brier=g.brier.mean(), observed=g.observed.sum(), expected=g.expected.sum())
            if population == 'original_49': row['focus_mae'] = np.average(g.mae, weights=g.cbsa.map(focus))
            scores.append(row)
    scores = save('partition_scores', scores)
    repeated = losses[losses.kind.eq('repeat')]
    mean_losses = repeated.groupby(['method', 'cbsa', 'cohort'], as_index=False)[['mae', 'squared_error', 'rate_mae', 'log_loss', 'brier', 'observed', 'expected']].mean()
    save('repeat_mean_metro_losses', mean_losses)
    summary = []
    for (method, population), g in scores[scores.kind.eq('repeat')].groupby(['method', 'population']):
        summary.append(dict(method=method, population=population, partitions=len(g), mae=g.mae.mean(),
                            mae_min=g.mae.min(), mae_max=g.mae.max(), rmse=np.sqrt((g.rmse**2).mean()),
                            rate_mae=g.rate_mae.mean(), log_loss=g.log_loss.mean(), brier=g.brier.mean(),
                            observed=g.observed.mean(), expected=g.expected.mean(), focus_mae=g.focus_mae.mean()))
    summary = save('repeated_comparison', summary)
    original = mean_losses[mean_losses.cohort.eq('original')]
    paired = []
    tests = [(m, 'FULL_RAW') for m in original.method.unique() if m != 'FULL_RAW']
    tests.append(('FULL_RAW', 'OLD50_RAW'))
    for candidate, reference in tests:
        a = original[original.method.eq(candidate)].set_index('cbsa')
        b = original[original.method.eq(reference)].set_index('cbsa')
        for metric in ['mae', 'rate_mae', 'log_loss', 'brier']:
            mean, low, high = paired_interval(a.loc[b.index, metric]-b[metric])
            candidate_scores = scores[scores.kind.eq('repeat') & scores.population.eq('original_49') & scores.method.eq(candidate)].set_index('partition')
            reference_scores = scores[scores.kind.eq('repeat') & scores.population.eq('original_49') & scores.method.eq(reference)].set_index('partition')
            paired.append(dict(candidate=candidate, reference=reference, metric=metric, difference=mean, ci_low=low, ci_high=high,
                               partitions_improved=int((candidate_scores[metric] < reference_scores[metric]).sum()),
                               metros_improved=int((a.loc[b.index, metric] < b[metric]).sum())))
    paired = save('paired_comparisons', paired)
    baseline = summary[(summary.method == 'FULL_RAW') & (summary.population == 'original_49')].iloc[0]
    stress = scores[(scores.partition == 'region_block') & (scores.population == 'original_49')].set_index('method')
    gates = []
    for r in summary[summary.population.eq('original_49') & summary.method.str.startswith(('FULL_', 'NO_'))].itertuples():
        if r.method == 'FULL_RAW': continue
        p = paired[(paired.candidate == r.method) & (paired.reference == 'FULL_RAW') & (paired.metric == 'mae')].iloc[0]
        tests = dict(practical_improvement=r.mae <= baseline.mae-.05, negative_paired_interval=p.ci_high < 0,
                     four_partition_wins=p.partitions_improved >= 4, log_loss_not_worse=r.log_loss <= baseline.log_loss,
                     geographic_stress_not_much_worse=stress.loc[r.method, 'mae'] <= 1.1*stress.loc['FULL_RAW', 'mae'])
        gates.append(dict(method=r.method, eligible=all(tests.values()), **tests))
    gates = save('recommendation_gates', gates)
    eligible = set(gates.loc[gates.eligible, 'method'])
    candidates = summary[summary.population.eq('original_49') & summary.method.isin(eligible)]
    selected = 'FULL_RAW' if candidates.empty else candidates.sort_values(['mae', 'log_loss', 'method']).iloc[0].method
    write_json(ROOT/'config/selection_frozen.json', dict(selected=selected, frozen_at_utc=datetime.now(timezone.utc).isoformat(),
               Atlanta_predictions_examined=False, conditional_development_recommendation=True))
    return selected


def main():
    start = time.perf_counter()
    metro, full, original, partition_meta = prepare()
    assignments = read(ROOT/'tables/fold_assignments.csv')
    dev = full[full.cbsa.ne(ATL)]
    tuning, inner_audit, outer_audit, calibration_audit = [], [], [], []
    loss_frames, bin_frames, sector_frames = [], [], []
    parent = read(PARENT/'reports/oof_company_probabilities.csv')
    reference = parent[parent.method.eq('EXPANDED_100')].set_index(['company_id', 'cbsa']).probability
    output = ROOT/'reports/oof_company_probabilities.csv.gz'
    header = True
    with gzip.open(output, 'wt', newline='') as handle:
        for partition in partition_meta:
            name = partition['name']
            mapping = assignments[assignments.partition.eq(name)].set_index('cbsa').validation_fold
            current = dev.assign(validation_fold=dev.cbsa.map(mapping)).reset_index(drop=True)
            old = original.assign(validation_fold=original.cbsa.map(mapping)).reset_index(drop=True)
            for fold in range(partition['folds']):
                train = current[current.validation_fold.ne(fold)].reset_index(drop=True)
                test = current[current.validation_fold.eq(fold)].reset_index(drop=True)
                old_train = old[old.validation_fold.ne(fold)].reset_index(drop=True)
                old_test = old[old.validation_fold.eq(fold)].reset_index(drop=True)
                context = name+f'_outer_{fold}'
                models, probability = {}, {}
                for family in REMOVALS:
                    bundle = nested_fit(train, family, context, tuning, inner_audit)
                    bundle['calibrators'] = fit_calibrators(bundle, train)
                    for mode, values in predictions(bundle, test).items(): probability[family+'_'+mode] = (test, values)
                    calibration_audit.append(dict(context=context, family=family, rows=len(train), positives=int(train.reported_hq_presence.sum()),
                                                 oof_mean_probability=bundle['inner_probability'].mean(),
                                                 oof_sha256=hashlib.sha256(bundle['inner_probability'].tobytes()).hexdigest(),
                                                 training_cbsa=';'.join(bundle['training_cbsa'])))
                    models[family] = compact(bundle)
                bundle = nested_fit(old_train, 'FULL', context+'_OLD50', tuning, inner_audit)
                bundle['calibrators'] = {}
                models['OLD50'] = compact(bundle)
                probability['OLD50_RAW'] = (old_test, bundle['pipeline'].predict_proba(old_test[bundle['features']])[:, 1])
                probability['EMP100'] = (test, employment_probability(train, test))
                probability['EMP50'] = (old_test, employment_probability(old_train, old_test))
                wide = test[['company_id', 'cbsa', 'reported_hq_presence', 'cohort']].copy()
                wide['partition'], wide['fold'] = name, fold
                for method, (query, p) in probability.items():
                    assert np.isfinite(p).all() and ((p > 0) & (p < 1)).all()
                    series = pd.Series(p, index=pd.MultiIndex.from_frame(query[['company_id', 'cbsa']]))
                    wide[method] = series.reindex(pd.MultiIndex.from_frame(wide[['company_id', 'cbsa']])).to_numpy()
                    loss_frames.append(metro_losses(query, p).assign(partition=name, fold=fold, method=method))
                    bins, sectors = bin_tables(query, p, method, name)
                    bin_frames.append(bins); sector_frames.append(sectors)
                if name == 'provided':
                    expected = reference.loc[pd.MultiIndex.from_frame(test[['company_id', 'cbsa']])].to_numpy()
                    assert np.max(np.abs(probability['FULL_RAW'][1]-expected)) < 1e-10
                wide.to_csv(handle, index=False, header=header); header = False
                joblib.dump(dict(partition=name, fold=fold, models=models, test_cbsa=sorted(test.cbsa.unique())),
                            ROOT/f'models/{context}.joblib', compress=3)
                outer_audit.append(dict(context=context, partition=name, fold=fold, train_cbsa=';'.join(sorted(train.cbsa.unique())),
                                        test_cbsa=';'.join(sorted(test.cbsa.unique())), original_train_cbsa=';'.join(sorted(old_train.cbsa.unique()))))
                print(f'{name}: outer fold {fold} completed, all feature/calibration variants.', flush=True)
            save('tuning_scores', tuning)
            save('inner_split_audit', inner_audit)
            save('outer_split_audit', outer_audit)
            save('calibration_training_audit', calibration_audit)
    losses = save('oof_metro_losses', pd.concat(loss_frames, ignore_index=True))
    bins = pd.concat(bin_frames).groupby(['partition', 'method', 'group_type', 'group', 'bin'], as_index=False)[['n', 'observed', 'expected']].sum()
    save('calibration_bins', bins)
    sectors = pd.concat(sector_frames).groupby(['partition', 'method', 'company_broad_industry'], as_index=False)[['n', 'observed', 'expected']].sum()
    save('sector_calibration_totals', sectors)
    selected = comparisons(losses, partition_meta)
    # Refit final candidates only after freezing the repeated-validation verdict.
    provided = assignments[assignments.partition.eq('provided')].set_index('cbsa').validation_fold
    final_train = dev.assign(validation_fold=dev.cbsa.map(provided)).reset_index(drop=True)
    final_models = {}
    crossfit = final_train[['company_id', 'cbsa', 'reported_hq_presence', 'log_msa_private_employment']].copy()
    for family in REMOVALS:
        bundle = nested_fit(final_train, family, 'final_development', tuning, inner_audit)
        bundle['calibrators'] = fit_calibrators(bundle, final_train)
        crossfit[family] = bundle['inner_probability']
        final_models[family] = compact(bundle)
    crossfit.to_csv(ROOT/'tables/final_calibration_training.csv.gz', index=False, compression='gzip')
    joblib.dump(final_models, ROOT/'models/final_models.joblib', compress=3)
    selection = json.loads((ROOT/'config/selection_frozen.json').read_text())
    selection['final_C'] = {f: b['C'] for f, b in final_models.items()}
    selection['settings_frozen_utc'] = datetime.now(timezone.utc).isoformat()
    write_json(ROOT/'config/selection_frozen.json', selection)
    assessment_started = datetime.now(timezone.utc).isoformat()
    atl = full[full.cbsa.eq(ATL)]
    atlas = []
    for family, bundle in final_models.items():
        for mode, p in predictions(bundle, atl).items():
            atlas.append(dict(method=family+'_'+mode, observed=int(atl.reported_hq_presence.sum()), expected=float(p.sum()),
                              residual=float(atl.reported_hq_presence.sum()-p.sum()), rate_expected=float(p.sum()/np.exp(atl.log_msa_private_employment.iloc[0])*1e5)))
    save('atlanta_assessment', atlas)
    stability = []
    for row in outer_audit:
        stored = joblib.load(ROOT/f'models/{row["context"]}.joblib')
        for family, bundle in stored['models'].items():
            if family == 'OLD50': continue
            for mode, p in predictions(bundle, atl).items():
                stability.append(dict(partition=row['partition'], fold=row['fold'], method=family+'_'+mode, expected=p.sum()))
    save('atlanta_refit_stability', stability)
    save('tuning_scores', tuning)
    save('inner_split_audit', inner_audit)
    write_json(ROOT/'reports/run_metadata.json', dict(completed_utc=datetime.now(timezone.utc).isoformat(),
               elapsed_seconds=time.perf_counter()-start, outer_splits=len(outer_audit), retained_outer_base_fits=len(outer_audit)*4,
               final_base_fits=3, selected=selected, assessment_started_utc=assessment_started, threads=1,
               probability_rows=49302*len(partition_meta)))
    print(f'Follow-up completed. Frozen development recommendation: {selected}.', flush=True)


if __name__ == '__main__':
    with threadpool_limits(limits=1), warnings.catch_warnings():
        warnings.simplefilter('error', ConvergenceWarning)
        main()

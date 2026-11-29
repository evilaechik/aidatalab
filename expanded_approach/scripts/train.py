"""A small nested logistic comparison: same original tests, additional donors."""
import json
import time
import warnings
from datetime import datetime, timezone

import joblib
import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits

from common import *


def predict_rows(model, test, method, fold):
    p = model.predict_proba(test[SPEC['primary_predictors']])[:, 1]
    return test[['company_id', 'cbsa', 'reported_hq_presence', 'cohort']].assign(probability=p, method=method, fold=fold)


def count_rows(pairs):
    result = pairs.groupby(['method', 'cbsa', 'cohort', 'fold'], as_index=False).agg(observed=('reported_hq_presence', 'sum'), expected=('probability', 'sum'))
    return result


def score_tables(pairs, counts, macro):
    """Keep the original-49 comparison distinct from easier added test economies."""
    focus = read(REPO/'grouping study/reports/oof_metro_predictions.csv')
    focus = focus[focus.method.eq('R1_GLOBAL')].set_index('cbsa').raw_focus_weight
    rates = size_report(counts, macro)
    rows = []
    for method, g in rates.groupby('method', sort=False):
        for population, selected in [('original_49', g.cohort.eq('original')), ('added_50', g.cohort.eq('added')), ('all_available', g.cbsa.notna())]:
            part = g[selected]
            if part.empty: continue
            pr = pairs[pairs.method.eq(method) & pairs.cbsa.isin(part.cbsa)]
            y, p = pr.reported_hq_presence.to_numpy(), pr.probability.to_numpy()
            row = dict(method=method, population=population, metros=len(part),
                       **core.count_metrics(part.observed, part.expected),
                       rate_mae=part.residual_per_100k_jobs.abs().mean(),
                       **{k: v.mean() for k, v in core.probability_losses(y, p).items()})
            if population == 'original_49':
                row['focus_mae'] = np.average(part.residual.abs(), weights=part.cbsa.map(focus))
            rows.append(row)
    save('model_comparison', rows)
    save('size_adjusted_oof', rates)
    bands = []
    for (method, cohort, band), g in rates.groupby(['method', 'cohort', 'size_band']):
        bands.append(dict(method=method, cohort=cohort, size_band=band, metros=len(g),
                          mae=g.residual.abs().mean(), rate_mae=g.residual_per_100k_jobs.abs().mean()))
    save('size_band_comparison', bands)
    return rates, pd.DataFrame(rows)


def paired_comparisons(pairs, rates):
    """Use the same original metros for every paired loss comparison."""
    losses = []
    for (method, code), g in pairs[pairs.cohort.eq('original')].groupby(['method', 'cbsa']):
        count = rates[rates.method.eq(method) & rates.cbsa.eq(code)].iloc[0]
        pl = core.probability_losses(g.reported_hq_presence.to_numpy(), g.probability.to_numpy())
        losses.append(dict(method=method, cbsa=code, mae=abs(count.residual), squared_error=count.residual**2,
                           rate_mae=abs(count.residual_per_100k_jobs), log_loss=pl['log_loss'].mean(), brier=pl['brier'].mean()))
    losses = pd.DataFrame(losses)
    save('paired_metro_losses', losses)
    rows = []
    comparisons = [('EXPANDED_100', 'ORIGINAL_50'), ('EXPANDED_100', 'EMP_ORIGINAL_50'),
                   ('EXPANDED_100', 'EMP_EXPANDED_100'), ('REFRESHED_100', 'REFRESHED_50'),
                   ('REFRESHED_50', 'ORIGINAL_50')]
    for candidate, reference in comparisons:
        a = losses[losses.method.eq(candidate)].set_index('cbsa')
        b = losses[losses.method.eq(reference)].set_index('cbsa')
        if a.empty or b.empty: continue
        assert set(a.index) == set(b.index) and len(a) == 49
        a = a.loc[b.index]
        for metric in ['mae', 'rate_mae', 'log_loss', 'brier']:
            mean, lo, hi = paired_interval(a[metric]-b[metric])
            rows.append(dict(candidate=candidate, reference=reference, metric=metric, difference=mean, ci_low=lo, ci_high=hi,
                             metros_improved=int((a[metric] < b[metric]).sum())))
    return save('paired_comparisons', rows)


def main():
    start = time.perf_counter()
    roster = read(ROOT/'tables/metro_roster.csv')
    inherited = read(ROOT/'tables/expanded_company_metro.csv')
    data_contract = json.loads((ROOT/'config/data_contract.json').read_text())
    # Freeze method definitions and a conservative interpretation before fitting.
    write_json(ROOT/'config/training_contract.json', dict(created_utc=datetime.now(timezone.utc).isoformat(),
               seed=SEED, features=SPEC['primary_predictors'], C=PLAN['logistic_C'], outer_folds=5,
               primary_comparison='EXPANDED_100 minus ORIGINAL_50 on original_49',
               replacement_rule='Recommend expansion only if original-49 MAE is lower and its descriptive paired 95% interval is wholly negative; otherwise retain original pending confirmation.',
               source_preservation='Original 50 retain their exact R1 values; refresh variants are sensitivity controls only.',
               input_hashes={str(p.relative_to(ROOT)): sha(p) for p in [ROOT/'tables/expanded_company_metro.csv', ROOT/'tables/metro_roster.csv']}))
    methods = {'EXPANDED_100': inherited}
    # Skip redundant refresh fits when the 1,700 original predictor cells
    # already reproduce their inherited values within CSV rounding tolerance.
    if data_contract['refreshed_control']:
        refreshed = read(ROOT/'tables/refreshed_company_metro.csv')
        methods.update(REFRESHED_50=refreshed[refreshed.cohort.eq('original')], REFRESHED_100=refreshed)
    attempts, tuning, predictions, baselines, final = [], [], [], [], {}
    for method, frame in methods.items():
        dev = frame[frame.cbsa.ne(ATL)].copy()
        directory = ROOT/'models'/method
        directory.mkdir(parents=True, exist_ok=True)
        for fold in range(5):
            train, test = dev[dev.validation_fold.ne(fold)], dev[dev.validation_fold.eq(fold)]
            assert set(train.cbsa).isdisjoint(test.cbsa) and ATL not in set(train.cbsa)|set(test.cbsa)
            context = method + f'_outer_{fold}'
            with warnings.catch_warnings():
                warnings.simplefilter('error', ConvergenceWarning)
                model, features, params = core.tune_fit('B_logistic', train, SPEC, PLAN, context, tuning)
            predictions.append(predict_rows(model, test, method, fold))
            joblib.dump(dict(pipeline=model, features=features, params=params, training_metros=sorted(train.cbsa.unique())), directory/f'outer_{fold}.joblib', compress=3)
            # Exposure baseline is refitted on exactly the same training metros.
            macro = train.drop_duplicates('cbsa').copy()
            macro['reported_hq_count_2025'] = train.groupby('cbsa').reported_hq_presence.sum().reindex(macro.cbsa).to_numpy()
            test_macro = test.drop_duplicates('cbsa')
            counts, _ = core.baseline(macro, test_macro, 'employment')
            probability = test.cbsa.map(dict(zip(test_macro.cbsa, counts))).to_numpy()/498
            bp = test[['company_id', 'cbsa', 'reported_hq_presence', 'cohort']].assign(probability=probability, method='EMP_'+method, fold=fold)
            baselines.append(bp)
            attempts.append(dict(method=method, fold=fold, C=params['C'], train_metros=train.cbsa.nunique(), test_metros=test.cbsa.nunique(),
                                 train_cbsa=';'.join(sorted(train.cbsa.unique())), test_cbsa=';'.join(sorted(test.cbsa.unique())), status='passed'))
        with warnings.catch_warnings():
            warnings.simplefilter('error', ConvergenceWarning)
            model, features, params = core.tune_fit('B_logistic', dev, SPEC, PLAN, method+'_final', tuning)
        final[method] = (model, params, dev)
        joblib.dump(dict(pipeline=model, features=features, params=params, training_metros=sorted(dev.cbsa.unique())), directory/'final.joblib', compress=3)
        print(f'{method}: five nested outer folds and final development fit completed.', flush=True)
    original = read(ROOT/'reports/original_oof_company_probabilities.csv').assign(method='ORIGINAL_50', cohort='original')
    original_emp = read(R1/'reports/training/r1/oof_company_probabilities.csv')
    original_emp = original_emp[original_emp.model.eq('B_employment')][['company_id', 'cbsa', 'observed', 'probability', 'fold']].rename(columns={'observed': 'reported_hq_presence'}).assign(method='EMP_ORIGINAL_50', cohort='original')
    pairs = save('oof_company_probabilities', pd.concat([original, original_emp, *predictions, *baselines], ignore_index=True))
    counts = save('oof_metro_predictions', count_rows(pairs))
    macro = read(ROOT/'tables/expanded_metro_inputs.csv')
    rates, scores = score_tables(pairs, counts, macro)
    paired = paired_comparisons(pairs, rates)
    comparison = paired[paired.candidate.eq('EXPANDED_100') & paired.reference.eq('ORIGINAL_50') & paired.metric.eq('mae')].iloc[0]
    selected = 'EXPANDED_100' if comparison.difference < 0 and comparison.ci_high < 0 else 'ORIGINAL_50'
    write_json(ROOT/'config/selection_frozen.json', dict(selected=selected, frozen_at_utc=datetime.now(timezone.utc).isoformat(),
               paired_mae_difference=float(comparison.difference), ci_low=float(comparison.ci_low), ci_high=float(comparison.ci_high),
               final_C={m: values[1]['C'] for m, values in final.items()}, atlanta_assessed=False))
    # Atlanta predictions occur only after the geography verdict and final settings freeze.
    assessment_started_utc = datetime.now(timezone.utc).isoformat()
    atl_pairs, atl_counts = [], []
    for method, (model, params, dev) in final.items():
        frame = methods[method]
        test = frame[frame.cbsa.eq(ATL)]
        p = predict_rows(model, test, method, 'atlanta')
        atl_pairs.append(p)
        c = count_rows(p)
        outer_error = rates[rates.method.eq(method) & rates.cohort.eq('original')].residual.abs()
        quantile = min(1, np.ceil((len(outer_error)+1)*.9)/len(outer_error))
        radius = np.quantile(outer_error, quantile, method='higher')
        c['band90_lower'] = np.maximum(0, c.expected-radius)
        c['band90_upper'] = np.minimum(498, c.expected+radius)
        atl_counts.append(c)
    orig = read(R1/'reports/training/atlanta_assessment.csv')
    orig = orig[orig.feature_set.eq('R1') & orig.model.eq('B_logistic')].copy()
    orig['method'], orig['cohort'], orig['fold'] = 'ORIGINAL_50', 'original', 'atlanta'
    atl_counts.append(orig[['method', 'cbsa', 'cohort', 'fold', 'observed', 'expected', 'band90_lower', 'band90_upper']])
    save('atlanta_company_probabilities', pd.concat(atl_pairs, ignore_index=True))
    save('atlanta_assessment', size_report(pd.concat(atl_counts, ignore_index=True), macro))
    save('fit_audit', attempts)
    save('tuning_scores', tuning)
    write_json(ROOT/'reports/training_metadata.json', dict(completed_utc=datetime.now(timezone.utc).isoformat(),
               elapsed_seconds=time.perf_counter()-start, outer_and_final_fits=len(final)*6, threads=1, selected=selected,
               assessment_started_utc=assessment_started_utc,
               probability_target='fixed publisher-selected HQ stock; not relocation or incentive acceptance'))


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        main()

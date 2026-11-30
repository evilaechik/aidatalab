"""Verify saved predictions, group separation, recalibration and source integrity."""
import joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from threadpoolctl import threadpool_limits

from helpers import *


def main():
    checks = []

    def check(name, value):
        checks.append(dict(check=name, passed=bool(value)))
        if not value:
            save('validation_checks', checks)
            raise AssertionError(name)

    contract = json.loads((ROOT/'config/execution_contract.json').read_text())
    check('protocol_unchanged', sha(ROOT/'PROTOCOL.md') == contract['protocol_sha256'])
    for filename, digest in contract['code_hashes'].items():
        check('fitting_code_'+filename, sha(ROOT/'scripts'/filename) == digest)
    for r in read(ROOT/'config/source_snapshot.csv').itertuples():
        check('upstream_unchanged_'+r.path, sha(REPO/r.path) == r.sha256)
    check('analytical_matrix_unchanged', sha(PARENT/'tables/expanded_company_metro.csv') == contract['data_sha256'])
    metadata = read(ROOT/'tables/validation_metros.csv')
    source = read(PARENT/'tables/expanded_company_metro.csv')
    fields = ['company_id', 'cbsa', 'reported_hq_presence', 'cohort', *FEATURES['primary_predictors']]
    matrix = source[fields].merge(metadata[['cbsa', 'region', 'size_band']], on='cbsa', validate='many_to_one')
    dev = matrix[matrix.cbsa.ne(ATL)]
    original = read(upstream.R1/'tables/training_company_hq_development_2025.csv')
    original = original[[c for c in fields if c != 'cohort']].assign(cohort='original')
    original = original.merge(metadata[['cbsa', 'region', 'size_band']], on='cbsa', validate='many_to_one')
    assignments = read(ROOT/'tables/fold_assignments.csv')
    check('seven_complete_partitions', len(assignments) == 99*7 and not assignments.duplicated(['partition', 'cbsa']).any())
    check('Atlanta_never_assigned', ATL not in set(assignments.cbsa))
    wide = read(ROOT/'reports/oof_company_probabilities.csv.gz')
    check('345114_unique_probability_rows', len(wide) == 49302*7 and not wide.duplicated(['partition', 'company_id', 'cbsa']).any())
    check('no_Atlanta_outer_probability', ATL not in set(wide.cbsa))
    target = source.set_index(['company_id', 'cbsa']).reported_hq_presence
    lookup = target.loc[pd.MultiIndex.from_frame(wide[['company_id', 'cbsa']])].to_numpy()
    check('all_targets_preserved', np.array_equal(lookup, wide.reported_hq_presence))
    check('447_positives_each_partition', wide.groupby('partition').reported_hq_presence.sum().eq(447).all())
    methods = [c for c in wide if c not in ['company_id', 'cbsa', 'reported_hq_presence', 'cohort', 'partition', 'fold']]
    check('12_prespecified_methods', len(methods) == 12)
    saved = read(ROOT/'reports/oof_metro_losses.csv')
    for method in methods:
        selected = wide[wide[method].notna()].copy()
        p, y = selected[method].to_numpy(), selected.reported_hq_presence.to_numpy()
        check('valid_probabilities_'+method, np.isfinite(p).all() and ((p > 0) & (p < 1)).all())
        selected['ll'] = -y*np.log(p)-(1-y)*np.log1p(-p)
        selected['bs'] = (y-p)**2
        calculated = selected.groupby(['partition', 'cbsa']).agg(observed=('reported_hq_presence', 'sum'), expected=(method, 'sum'),
                                                                ll=('ll', 'mean'), bs=('bs', 'mean'), n=('ll', 'size'))
        retained = saved[saved.method.eq(method)].set_index(['partition', 'cbsa']).loc[calculated.index]
        check('498_companies_'+method, calculated.n.eq(498).all())
        check('count_reconciliation_'+method, np.allclose(calculated.expected, retained.expected) and np.array_equal(calculated.observed, retained.observed))
        check('count_error_'+method, np.allclose(np.abs(calculated.observed-calculated.expected), retained.mae))
        check('probability_errors_'+method, np.allclose(calculated.ll, retained.log_loss) and np.allclose(calculated.bs, retained.brier))
    outer = read(ROOT/'reports/outer_split_audit.csv')
    outer_sets = {}
    for r in outer.itertuples():
        train, test = set(r.train_cbsa.split(';')), set(r.test_cbsa.split(';'))
        check('outer_split_'+r.context, not train & test and train|test == set(dev.cbsa) and ATL not in train|test)
        outer_sets[r.context] = train
        outer_sets[r.context+'_OLD50'] = set(r.original_train_cbsa.split(';'))
        stored = joblib.load(ROOT/f'models/{r.context}.joblib')
        mapping = assignments[assignments.partition.eq(r.partition)].set_index('cbsa').validation_fold
        for family, bundle in stored['models'].items():
            base = original if family == 'OLD50' else dev
            train_ids = outer_sets[r.context+'_OLD50'] if family == 'OLD50' else train
            query = base[base.cbsa.isin(test)]
            check('saved_training_'+r.context+'_'+family, set(bundle['training_cbsa']) == train_ids)
            expected_fields = specification('FULL' if family == 'OLD50' else family)['primary_predictors']
            check('feature_removal_'+r.context+'_'+family, bundle['features'] == expected_fields)
            for mode, p in predictions(bundle, query).items():
                method = 'OLD50_RAW' if family == 'OLD50' else family+'_'+mode
                subset = wide[(wide.partition == r.partition) & (wide.fold == r.fold)].set_index(['company_id', 'cbsa'])
                expected = subset.loc[pd.MultiIndex.from_frame(query[['company_id', 'cbsa']]), method].to_numpy()
                check('reloaded_'+r.context+'_'+method, np.allclose(p, expected, rtol=0, atol=1e-11))
    check('34_outer_splits', len(outer) == 34)
    for r in read(ROOT/'reports/inner_split_audit.csv').itertuples():
        training, validation = set(r.train_cbsa.split(';')), set(r.validation_cbsa.split(';'))
        allowed = set(dev.cbsa) if r.context == 'final_development' else outer_sets[r.context]
        check('inner_split_'+r.context+'_'+r.family+'_'+str(r.inner_fold),
              not training & validation and training|validation == allowed and ATL not in training|validation)
    for r in read(ROOT/'reports/calibration_training_audit.csv').itertuples():
        check('calibration_rows_'+r.context+'_'+r.family,
              set(r.training_cbsa.split(';')) == outer_sets[r.context] and r.rows == len(outer_sets[r.context])*498)

    # Independently regenerate one outer training OOF vector at its frozen C.
    mapping = assignments[assignments.partition.eq('provided')].set_index('cbsa').validation_fold
    train = dev.assign(validation_fold=dev.cbsa.map(mapping))
    train = train[train.validation_fold.ne(0)].reset_index(drop=True)
    bundle = joblib.load(ROOT/'models/provided_outer_0.joblib')['models']['FULL']
    oof = np.empty(len(train))
    for fold in sorted(train.validation_fold.unique()):
        tr = train[train.validation_fold.ne(fold)]
        mask = train.validation_fold.eq(fold)
        fields, prep, _ = core.model_parts('B_logistic', FEATURES, PLAN)
        model = Pipeline([('preprocess', prep), ('model', core.estimator('B_logistic', {'C': bundle['C']}, PLAN, tr.reported_hq_presence))])
        model.fit(tr[fields], tr.reported_hq_presence)
        oof[mask] = model.predict_proba(train.loc[mask, fields])[:, 1]
    regenerated = fit_calibrators(dict(inner_probability=oof), train)
    for mode, model in regenerated.items():
        actual, expected = model.named_steps['logisticregression'], bundle['calibrators'][mode].named_steps['logisticregression']
        check('outer_calibrator_OOF_fixture_'+mode, np.allclose(actual.coef_, expected.coef_, atol=1e-8) and np.allclose(actual.intercept_, expected.intercept_, atol=1e-8))
    final = joblib.load(ROOT/'models/final_models.joblib')
    crossfit = read(ROOT/'tables/final_calibration_training.csv.gz')
    check('final_calibration_49302_training_rows', len(crossfit) == 49302 and ATL not in set(crossfit.cbsa) and crossfit.reported_hq_presence.sum() == 447)
    atl = matrix[matrix.cbsa.eq(ATL)]
    assessment = read(ROOT/'reports/atlanta_assessment.csv').set_index('method')
    for family, bundle in final.items():
        check('final_99_training_metros_'+family, set(bundle['training_cbsa']) == set(dev.cbsa))
        regenerated = fit_calibrators(dict(inner_probability=crossfit[family].to_numpy()), crossfit)
        for mode, model in regenerated.items():
            actual, expected = model.named_steps['logisticregression'], bundle['calibrators'][mode].named_steps['logisticregression']
            check('final_calibrator_OOF_'+family+'_'+mode, np.allclose(actual.coef_, expected.coef_, atol=1e-8) and np.allclose(actual.intercept_, expected.intercept_, atol=1e-8))
        for mode, p in predictions(bundle, atl).items():
            check('final_Atlanta_reload_'+family+'_'+mode, np.isclose(p.sum(), assessment.loc[family+'_'+mode, 'expected']))
    selection = json.loads((ROOT/'config/selection_frozen.json').read_text())
    run = json.loads((ROOT/'reports/run_metadata.json').read_text())
    check('selection_before_Atlanta', selection['frozen_at_utc'] <= selection['settings_frozen_utc'] < run['assessment_started_utc'])
    check('selected_model_meets_gates', selection['selected'] == 'FULL_RAW' or read(ROOT/'reports/recommendation_gates.csv').set_index('method').loc[selection['selected'], 'eligible'])
    bins = read(ROOT/'reports/calibration_bins.csv')
    global_bins = bins[bins.group_type.eq('all')].groupby(['partition', 'method'])[['n', 'observed']].sum()
    check('calibration_bins_have_expected_row_counts', all(r.n == (24402 if r.Index[1] in ['OLD50_RAW', 'EMP50'] else 49302) for r in global_bins.itertuples()))
    check('calibration_bins_have_expected_positive_counts', all(r.observed == (420 if r.Index[1] in ['OLD50_RAW', 'EMP50'] else 447) for r in global_bins.itertuples()))
    save('validation_checks', checks)
    write_json(ROOT/'reports/validation.json', dict(passed=True, checks=len(checks), upstream_preserved=True,
               calibration_OOF_fixture=True, final_calibrators_reproduced=True, outer_predictions_reproduced=True))
    print(f'Passed {len(checks)} source, leakage, prediction, calibration and numerical checks.', flush=True)


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        main()

"""Independently check joins, source preservation, held-out fits and results.

This does not retrain models or rewrite source-study files. Checks target
scientifically consequential errors: changed labels, leakage, incoherent
permutations, count/probability disagreement and misleading population pooling.
"""
import json

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from common import *
from diagnostics import losses_by_metro


def main():
    checks = []

    def check(name, condition):
        checks.append(dict(check=name, passed=bool(condition)))
        if not condition:
            save('validation_checks', checks)
            raise AssertionError(name)

    roster = read(ROOT/'tables/metro_roster.csv')
    matrix = read(ROOT/'tables/expanded_company_metro.csv')
    macro = read(ROOT/'tables/expanded_metro_inputs.csv')
    old = read(R1/'tables/training_company_metro_hq_2025.csv')
    old_dev = read(R1/'tables/training_company_hq_development_2025.csv')
    check('100_unique_metros', len(roster) == 100 and roster.cbsa.is_unique)
    check('49800_unique_company_metro_pairs', len(matrix) == 49800 and not matrix.duplicated(['company_id', 'cbsa']).any())
    check('498_firms_in_every_metro', matrix.groupby('cbsa').company_id.nunique().eq(498).all())
    check('462_selected_hq_positives', matrix.reported_hq_presence.sum() == 462)
    check('435_original_and_27_added_positives', matrix[matrix.cohort.eq('original')].reported_hq_presence.sum() == 435 and matrix[matrix.cohort.eq('added')].reported_hq_presence.sum() == 27)
    check('31_added_zero_hq_metros', matrix[matrix.cohort.eq('added')].groupby('cbsa').reported_hq_presence.sum().eq(0).sum() == 31)
    check('two_excluded_companies_remain_excluded', set(matrix.company_id) == set(old.company_id))
    check('42_original_predictors_only', len(SPEC['primary_predictors']) == 42 and not set(SPEC['primary_predictors']) & {'cbsa', 'company_id', 'publisher_hq_cbsa', 'reported_hq_presence'})
    a = matrix.set_index(['company_id', 'cbsa']).loc[pd.MultiIndex.from_frame(old[['company_id', 'cbsa']])]
    for field in [*SPEC['primary_predictors'], 'reported_hq_presence', 'validation_fold']:
        expected = old[field].to_numpy()
        actual = a[field].to_numpy()
        equal = np.array_equal(expected, actual) if field in SPEC['categorical_predictors'] else np.allclose(expected, actual, rtol=1e-9, atol=1e-10, equal_nan=True)
        check('preserved_original_'+field, equal)
    check('all_1700_overlap_cells_reproduce', read(ROOT/'reports/overlap_feature_audit.csv').matches.all())
    check('all_100_county_memberships_match', read(ROOT/'reports/geography_audit.csv').county_match.all())
    check('GDP_combination_members_not_allocated_twice', not read(ROOT/'reports/gdp_combination_audit.csv').duplicated(['cbsa', 'bea_combined_area']).any())
    check('no_all_missing_regional_predictor', all(macro[f].notna().any() for f in REGIONAL))
    check('six_explicit_regional_missing_cells', int(macro[REGIONAL].isna().sum().sum()) == 6)
    check('finite_available_predictors', np.isfinite(macro[REGIONAL].to_numpy(float)[macro[REGIONAL].notna().to_numpy()]).all())
    for filename in ['source_snapshot', 'source_registry']:
        for row in read(ROOT/f'config/{filename}.csv').itertuples():
            check('unchanged_'+row.path, sha(REPO/row.path) == row.sha256)
    contract = json.loads((ROOT/'config/training_contract.json').read_text())
    for path, digest in contract['input_hashes'].items():
        check('training_input_'+path, sha(ROOT/path) == digest)
    permutation_contract = json.loads((ROOT/'config/permutation_contract.json').read_text())
    check('frozen_protocol_unchanged', sha(ROOT/'PROTOCOL.md') == permutation_contract['protocol_sha256'])
    pairs = read(ROOT/'reports/oof_company_probabilities.csv')
    counts = read(ROOT/'reports/oof_metro_predictions.csv')
    comparison = read(ROOT/'reports/model_comparison.csv')
    check('no_Atlanta_in_outer_predictions', ATL not in set(pairs.cbsa))
    check('probabilities_inside_unit_interval', pairs.probability.between(0, 1, inclusive='neither').all())
    check('one_prediction_per_method_company_metro', not pairs.duplicated(['method', 'company_id', 'cbsa']).any())
    check('498_probabilities_per_metro', pairs.groupby(['method', 'cbsa']).size().eq(498).all())
    for row in counts.itertuples():
        p = pairs[pairs.method.eq(row.method) & pairs.cbsa.eq(row.cbsa)]
        check(f'count_sum_{row.method}_{row.cbsa}', np.isclose(p.probability.sum(), row.expected) and p.reported_hq_presence.sum() == row.observed)
    for row in comparison.itertuples():
        c = counts[counts.method.eq(row.method)]
        if row.population != 'all_available':
            c = c[c.cohort.eq('original' if row.population == 'original_49' else 'added')]
        p = pairs[pairs.method.eq(row.method) & pairs.cbsa.isin(c.cbsa)]
        check('metric_MAE_'+row.method+'_'+row.population, np.isclose(np.abs(c.observed-c.expected).mean(), row.mae))
        check('metric_RMSE_'+row.method+'_'+row.population, np.isclose(np.sqrt(((c.observed-c.expected)**2).mean()), row.rmse))
        y, probability = p.reported_hq_presence.to_numpy(), p.probability.to_numpy()
        ll = (-y*np.log(probability)-(1-y)*np.log1p(-probability)).mean()
        check('metric_probability_'+row.method+'_'+row.population, np.isclose(ll, row.log_loss) and np.isclose(((y-probability)**2).mean(), row.brier))
    original_p = read(ROOT/'reports/original_oof_company_probabilities.csv').set_index(['company_id', 'cbsa'])
    for row in read(ROOT/'reports/fit_audit.csv').itertuples():
        training, testing = set(row.train_cbsa.split(';')), set(row.test_cbsa.split(';'))
        check(f'whole_metro_split_{row.method}_{row.fold}', not training & testing and ATL not in training|testing)
        bundle = joblib.load(ROOT/f'models/{row.method}/outer_{row.fold}.joblib')
        check(f'saved_training_split_{row.method}_{row.fold}', training == set(bundle['training_metros']))
        test = matrix[matrix.cbsa.isin(testing)]
        actual = bundle['pipeline'].predict_proba(test[SPEC['primary_predictors']])[:, 1]
        saved = pairs[pairs.method.eq(row.method)].set_index(['company_id', 'cbsa']).loc[pd.MultiIndex.from_frame(test[['company_id', 'cbsa']])].probability.to_numpy()
        check(f'reloaded_outer_predictions_{row.method}_{row.fold}', np.allclose(actual, saved, rtol=0, atol=1e-12))
    # Hand-replay the very first regional permutation, independently of the loop.
    test = old_dev[old_dev.validation_fold.eq(0)].copy()
    bundle = joblib.load(ROOT/'models/original/outer_0.joblib')
    before = bundle['pipeline'].predict_proba(test[SPEC['primary_predictors']])[:, 1]
    first = REGIONAL[0]
    unique = test.drop_duplicates('cbsa').set_index('cbsa')
    rng = np.random.default_rng(SEED)
    moved = unique[first].to_numpy()[rng.permutation(len(unique))]
    test[first] = test.cbsa.map(dict(zip(unique.index, moved)))
    interactions(test)
    check('regional_permutation_constant_within_metro', test.groupby('cbsa')[first].nunique().eq(1).all())
    after = bundle['pipeline'].predict_proba(test[SPEC['primary_predictors']])[:, 1]
    delta = losses_by_metro(test, after).count_mae-losses_by_metro(test, before).count_mae
    retained = read(ROOT/'reports/permutation_metro_changes.csv')
    retained = retained[retained.fold.eq(0) & retained.factor.eq(first) & retained['repeat'].eq(0)].set_index('cbsa')
    check('first_permutation_fixture', np.allclose(delta, retained.loc[delta.index].count_mae_increase, atol=1e-12))
    # A company shuffle must preserve one company trait across every metro and
    # update every industry interaction consistently with that moved trait.
    company_fixture = old_dev[old_dev.validation_fold.eq(0)].copy()
    traits = company_fixture.drop_duplicates('company_id').set_index('company_id').company_broad_industry
    moved = traits.to_numpy()[rng.permutation(len(traits))]
    company_fixture['company_broad_industry'] = company_fixture.company_id.map(dict(zip(traits.index, moved)))
    interactions(company_fixture)
    check('company_permutation_constant_across_metros', company_fixture.groupby('company_id').company_broad_industry.nunique().eq(1).all())
    for field, (sectors, regional) in INTERACTIONS.items():
        expected = company_fixture.company_broad_industry.isin(sectors).astype(int)*company_fixture[regional]
        check('recomputed_interaction_'+field, np.allclose(company_fixture[field], expected, equal_nan=True))
    check('43_prespecified_permutation_factors', read(ROOT/'reports/permutation_importance.csv').factor.nunique() == 43)
    check('all_30_repeats_retained', len(read(ROOT/'reports/permutation_metro_changes.csv')) == 49*43*30)
    final = joblib.load(ROOT/'models/EXPANDED_100/final.joblib')
    tuning = read(ROOT/'reports/tuning_scores.csv')
    check('18_nested_candidate_score_rows', len(tuning) == 18)
    for r in read(ROOT/'reports/fit_audit.csv').itertuples():
        candidates = tuning[tuning.context.eq(r.method+f'_outer_{r.fold}')].sort_values(['mae', 'rmse', 'candidate'])
        check(f'nested_C_selection_{r.fold}', json.loads(candidates.iloc[0].params)['C'] == r.C)
    check('99_final_training_metros_exclude_Atlanta', len(final['training_metros']) == 99 and ATL not in final['training_metros'])
    atl = matrix[matrix.cbsa.eq(ATL)]
    p = final['pipeline'].predict_proba(atl[SPEC['primary_predictors']])[:, 1]
    assessment = read(ROOT/'reports/atlanta_assessment.csv')
    expected = assessment[assessment.method.eq('EXPANDED_100')].expected.iloc[0]
    check('reloaded_Atlanta_prediction', np.isclose(p.sum(), expected, atol=1e-12))
    selection = json.loads((ROOT/'config/selection_frozen.json').read_text())
    metadata = json.loads((ROOT/'reports/training_metadata.json').read_text())
    check('selection_precedes_Atlanta_assessment', selection['frozen_at_utc'] < metadata['assessment_started_utc'])
    lineage_path = ROOT/'tables/regional_feature_lineage.csv'
    if lineage_path.exists():
        lineage = read(lineage_path)
        check('3400_unique_lineage_cells', len(lineage) == 3400 and not lineage.duplicated(['cbsa', 'feature']).any())
        wide = lineage.pivot(index='cbsa', columns='feature', values='value').loc[macro.cbsa, REGIONAL]
        check('lineage_reproduces_every_regional_value', np.allclose(wide, macro[REGIONAL], equal_nan=True))
        check('34_dictionary_entries', set(read(ROOT/'tables/regional_feature_dictionary.csv').feature_name) == set(REGIONAL))
    save('validation_checks', checks)
    write_json(ROOT/'reports/validation.json', dict(passed=True, checks=len(checks), source_studies_unchanged=True))
    print(f'Passed {len(checks)} data, numerical, provenance and model-reload checks.', flush=True)


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        main()

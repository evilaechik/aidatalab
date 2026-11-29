"""Independent reconciliations of source preservation, diagnostics and scenarios."""
import math
import re
from html.parser import HTMLParser

import joblib
from threadpoolctl import threadpool_limits

from application_common import *


def main():
    checks = []
    def check(name, passed, detail=''):
        checks.append(dict(check=name, passed=bool(passed), detail=detail))

    snapshot = read(ROOT/'config/application_input_snapshot.csv')
    for r in snapshot.itertuples():
        check('unchanged:'+r.path, (REPO/r.path).exists() and sha(REPO/r.path)==r.sha256)
    contract = json.loads((ROOT/'config/application_diagnostics.json').read_text())
    run = json.loads((ROOT/'reports/application_diagnostics_run.json').read_text())
    build = json.loads((ROOT/'reports/application_build.json').read_text())
    check('protocol_frozen_across_diagnostics_build', contract['protocol_sha256']==run['protocol_sha256']==build['protocol_sha256']==sha(ROOT/'APPLICATION_PROTOCOL.md'))
    check('no_refitting', run['fitted_models']==0 and contract['retrained_models']==0)
    specs = diagnostic_specs()
    check('ten_nonoverlapping_domains', len(specs[:10])==10 and len(set(f for s in specs[:10] for f in s['fields']))==38 and sum(len(s['fields']) for s in specs[:10])==38)
    check('no_independent_interaction_weights', not set(benchmark.INTERACTIONS).intersection(f for s in specs for f in s['fields']))
    check('48_source_and_domain_signals', len(specs)==48)
    replay = read(ROOT/'reports/signal_replay.csv')
    check('34_saved_outer_fits_reproduced', len(replay)==34 and replay.max_probability_discrepancy.max()<1e-10)
    changes = read(ROOT/'reports/signal_metro_changes.csv')
    check('complete_seven_partition_metro_diagnostics', len(changes)==48*99*7 and not changes.duplicated(['partition','cbsa','signal_id']).any())
    check('atlanta_never_held_out_diagnostic_input', ATL not in set(changes.cbsa))
    check('raw_negative_importances_retained', changes.count_mae.min()<0)
    signals = read(ROOT/'reports/predictive_signals.csv')
    check('all_population_summaries', len(signals)==48*3 and set(signals.population)=={'original49','added50','all99'})
    for row in signals.itertuples():
        subset = changes[changes.signal_id.eq(row.signal_id) & changes.partition.isin(REPEATS)]
        if row.population != 'all99': subset = subset[subset.cohort.eq('original' if row.population=='original49' else 'added')]
        # Verify mean of losses per metro, not probabilities, then repeated layouts.
        per_metro = subset.pivot(index='cbsa', columns='partition', values='count_mae').mean(axis=1)
        means = per_metro.to_numpy()
        rng = np.random.default_rng(SEED)
        lo,hi = np.quantile(means[rng.integers(len(means),size=(2000,len(means)))].mean(axis=1),[.025,.975])
        check('independent_summary:'+row.population+':'+row.signal_id,
              len(means)==row.metros and np.allclose([means.mean(),lo,hi],[row.count_mae,row.count_mae_low,row.count_mae_high],atol=1e-12,rtol=1e-10))
        check('split_signs:'+row.population+':'+row.signal_id,
              (subset.groupby('partition').count_mae.mean()>1e-12).sum()==row.positive_partitions)
    # A complete company-bundle shuffle changes attribution to firms, not counts.
    company = signals[signals.signal_id.eq('G02')]
    check('company_joint_count_invariance', company.count_mae.abs().max()<1e-12 and company.positive_partitions.eq(0).all())

    # Independently reconstruct the first regional domain shuffle and losses with
    # manual NumPy aggregation, rather than reusing the production loss helper.
    full = read(EXPANDED/'tables/expanded_company_metro.csv')
    folds = read(CALIBRATION/'tables/fold_assignments.csv')
    mapping = folds[folds.partition.eq('provided')].set_index('cbsa').validation_fold
    test = full[full.cbsa.ne(ATL) & full.cbsa.map(mapping).eq(0)].copy().reset_index(drop=True)
    outer = joblib.load(CALIBRATION/'models/provided_outer_0.joblib')
    model = outer['models']['FULL']['pipeline']
    check('fixture_split_separation', set(test.cbsa)==set(outer['test_cbsa']) and set(test.cbsa).isdisjoint(outer['models']['FULL']['training_cbsa']))
    unique = test.drop_duplicates('cbsa').set_index('cbsa')
    perm = np.random.default_rng(SEED).permutation(len(unique))
    altered = test.copy()
    for field in specs[0]['fields']:
        lookup = dict(zip(unique.index,unique[field].to_numpy()[perm]))
        altered[field] = altered.cbsa.map(lookup)
    # Independent rebuild of all interaction definitions.
    for interaction,(sectors,field) in benchmark.INTERACTIONS.items():
        altered[interaction] = np.where(altered.company_broad_industry.isin(sectors),altered[field],0)
    before = model.predict_proba(test[FEATURES])[:,1]
    after = model.predict_proba(altered[FEATURES])[:,1]
    retained = read(ROOT/'reports/signal_first_shuffle.csv').set_index('cbsa')
    for code,indices in test.groupby('cbsa').groups.items():
        ids = np.asarray(list(indices))
        y = test.loc[ids,'reported_hq_presence'].to_numpy()
        def losses(p):
            p = np.clip(p,1e-15,1-1e-15)
            return np.array([-(y*np.log(p)+(1-y)*np.log(1-p)).mean(), ((y-p)**2).mean(), abs(y.sum()-p.sum()), abs(y.sum()-p.sum())/np.exp(test.loc[ids[0],'log_msa_private_employment'])*1e5])
        actual = losses(after[ids])-losses(before[ids])
        check('independent_shuffle_fixture:'+code,np.allclose(actual,retained.loc[code,['log_loss','brier','count_mae','rate_mae']].to_numpy(dtype=float),atol=1e-11,rtol=1e-9))

    cfg = json.loads((ROOT/'config/pathways.json').read_text())
    evidence = json.loads((ROOT/'sources/application_evidence.json').read_text())
    table = read(ROOT/'tables/incentive_direction_recommendations.csv')
    check('23_unique_scoped_pathways', len(table)==23 and table.pathway_id.is_unique)
    check('all_17_programs_accounted_for', set(table.program_id)=={f'P{i:02}' for i in range(1,18)})
    source_ids = set(read(ROOT/'sources/application_sources.csv').source_id)
    record_ids = {r['record_id'] for r in evidence['evidence_records']}
    for row in table.itertuples():
        check('source_references:'+row.pathway_id,set(row.sources.split(';')).issubset(source_ids))
        refs = set(str(row.evidence_ids).split(';')) if pd.notna(row.evidence_ids) else set()
        check('evidence_references:'+row.pathway_id,refs.issubset(record_ids))
        check('eight_rubric_dimensions:'+row.pathway_id,all(str(getattr(row,d)) in ['0','1','2','3','U'] for d in cfg['dimension_order']))
        if row.estimate_status == 'unestimated':
            check('unknown_not_zero:'+row.pathway_id,all(pd.isna(getattr(row,c)) for c in ['feasibility_low','feasibility_base','feasibility_high','score_low','score_base','score_high']))
        check('no_invented_rank:'+row.pathway_id,pd.isna(row.rank_min) and pd.isna(row.rank_max) and pd.isna(row.top_three_frequency))
    check('one_labeled_numerical_scenario', table.feasibility_base.notna().sum()==1 and table.loc[table.feasibility_base.notna(),'estimate_status'].eq('government_assumption_scenario').all())
    check('no_certified_empirical_weights', build['empirical_numerical_weights']==0)
    check('no_overstated_supported_recommendations', not table.recommendation_status.eq('Supported direction').any())
    check('specific_failed_gates_only', set(table.loc[table.eligibility_gate.astype(str).eq('0'),'pathway_id'])=={'L08','L19','R01','R02','R03','R04'})

    scales = read(ROOT/'tables/reference_scales.csv').set_index('factor')
    metro = full[full.cbsa.ne(ATL)].drop_duplicates('cbsa')
    for r in scales.itertuples():
        vector = metro[r.Index].dropna().to_numpy()
        independent = np.sqrt(((vector-vector.mean())**2).sum()/len(vector))
        check('unique_metro_scale:'+r.Index, len(vector)==r.n and np.isclose(independent,r.reference_sd,atol=1e-12))
    jtc = table[table.pathway_id.eq('L12')].iloc[0]
    p = cfg['scenario_parameters']
    pv = sum(3500/(1.03**i) for i in range(1,6))
    n = int(900000//pv)
    check('independent_discrete_credit_capacity',jtc.credited_job_capacity==n and np.isclose(jtc.public_cost_pv_2026_usd,n*pv+100000) and jtc.public_cost_pv_2026_usd<=1000000 and (n+1)*pv+100000>1000000)
    for label,add in [('low',0),('base',.05),('high',.114)]:
        dx = n*add
        reference = scales.loc['log_msa_private_employment','reference_sd']
        f = abs(np.log((jtc.raw_baseline+dx)/jtc.raw_baseline))/reference
        check('independent_scenario_units:'+label,np.isclose(jtc['delta_raw_'+label],dx) and np.isclose(jtc['feasibility_'+label],f,atol=1e-14) and np.isclose(jtc['score_'+label],max(0,jtc.predictive_signal)*f,atol=1e-14))
    grid = read(ROOT/'reports/planning_scenarios.csv')
    check('243_explicit_grid_cases',len(grid)==243 and not grid.duplicated(['discount_rate','horizon_years','additionality','msa_capture','persistence']).any())
    check('full_five_year_liability_at_all_horizons',all(g.public_cost_pv.nunique()==1 for _,g in grid.groupby('discount_rate')))
    check('grid_budget_and_zero_cases',grid.public_cost_pv.le(1e6).all() and grid.loc[grid.msa_capture.eq(0)|grid.persistence.eq(0)|grid.additionality.eq(0),'delta_jobs'].eq(0).all())
    check('grid_ranks_suppressed',grid.rank_min.isna().all() and grid.rank_max.isna().all())
    coverage = read(ROOT/'tables/application_factor_coverage.csv')
    check('all42_inputs_reviewed',len(coverage)==42 and set(coverage.feature)==set(FEATURES))
    capacity = read(ROOT/'reports/capacity_illustrations.csv')
    check('capacity_not_effect',len(capacity)==2 and table[table.pathway_id.isin(capacity.pathway_id)].feasibility_base.isna().all())
    for r in capacity.itertuples():
        numerator = r.baseline_occupied_computer_jobs
        denom = numerator/r.published_jobs_per_1000*1000
        delta = (numerator+150)/(denom+150)*1000-numerator/denom*1000
        check('independent_occupation_ratio:'+r.pathway_id,np.isclose(delta,r.if_all_net_new_jobs_delta_intensity,atol=1e-12) and denom>2.8e6)
    check('raw_government_pdf_preserved',(ROOT/'sources/raw/georgia_jtc_2022.pdf').read_bytes().startswith(b'%PDF'))

    # Check rendered table structure, not merely whether an HTML file exists.
    class TableParser(HTMLParser):
        def __init__(self): super().__init__(); self.rows=0; self.headers=0; self.ids=set()
        def handle_starttag(self,tag,attrs):
            attrs=dict(attrs)
            if tag=='tr' and 'data-status' in attrs: self.rows+=1
            if tag=='th': self.headers+=1
            if 'id' in attrs:self.ids.add(attrs['id'])
    markup=(ROOT/'reports/incentive_direction_recommendations.html').read_text()
    parser=TableParser(); parser.feed(markup)
    check('html_full_review_table',parser.rows==23 and parser.headers==7 and 'query' in parser.ids and 'status' in parser.ids)
    for sid in {s for r in table.sources for s in r.split(';')}:
        check('html_source_anchor:'+sid,'source-'+sid in parser.ids)
    for target in re.findall(r'href="([^"]+)"',markup):
        if not target.startswith(('http','#')):
            check('html_local_link:'+target,(ROOT/'reports'/target).resolve().exists())
    save('application_validation_checks',checks)
    failed=[r for r in checks if not r['passed']]
    write_json(ROOT/'reports/application_validation.json',dict(passed=not failed,checks=len(checks),failed=failed,
               existing_artifacts_checked=len(snapshot),new_fits=0,scope='Computational/source integrity, not causal effectiveness or independent expert review'))
    # Manifest only the newly created application files, never rebaseline sources.
    original=set(snapshot.path)
    files=[p for p in ROOT.rglob('*') if p.is_file() and str(p.relative_to(REPO)) not in original and p.name!='application_manifest.csv' and '__pycache__' not in p.parts]
    save('application_manifest',[dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(files)])
    if failed:
        raise AssertionError(f'{len(failed)} failed checks: {failed[:5]}')
    print(f'Application verified: {len(checks)} checks; {len(snapshot)} prior artifacts unchanged.',flush=True)


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        main()

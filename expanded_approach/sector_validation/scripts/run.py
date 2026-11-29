"""Sector diagnostics from saved held-out predictions and isolated label refits.

Run diagnostics first, then sensitivities. No original artifact is overwritten.
"""
import json
import re
import time
from pathlib import Path

from local import *


def taxonomy_audit(cohort):
    """Use the historical ranking payload, not today's company pages."""
    html = (REPO/'Artem/data/big_business_presence/raw_inputs/fortune_2025_ranking_page.html').read_text()
    payload = json.loads(re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', html, re.S)[1])
    items = payload['props']['pageProps']['franchiseSearch']['items']
    source = pd.DataFrame([dict(fortune_slug=x['slug'].strip('/').split('/')[-1],
                                ranking_name=x['name'], ranking_sector=x['data']['Sector'],
                                ranking_industry=x['data']['Industry']) for x in items])
    work = cohort.merge(source, on='fortune_slug', how='left', validate='one_to_one')
    work['sector_agrees'] = work[SECTOR].eq(work.ranking_sector)
    work['industry_agrees'] = work.industry.eq(work.ranking_industry)
    return save('taxonomy_audit', work[['company_id', 'company', 'fortune_slug', SECTOR, 'industry',
                                       'ranking_name', 'ranking_sector', 'ranking_industry',
                                       'sector_agrees', 'industry_agrees']])


def sector_diagnostics(matrix, cohort, metros):
    """Every sector has every held-out metro, including real zero counts."""
    oof = read(CAL/'reports/oof_company_probabilities.csv.gz')
    oof = oof.merge(cohort[['company_id', SECTOR]], on='company_id', validate='many_to_one')
    y, p = oof.reported_hq_presence.to_numpy(), oof.FULL_RAW.to_numpy()
    losses = h.core.probability_losses(y, p)
    work = oof[['partition', 'fold', 'cbsa', 'cohort', SECTOR]].assign(
        observed=y, expected=p, log_loss=losses['log_loss'], brier=losses['brier'])
    grouped = work.groupby(['partition', 'fold', 'cbsa', 'cohort', SECTOR], as_index=False).agg(
        observed=('observed', 'sum'), expected=('expected', 'sum'),
        log_loss=('log_loss', 'mean'), brier=('brier', 'mean'))
    # Baselines learn the sector prevalence from outer training metros only.
    audit = read(CAL/'reports/outer_split_audit.csv')
    jobs = metros.set_index('cbsa').private_jobs_2024
    base_rows = []
    sectors = sorted(cohort[SECTOR].unique())
    for a in audit.itertuples():
        train_metros = a.train_cbsa.split(';')
        counts = matrix[matrix.cbsa.isin(train_metros)].groupby(SECTOR).reported_hq_presence.sum()
        for cbsa in a.test_cbsa.split(';'):
            for sector in sectors:
                total = int(counts.get(sector, 0))
                base_rows.append(dict(partition=a.partition, fold=a.fold, cbsa=cbsa,
                                      company_broad_industry=sector,
                                      sector_emp=total/jobs.loc[train_metros].sum()*jobs.loc[cbsa],
                                      sector_mean=total/len(train_metros)))
    grouped = grouped.merge(pd.DataFrame(base_rows), on=['partition','fold','cbsa',SECTOR], validate='one_to_one')
    for name in ['expected', 'sector_emp', 'sector_mean']:
        grouped[name+'_mae'] = (grouped.observed-grouped[name]).abs()
        grouped[name+'_squared_error'] = (grouped.observed-grouped[name])**2
    grouped['zero_mae'] = grouped.observed
    grouped['residual'] = grouped.observed-grouped.expected
    save('oof_sector_metro', grouped)
    ordinary = grouped[grouped.partition.ne('region_block')]
    columns = ['observed','expected','log_loss','brier','sector_emp','sector_mean','zero_mae',
               'expected_mae','expected_squared_error','sector_emp_mae','sector_emp_squared_error',
               'sector_mean_mae','sector_mean_squared_error','residual']
    mean = ordinary.groupby(['cbsa','cohort',SECTOR], as_index=False)[columns].mean()
    save('repeat_mean_sector_metro', mean)
    rows = []
    for population, members in [('original49', ['original']), ('added50', ['added']), ('all99', ['original','added'])]:
        for sector in sectors:
            s = mean[mean.cohort.isin(members) & mean[SECTOR].eq(sector)]
            delta, low, high = h.paired_interval(s.expected_mae-s.sector_emp_mae)
            repetitions = ordinary[ordinary.cohort.isin(members) & ordinary[SECTOR].eq(sector)]
            scores = repetitions.groupby('partition')[['expected_mae','sector_emp_mae']].mean()
            stress = grouped[grouped.partition.eq('region_block') & grouped.cohort.isin(members) & grouped[SECTOR].eq(sector)]
            rows.append(dict(population=population, company_broad_industry=sector,
                             candidate_firms=int(cohort[SECTOR].eq(sector).sum()),
                             metros=len(s), observed=int(round(s.observed.sum())), positive_metros=int(s.observed.gt(0).sum()),
                             expected=float(s.expected.sum()), mae=s.expected_mae.mean(),
                             rmse=np.sqrt(s.expected_squared_error.mean()),
                             sector_emp_mae=s.sector_emp_mae.mean(), sector_emp_rmse=np.sqrt(s.sector_emp_squared_error.mean()),
                             sector_mean_mae=s.sector_mean_mae.mean(), zero_mae=s.zero_mae.mean(),
                             delta_mae=delta, delta_ci_low=low, delta_ci_high=high,
                             wins_of_6=int(scores.expected_mae.lt(scores.sector_emp_mae).sum()),
                             log_loss=s.log_loss.mean(), brier=s.brier.mean(),
                             region_mae=stress.expected_mae.mean(), region_sector_emp_mae=stress.sector_emp_mae.mean()))
    summary = save('sector_validation_summary', rows)
    # Retained refits have no Atlanta labels in their training data.
    atlanta = matrix[matrix.cbsa.eq(ATL)].reset_index(drop=True)
    refits = []
    for path in sorted((CAL/'models').glob('*_outer_*.joblib')):
        bundle = joblib.load(path)
        for family in ['FULL', 'NO_RATES']:
            model = bundle['models'][family]
            prob = model['pipeline'].predict_proba(atlanta[model['features']])[:,1]
            temp = atlanta[['company_id',SECTOR,'reported_hq_presence']].assign(expected=prob)
            for sector, group in temp.groupby(SECTOR):
                refits.append(dict(partition=bundle['partition'], fold=bundle['fold'], family=family,
                                   company_broad_industry=sector, expected=group.expected.sum(),
                                   observed=int(group.reported_hq_presence.sum())))
    stability = save('atlanta_sector_refits', refits)
    final = joblib.load(CAL/'models/final_models.joblib')
    contributions = atlanta[['company_id',SECTOR,'reported_hq_presence']].copy()
    for family in ['FULL','NO_RATES','NO_MANAGEMENT']:
        model = final[family]
        contributions[family] = model['pipeline'].predict_proba(atlanta[model['features']])[:,1]
    contributions = contributions.merge(cohort[['company_id','company','industry','publisher_reported_location',
                                                'publisher_hq_cbsa']], on='company_id', validate='one_to_one')
    save('atlanta_company_contributions', contributions.sort_values('FULL', ascending=False))
    # Each metro contributes one worst-across-repeat error to the radius.
    radii = ordinary[ordinary.cohort.eq('original')].assign(abs_error=lambda x:x.residual.abs()).groupby(
        ['cbsa',SECTOR]).abs_error.max().groupby(SECTOR).quantile(.95)
    atlrows = []
    for sector, group in contributions.groupby(SECTOR):
        actual, expected = int(group.reported_hq_presence.sum()), group.FULL.sum()
        s = stability[stability.family.eq('FULL') & stability[SECTOR].eq(sector)]
        ordinary_fits = s[s.partition.ne('region_block')].expected
        regional_fits = s[s.partition.eq('region_block')].expected
        validation = summary[summary.population.eq('original49') & summary[SECTOR].eq(sector)].iloc[0]
        radius = radii.loc[sector]
        lower, upper = max(0,expected-radius), expected+radius
        negative_stable = float(ordinary_fits.gt(actual).mean())
        support = bool(validation.observed>=10 and validation.positive_metros>=5)
        better = bool(validation.delta_ci_high<0)
        beyond = bool(actual<lower)
        atlrows.append(dict(company_broad_industry=sector, observed=actual, expected=expected, residual=actual-expected,
                            expected_no_rates=group.NO_RATES.sum(), expected_no_management=group.NO_MANAGEMENT.sum(),
                            ordinary_min=ordinary_fits.min(), ordinary_max=ordinary_fits.max(),
                            regional_min=regional_fits.min(), regional_max=regional_fits.max(),
                            negative_gap_fraction=negative_stable, regional_negative_fraction=float(regional_fits.gt(actual).mean()),
                            empirical_error_radius95=radius, empirical_lower95=lower, empirical_upper95=upper,
                            enough_support=support, better_than_sector_emp=better, below_error_envelope=beyond,
                            investigation_ready=bool(support and better and negative_stable>=.9 and beyond)))
    save('atlanta_sector_assessment', atlrows)
    return contributions


def review_population(cohort, contributions):
    """State exactly which records received which level of review."""
    local = set(contributions.loc[contributions.reported_hq_presence.eq(1),'company_id'])
    top = set(contributions.head(10).company_id)
    flags = {'f2025_136','f2025_166','f2025_179','f2025_401','f2025_407','f2025_416',
             'f2025_104','f2025_101','f2025_002'}
    selected = cohort[cohort.company_id.isin(local|top|flags)].copy()
    selected['atlanta_observed_review'] = selected.company_id.isin(local)
    selected['top10_expected_review'] = selected.company_id.isin(top)
    selected['special_role_or_taxonomy_review'] = selected.company_id.isin(flags)
    save('review_population', selected[['company_id','company','industry',SECTOR,'publisher_reported_location',
                                       'publisher_hq_cbsa','atlanta_observed_review','top10_expected_review',
                                       'special_role_or_taxonomy_review']], 'tables')
    # Descriptive subgroups preserve the original 21-sector classification.
    rows = []
    for industry, group in contributions.groupby('industry'):
        rows.append(dict(industry=industry, candidate_firms=len(group), observed=int(group.reported_hq_presence.sum()),
                         expected=group.FULL.sum(), sectors=';'.join(sorted(group[SECTOR].unique()))))
    save('atlanta_industry_descriptive', rows)


def sensitivities(matrix, metros):
    """Full nested retuning for each supplied-split scenario; no Atlanta training."""
    audit = read(CAL/'reports/outer_split_audit.csv')
    audit = audit[audit.partition.eq('provided')]
    scenarios = ['EXCLUDE_BLOCK','QVC_LATER_2025','GUIDEWELL_HEALTH_SECTOR','JOINT']
    tuning, inner_audit, outputs, atlrows, sectors, changes = [], [], [], [], [], []
    for scenario in scenarios:
        frame = matrix.copy()
        if scenario in ['EXCLUDE_BLOCK','JOINT']:
            frame = frame[frame.company_id.ne('f2025_179')].copy()
            changes.append(dict(scenario=scenario, company_id='f2025_179', field='candidate_roster', before='included', after='excluded all metros'))
        if scenario in ['QVC_LATER_2025','JOINT']:
            mask = frame.company_id.eq('f2025_416')
            frame.loc[mask,'publisher_hq_cbsa'] = '37980'
            frame.loc[mask,'reported_hq_presence'] = frame.loc[mask,'cbsa'].eq('37980').astype(int)
            changes.append(dict(scenario=scenario, company_id='f2025_416', field='publisher_hq_cbsa', before='19740', after='37980'))
        if scenario in ['GUIDEWELL_HEALTH_SECTOR','JOINT']:
            assert set(frame.loc[frame.company_id.eq('f2025_136'),SECTOR]) == {'Financials'}
            frame.loc[frame.company_id.eq('f2025_136'), SECTOR] = 'Health Care'
            changes.append(dict(scenario=scenario, company_id='f2025_136', field=SECTOR, before='Financials', after='Health Care'))
        frame = h.upstream.interactions(frame)
        probabilities = []
        for a in audit.itertuples():
            train = frame[frame.cbsa.isin(a.train_cbsa.split(';'))].reset_index(drop=True)
            test = frame[frame.cbsa.isin(a.test_cbsa.split(';'))].reset_index(drop=True)
            bundle = h.nested_fit(train, 'FULL', scenario+'_outer_'+str(a.fold), tuning, inner_audit)
            pred = bundle['pipeline'].predict_proba(test[bundle['features']])[:,1]
            out = test[['company_id','cbsa',SECTOR,'reported_hq_presence']].assign(probability=pred, fold=a.fold, scenario=scenario)
            probabilities.append(out)
            bundle.pop('inner_probability')
            joblib.dump(bundle, ROOT/'models'/f'{scenario}_outer_{a.fold}.joblib', compress=3)
        oof = pd.concat(probabilities, ignore_index=True)
        oof['cohort'] = oof.cbsa.map(metros.set_index('cbsa').cohort)
        for population, members in [('original49',['original']),('added50',['added']),('all99',['original','added'])]:
            selection = oof[oof.cohort.isin(members)]
            counts = selection.groupby('cbsa')[['reported_hq_presence','probability']].sum()
            scores = h.core.count_metrics(counts.reported_hq_presence,counts.probability)
            outputs.append(dict(scenario=scenario,population=population,candidate_firms=frame.company_id.nunique(),**scores))
        save('sensitivity_oof_'+scenario,oof)
        train = frame[frame.cbsa.ne(ATL)].reset_index(drop=True)
        test = frame[frame.cbsa.eq(ATL)].reset_index(drop=True)
        model = h.nested_fit(train,'FULL',scenario+'_final',tuning,inner_audit)
        pred = model['pipeline'].predict_proba(test[model['features']])[:,1]
        test = test.assign(expected=pred)
        atlrows.append(dict(scenario=scenario,observed=int(test.reported_hq_presence.sum()),expected=float(pred.sum()),C=model['C']))
        for sector,g in test.groupby(SECTOR):
            sectors.append(dict(scenario=scenario,company_broad_industry=sector,observed=int(g.reported_hq_presence.sum()),expected=float(g.expected.sum())))
        model.pop('inner_probability')
        joblib.dump(model, ROOT/'models'/f'{scenario}_final.joblib',compress=3)
        print('Completed sensitivity:', scenario, flush=True)
    save('sensitivity_scores',outputs)
    save('sensitivity_atlanta',atlrows)
    save('sensitivity_atlanta_sector',sectors)
    save('sensitivity_changes',changes,'tables')
    save('sensitivity_tuning',tuning)
    save('sensitivity_inner_audit',inner_audit)


if __name__ == '__main__':
    start = time.monotonic()
    for folder in ['config','reports','tables','models']: (ROOT/folder).mkdir(parents=True,exist_ok=True)
    snapshot()
    matrix = read(PARENT/'tables/expanded_company_metro.csv')
    cohort = read(REPO/'study_1/expanded_500/tables/company_cohort_500.csv')
    metros = read(CAL/'tables/validation_metros.csv')
    taxonomy_audit(cohort)
    contributions = sector_diagnostics(matrix,cohort[cohort.company_id.isin(matrix.company_id.unique())],metros)
    review_population(cohort,contributions)
    print('Completed sector diagnostics',flush=True)
    sensitivities(matrix,metros)
    (ROOT/'reports/run_metadata.json').write_text(json.dumps(dict(elapsed_seconds=time.monotonic()-start,ordinary_partitions=6,
        regional_partitions=1,primary_metros=49,sectors=21,sensitivity_outer_fits=20,sensitivity_final_fits=4),indent=2)+'\n')

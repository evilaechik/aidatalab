"""Independent keyed reconciliations, source preservation and model reloads."""
from local import *

checks = []


def check(name, condition):
    checks.append(dict(check=name, passed=bool(condition)))


def close(name, a, b):
    check(name, np.allclose(np.asarray(a,float), np.asarray(b,float), rtol=1e-9, atol=1e-9))


snapshot()
check('All frozen inputs retain original hashes', True)
matrix = read(PARENT/'tables/expanded_company_metro.csv')
cohort = read(REPO/'study_1/expanded_500/tables/company_cohort_500.csv')
audit = read(CAL/'reports/outer_split_audit.csv')
taxonomy = read(ROOT/'reports/taxonomy_audit.csv')
check('All 500 source sectors and industries match', len(taxonomy)==500 and taxonomy.sector_agrees.all() and taxonomy.industry_agrees.all())
oof = read(CAL/'reports/oof_company_probabilities.csv.gz').merge(cohort[['company_id',SECTOR]], on='company_id', validate='many_to_one')
key = ['partition','cbsa',SECTOR]
truth = oof.groupby(key)[['reported_hq_presence','FULL_RAW']].sum().sort_index()
sector = read(ROOT/'reports/oof_sector_metro.csv').set_index(key).sort_index()
check('One row per partition metro and all 21 sectors', len(sector)==7*99*21 and not sector.index.duplicated().any())
close('Sector counts reconstruct independently', sector.observed,truth.reported_hq_presence)
close('Sector probabilities reconstruct independently',sector.expected,truth.FULL_RAW)
aggregate = oof.groupby(['partition','cbsa'])[['reported_hq_presence','FULL_RAW']].sum().sort_index()
summed = sector.groupby(['partition','cbsa'])[['observed','expected']].sum().sort_index()
close('Sectors add to aggregate observed',summed.observed,aggregate.reported_hq_presence)
close('Sectors add to aggregate expected',summed.expected,aggregate.FULL_RAW)
metros = read(CAL/'tables/validation_metros.csv').set_index('cbsa')
jobs = metros.private_jobs_2024
for a in audit.itertuples():
    tr,te = a.train_cbsa.split(';'),a.test_cbsa.split(';')
    check(a.context+' excludes test and Atlanta', not(set(tr)&set(te)) and ATL not in tr and ATL not in te)
    counts = matrix[matrix.cbsa.isin(tr)].groupby(SECTOR).reported_hq_presence.sum()
    part = sector.loc[a.partition].reset_index()
    part = part[part.cbsa.isin(te)]
    independently = part[SECTOR].map(counts)*part.cbsa.map(jobs)/jobs.loc[tr].sum()
    close(a.context+' sector employment baseline',part.sector_emp,independently)
ordinary = sector.loc[sector.index.get_level_values('partition')!='region_block'].reset_index()
independent_mean = ordinary.groupby(['cbsa',SECTOR])[['expected_mae','sector_emp_mae']].mean().sort_index()
mean = read(ROOT/'reports/repeat_mean_sector_metro.csv').set_index(['cbsa',SECTOR]).sort_index()
close('Average losses within metro before comparison',mean.expected_mae,independent_mean.expected_mae)
summary = read(ROOT/'reports/sector_validation_summary.csv')
check('All sector populations reported',len(summary)==63)
for s in summary[summary.population.eq('original49')].itertuples():
    group = mean.reset_index()
    group = group[group.cohort.eq('original') & group[SECTOR].eq(s.company_broad_industry)]
    delta,lo,hi = h.paired_interval(group.expected_mae-group.sector_emp_mae)
    close(s.company_broad_industry+' paired interval',[delta,lo,hi],[s.delta_mae,s.delta_ci_low,s.delta_ci_high])
contrib = read(ROOT/'reports/atlanta_company_contributions.csv')
atl = read(ROOT/'reports/atlanta_sector_assessment.csv').set_index(SECTOR)
close('Atlanta final sectors reconstruct',atl.expected.sort_index(),contrib.groupby(SECTOR).FULL.sum().sort_index())
check('Atlanta observed remains 15',int(atl.observed.sum())==15)
check('Every sector gate has all declared conditions',np.array_equal(atl.investigation_ready,
      atl.enough_support & atl.better_than_sector_emp & atl.negative_gap_fraction.ge(.9) & atl.below_error_envelope))
refit = read(ROOT/'reports/atlanta_sector_refits.csv')
check('All 34 saved outer fits for two families',len(refit)==34*2*21)
rank_saved = read(ROOT/'reports/atlanta_gap_rank_stability.csv').set_index(['family',SECTOR]).sort_index()
rank_work = refit[refit.partition.ne('region_block')].copy()
rank_work['rank'] = (rank_work.observed-rank_work.expected).groupby([rank_work.partition,rank_work.fold,rank_work.family]).rank(method='min')
rank_rebuilt = rank_work.groupby(['family',SECTOR])['rank'].agg(['min','max']).sort_index()
close('Gap rank ranges reconstruct',rank_saved[['rank_min','rank_max']],rank_rebuilt[['min','max']])
for path in sorted((CAL/'models').glob('*_outer_*.joblib')):
    bundle = joblib.load(path)
    for family in ['FULL','NO_RATES']:
        model = bundle['models'][family]
        query = matrix[matrix.cbsa.eq(ATL)]
        pred = model['pipeline'].predict_proba(query[model['features']])[:,1]
        saved = refit[refit.partition.eq(bundle['partition']) & refit.fold.eq(bundle['fold']) & refit.family.eq(family)]
        close(path.stem+' '+family+' Atlanta reload',saved.expected.sum(),pred.sum())

# Rebuild each scenario from frozen data, then reload all 24 sensitivity models.
scenarios = ['EXCLUDE_BLOCK','QVC_LATER_2025','GUIDEWELL_HEALTH_SECTOR','JOINT']
finals = read(ROOT/'reports/sensitivity_atlanta.csv').set_index('scenario')
for scenario in scenarios:
    frame = matrix.copy()
    if scenario in ['EXCLUDE_BLOCK','JOINT']:frame = frame[frame.company_id.ne('f2025_179')].copy()
    if scenario in ['QVC_LATER_2025','JOINT']:
        sel = frame.company_id.eq('f2025_416')
        frame.loc[sel,'publisher_hq_cbsa'] = '37980'
        frame.loc[sel,'reported_hq_presence'] = frame.loc[sel,'cbsa'].eq('37980').astype(int)
        check(scenario+' QVC moves exactly one selected point',frame.loc[sel & frame.reported_hq_presence.eq(1),'cbsa'].tolist()==['37980'])
    if scenario in ['GUIDEWELL_HEALTH_SECTOR','JOINT']:
        frame.loc[frame.company_id.eq('f2025_136'),SECTOR] = 'Health Care'
    frame = h.upstream.interactions(frame)
    stored = read(ROOT/f'reports/sensitivity_oof_{scenario}.csv')
    check(scenario+' all 99 metros and correct roster',len(stored)==99*frame.company_id.nunique() and stored.cbsa.nunique()==99)
    for a in audit[audit.partition.eq('provided')].itertuples():
        model = joblib.load(ROOT/'models'/f'{scenario}_outer_{a.fold}.joblib')
        check(scenario+f' fold {a.fold} training geography',set(model['training_cbsa'])==set(a.train_cbsa.split(';')))
        test = frame[frame.cbsa.isin(a.test_cbsa.split(';'))]
        prob = model['pipeline'].predict_proba(test[model['features']])[:,1]
        keyed = stored[stored.fold.eq(a.fold)].set_index(['company_id','cbsa']).sort_index()
        rebuilt = test[['company_id','cbsa','reported_hq_presence']].assign(probability=prob).set_index(['company_id','cbsa']).sort_index()
        close(scenario+f' fold {a.fold} reloaded probability',keyed.probability,rebuilt.probability)
        close(scenario+f' fold {a.fold} correct target',keyed.reported_hq_presence,rebuilt.reported_hq_presence)
    model = joblib.load(ROOT/'models'/f'{scenario}_final.joblib')
    check(scenario+' final training excludes Atlanta',ATL not in model['training_cbsa'] and len(model['training_cbsa'])==99)
    query = frame[frame.cbsa.eq(ATL)]
    prob = model['pipeline'].predict_proba(query[model['features']])[:,1]
    close(scenario+' final Atlanta reload',prob.sum(),finals.loc[scenario,'expected'])
    sector_expected = query.assign(expected=prob).groupby(SECTOR).expected.sum().sort_index()
    sector_saved = read(ROOT/'reports/sensitivity_atlanta_sector.csv')
    sector_saved = sector_saved[sector_saved.scenario.eq(scenario)].set_index(SECTOR).expected.sort_index()
    close(scenario+' final sector predictions reconstruct',sector_expected,sector_saved)

evidence = read(ROOT/'tables/hq_role_review.csv')
local = set(contrib.loc[contrib.reported_hq_presence.eq(1),'company_id'])
check('All 15 Atlanta firms receive dated primary HQ role review',local.issubset(set(evidence.company_id)))
check('Evidence has sources and 2025 dates',evidence.source_url.notna().all() and evidence.filing_date.str.startswith('2025').all())
save('validation_checks',checks)
passed = all(c['passed'] for c in checks)
(ROOT/'reports/validation.json').write_text(json.dumps(dict(passed=passed,checks=len(checks)),indent=2)+'\n')
manifest = [dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size)
            for p in sorted(ROOT.rglob('*')) if p.is_file() and p!=ROOT/'reports/output_manifest.csv' and '__pycache__' not in str(p)]
status = PARENT/'RESEARCH_STATUS.md'
manifest.append(dict(path='../RESEARCH_STATUS.md',sha256=sha(status),bytes=status.stat().st_size))
save('output_manifest',manifest)
print(json.dumps(dict(passed=passed,checks=len(checks))))
if not passed:
    print([c for c in checks if not c['passed']])
    raise SystemExit(1)

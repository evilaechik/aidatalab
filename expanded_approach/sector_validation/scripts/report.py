"""Write readable findings directly from the saved, keyed result tables."""
from local import *


def markdown(frame):
    # Avoid a reporting dependency: these small tables contain no pipe characters.
    values = frame.astype(str)
    return '\n'.join(['| '+' | '.join(values.columns)+' |',
                      '| '+' | '.join(['---']*len(values.columns))+' |']+
                     ['| '+' | '.join(row)+' |' for row in values.to_numpy()])


summary = read(ROOT/'reports/sector_validation_summary.csv')
primary = summary[summary.population.eq('original49')].set_index(SECTOR)
atl = read(ROOT/'reports/atlanta_sector_assessment.csv').set_index(SECTOR)
focus = ['Health Care','Financials','Technology','Transportation']
table = []
for sector in focus:
    s,a = primary.loc[sector],atl.loc[sector]
    table.append({'Sector':sector,'R1 MAE':f'{s.mae:.3f}','Employment MAE':f'{s.sector_emp_mae:.3f}',
                  'MAE difference, 95% interval':f'{s.delta_mae:+.3f} [{s.delta_ci_low:+.3f}, {s.delta_ci_high:+.3f}]',
                  'Atlanta observed / expected':f'{int(a.observed)} / {a.expected:.2f}'})
sens = read(ROOT/'reports/sensitivity_scores.csv')
sens_atl = read(ROOT/'reports/sensitivity_atlanta.csv').set_index('scenario')
# The provided partition is the appropriate comparator for these scenario refits.
base_oof = read(CAL/'reports/oof_company_probabilities.csv.gz')
base_oof = base_oof[base_oof.partition.eq('provided') & base_oof.cohort.eq('original')]
basecounts = base_oof.groupby('cbsa')[['reported_hq_presence','FULL_RAW']].sum()
base_mae = float((basecounts.reported_hq_presence-basecounts.FULL_RAW).abs().mean())
base_expected = float(atl.expected.sum())
sensitivity_rows = [{'Scenario':'Frozen FULL_RAW','Provided-split MAE':f'{base_mae:.3f}','Atlanta expected':f'{base_expected:.3f}'}]
labels = {'EXCLUDE_BLOCK':'Exclude Block everywhere','QVC_LATER_2025':'QVC later-2025 office',
          'GUIDEWELL_HEALTH_SECTOR':'GuideWell as Health Care','JOINT':'All three changes'}
for s in sens[sens.population.eq('original49')].itertuples():
    sensitivity_rows.append({'Scenario':labels[s.scenario],'Provided-split MAE':f'{s.mae:.3f}',
                             'Atlanta expected':f'{sens_atl.loc[s.scenario,"expected"]:.3f}'})

# Rank stability describes ordering only. It does not establish a real deficit.
refits = read(ROOT/'reports/atlanta_sector_refits.csv')
refits['residual'] = refits.observed-refits.expected
refits['deficit_rank'] = refits.groupby(['partition','fold','family']).residual.rank(method='min')
rank_rows = []
for (family,sector),g in refits[refits.partition.ne('region_block')].groupby(['family',SECTOR]):
    rank_rows.append(dict(family=family,company_broad_industry=sector,rank_min=g.deficit_rank.min(),rank_max=g.deficit_rank.max(),
                          top1_fraction=g.deficit_rank.eq(1).mean(),top3_fraction=g.deficit_rank.le(3).mean()))
rank_summary = save('atlanta_gap_rank_stability',rank_rows)
tech_top = rank_summary[rank_summary.family.eq('FULL') & rank_summary[SECTOR].eq('Technology')].top1_fraction.iloc[0]

results = f'''# Sector validation findings

28 November 2026. **Keep expanded-geography R1 FULL_RAW as the primary benchmark. Its aggregate advantage survives the earlier repeated validation, and the new HQ-role sensitivities do not change Atlanta's overall conclusion. Sector shortfalls need much more caution: none of the 21 Atlanta sectors passes the predeclared negative-gap screening gates.**

## What was tested

All 21 sectors across six fivefold metro partitions, plus the separate four-region stress test. Original 49 development metros are the primary comparison. Atlanta stays out of every training fit. Each sector is compared with an employment-proportional baseline learned only from that outer training set. Losses are averaged within metro before the paired bootstrap. We also reviewed all 500 historical sector/industry assignments, all 15 Atlanta HQ records against dated primary filings, the top 10 predicted Atlanta firm contributions against the publisher records, and five additional HQ-role exceptions. Four isolated scenarios were retuned and refitted using the provided split and non-Atlanta final training set.

## Prediction quality differs by sector

R1 has lower point-estimate MAE than the sector employment baseline in **{int(primary.delta_mae.lt(0).sum())}/21** sectors. The paired 95% interval is wholly below zero in **{int(primary.delta_ci_high.lt(0).sum())}/21**. Those intervals are exploratory and unadjusted for multiple sector comparisons; rare sectors need particular caution. Full results, support counts, probability losses and regional stress losses are in [the sector table](reports/sector_validation_summary.csv).

{markdown(pd.DataFrame(table))}

Health Care and Financials have clearer predictive advantages over the simple baseline. Technology's point estimate improves, but the interval includes no improvement. Transportation's small average advantage is also uncertain. Aggregate HQ accuracy therefore does not establish equal sector accuracy.

## Atlanta gap stability does not establish a shortfall

- **Technology:** 0 observed, {atl.loc['Technology','expected']:.2f} expected. Ordinary refits expect {atl.loc['Technology','ordinary_min']:.2f}–{atl.loc['Technology','ordinary_max']:.2f}; regional refits {atl.loc['Technology','regional_min']:.2f}–{atl.loc['Technology','regional_max']:.2f}. The empirical sector error radius is {atl.loc['Technology','empirical_error_radius95']:.2f} HQs, much larger than this negative gap.
- **Health Care:** 0 observed, {atl.loc['Health Care','expected']:.2f} expected. Ordinary refits expect {atl.loc['Health Care','ordinary_min']:.2f}–{atl.loc['Health Care','ordinary_max']:.2f}; regional refits {atl.loc['Health Care','regional_min']:.2f}–{atl.loc['Health Care','regional_max']:.2f}. The error radius is {atl.loc['Health Care','empirical_error_radius95']:.2f}, again larger than the gap.
- **Financials:** 2 observed, {atl.loc['Financials','expected']:.2f} expected. The residual changes sign across refits, so the small apparent shortfall is unstable.
- **Transportation:** 3 observed, {atl.loc['Transportation','expected']:.2f} expected. This positive specialization persists across ordinary, regional and feature-removal refits and exceeds the descriptive upper error envelope ({atl.loc['Transportation','empirical_upper95']:.2f}). R1 tends to underpredict this local cluster. This is a retention-research lead, not proof that incentives caused or would preserve it.

Technology ranks as the largest negative gap in {tech_top:.0%} of ordinary refits; Technology and Health Care occupy the first two positions in every ordinary refit. Their ordering is fairly stable, but the magnitude is not unusually large relative to held-out errors.

Every positive probability produces a negative residual when observed count is zero. Thus Technology and Health Care have 100% negative-sign stability without having a demonstrated unusual shortfall. The 95% error envelope uses worst-across-repeat absolute errors for each original metro; it is a diagnostic, **not a confidence interval or a formally validated prediction interval**. See [all sector assessments](reports/atlanta_sector_assessment.csv), [refits](reports/atlanta_sector_refits.csv) and [rank stability](reports/atlanta_gap_rank_stability.csv). No negative sector gap lies below its error envelope, even before applying the other gates.

## HQ-role and classification findings

All 500 broad sectors and detailed industries match the retained Fortune 2025 ranking. All 15 Atlanta records have supporting 2025 primary office/HQ evidence. Important qualifications remain: ICE has Atlanta and New York headquarters; Kraft Heinz has Chicago and Pittsburgh co-headquarters; Block has no formal HQ; and QVC's parent changed its principal office on 29 May 2025. The saved QVC supplementary SEC route points to its operating subsidiary rather than the Fortune parent. This ledger corrects that interpretation without rewriting publisher-derived labels.

{markdown(pd.DataFrame(sensitivity_rows))}

The original 15 Atlanta selected points remain 15 in every scenario. Expected counts stay about 10.72–10.96. Thus the aggregate finding survives these reviewed ambiguities. The scenario MAEs use the **same provided partition**, not the six-partition mean of 3.072. Excluding Block also changes the candidate population and truth in its selected metro, so its small MAE change is not evidence of a better algorithm.

Classification meaning matters more than these small numerical changes. Global Payments is Business Services despite its payments technology functions. Thermo Fisher and Uber are Technology in this publisher taxonomy. GuideWell is Financials despite its detailed managed-care industry label; reclassifying it as Health Care has negligible aggregate impact. Atlanta's zero Technology count does not mean it lacks technology-related business activity. A historical coverage paragraph also calls Lululemon Apparel, while the retained ranking/cohort correctly say Retailing; Lululemon is excluded from supervised training, so that prose discrepancy has no model effect. Details and sources are in [the classification review](CLASSIFICATION_REVIEW.md).

## What to do before feasibility weighting

1. Keep FULL_RAW, the consistent historical publisher taxonomy, the 498-company roster and the existing two HQ-role exclusions as the primary comparator. Retain Block exclusion and QVC timing as labeled robustness scenarios. Do not choose labels by which version has lower MAE.
2. Define the policy function being targeted: whole-company selected HQ, payments/software functions, life-science activity or a specific investment project. Preserve the publisher sectors for benchmarking and add a separate documented policy-function mapping only where needed. Do not silently move firms between sectors.
3. Proceed with independently evidenced incentive-feasibility scores as a separate overlay, carrying these uncertainty flags and scenario ranges. Do not describe Technology or Health Care as validated shortages or translate expected-minus-observed directly into firms incentives could attract.
4. Investigate Transportation's existing cluster as a potential retention priority, with firm/project evidence on actual location needs, mobility and incentive response. The current 2025 HQ stock cannot itself distinguish new attraction, retention, historical advantage or incentive effectiveness. Causal claims require relocation/project histories, incentive exposure and a credible comparison design.

[Methods and limits](METHODS.md) · [Reproduction and output guide](README.md) · [Validation checks](reports/validation.json)
'''
(ROOT/'FINAL_RESULTS.md').write_text(results)
(PARENT/'RESEARCH_STATUS.md').write_text('''# Current research status

Updated 28 November 2026. Read this addendum with the frozen earlier study reports; their files and input hashes are preserved.

The primary benchmark remains expanded-geography R1 **FULL_RAW**, trained on 99 non-Atlanta metros with 498 eligible Fortune 2025 firms. The completed repeated validation found original-metro MAE 3.072 versus 3.551 for the earlier 50-metro R1. Calibration did not improve held-out accuracy. NO_RATES remains a credible lean alternative with a small gain; removing management intensity made accuracy worse.

The additional [sector validation and HQ-role review](sector_validation/FINAL_RESULTS.md) is complete. It finds useful but unequal sector predictive performance, no Atlanta negative sector gap passing the predeclared uncertainty screen, and a persistent positive Transportation specialization. Technology and Health Care gaps are smaller than the empirical 95th-percentile sector error radii. Do not treat their zero publisher-selected HQ counts as confirmed incentive opportunities.

All 500 historical sector/industry assignments match the source ranking. All 15 Atlanta records have supporting primary 2025 office/HQ evidence. Block's distributed model, ICE and Kraft Heinz co-HQs, QVC's within-2025 move and a QVC supplementary entity-route mismatch are documented. The primary selected-point target remains fixed; isolated refits leave Atlanta expected counts near 10.72–10.96 versus 15 observed.

Next, apply separately justified incentive-feasibility scores to clearly defined policy functions/projects, carrying sector uncertainty and role/timing sensitivity. These scores will indicate practical relevance, not estimate the causal return to incentives. Actual attraction/retention and incentive effects require longitudinal project/relocation evidence.

[Full findings](sector_validation/FINAL_RESULTS.md) · [Methods](sector_validation/METHODS.md) · [Evidence review](sector_validation/CLASSIFICATION_REVIEW.md) · [Earlier calibration analysis](calibration_analysis/FINAL_RESULTS.md)
''')
print('Wrote sector findings and current research status')

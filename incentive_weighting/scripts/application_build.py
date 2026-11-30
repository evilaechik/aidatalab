"""Join curated evidence to frozen diagnostics; build the direction table.

Never infer a net factor effect from a program description or output target.
The only quantified net-effect row is explicitly a government-assumption
planning scenario, not an admitted empirical Atlanta feasibility estimate.
"""
import html
import itertools
import math
from datetime import datetime, timezone

from application_common import *


def jtc_scenario(params, discount, horizon, additionality, capture=1, persistence=1):
    """Discrete dose within an envelope; count all five contractual payments."""
    credit_pv = params['annual_credit_2026_usd']*sum((1+discount)**-year for year in range(1, params['credit_years']+1))
    jobs = math.floor((params['budget_pv_2026_usd']-params['administration_reserve_pv_usd'])/credit_pv)
    assert jobs >= 2
    return dict(credited_job_capacity=jobs, annual_credit=3500, credit_pv_per_job=credit_pv,
                public_cost_pv=jobs*credit_pv+params['administration_reserve_pv_usd'],
                delta_jobs=jobs*additionality*capture*persistence, discount_rate=discount,
                horizon_years=horizon, additionality=additionality, msa_capture=capture, persistence=persistence)


def fmt(value, digits=3):
    if value is None or (isinstance(value, (float, np.floating)) and not np.isfinite(value)):
        return 'U'
    if isinstance(value, (float, np.floating)):
        if abs(value) < 1e-12:
            return '0'
        return f'{value:.{digits}g}'
    return str(value)


def build_tables():
    cfg = json.loads((ROOT/'config/pathways.json').read_text())
    evidence = json.loads((ROOT/'sources/application_evidence.json').read_text())
    sources = evidence['sources']
    prior = read(ROOT/'sources/source_registry.csv').fillna('').to_dict('records')
    new_ids = {s['source_id'] for s in sources}
    source_rows = [dict(source_id=s['source_id'], title=s['title'], url=s['url'], publication_date=s['date'],
                        design=s['design'], locator=s['locator'], finding=s['finding'], limitation=s['limitation'],
                        access=s['access'], reviewed_on=evidence['reviewed_on'], origin='application') for s in sources]
    for s in prior:
        if s['source_id'] not in new_ids:
            source_rows.append(dict(source_id=s['source_id'], title=s['title'], url=s['url'],
                                    publication_date=s['publication_date'], design=s['source_type'], locator='Earlier curated source review',
                                    finding=s['finding'], limitation=s['limitation'], access=s['access_status'],
                                    reviewed_on=s['accessed_on'], origin='preserved research'))
    save('application_sources', source_rows, 'sources')
    save('application_evidence_records', evidence['evidence_records'], 'tables')
    signals = read(ROOT/'reports/predictive_signals.csv')
    matched = signals[signals.population.eq('original49')].set_index('signal_id')
    scales = read(ROOT/'tables/reference_scales.csv').set_index('factor')
    params = cfg['scenario_parameters']
    jobs_baseline = math.exp(scales.loc['log_msa_private_employment','transformed_atlanta_value'])
    employment_sd = scales.loc['log_msa_private_employment','reference_sd']
    register = read(ROOT/'tables/parameter_assessment.csv').set_index('feature')
    domains = read(ROOT/'tables/application_domains.csv')
    domain_ids = domains.set_index('name').signal_id.to_dict()
    oews = read(EXPANDED/'tables/oews_inputs_2024.csv')
    rows, capacity, scenario_rows = [], [], []
    for original in cfg['pathways']:
        row = original.copy()
        dims = row.pop('dimensions')
        row.update(dict(zip(cfg['dimension_order'], dims)))
        row['estimate_status'] = row.get('estimate_status', 'unestimated')
        factor = row['factor']
        row['factor_in_r1'] = factor in FEATURES
        row['comparison_budget'] = None
        row['source_block'] = register.loc[factor,'source_block'] if factor in register.index else 'Complementary project measure'
        row['group_signal_id'] = domain_ids.get(row['source_block'],'')
        row['predictive_signal_population'] = 'original49; six partitions; raw FULL'
        for key in ['predictive_signal','signal_low','signal_high','signal_split_min','signal_split_max','positive_partitions','regional_stress_signal','group_signal','group_low','group_high',
                    'raw_baseline','reference_sd','delta_raw_low','delta_raw_base','delta_raw_high','delta_transformed_low','delta_transformed_base','delta_transformed_high',
                    'feasibility_low','feasibility_base','feasibility_high','score_low','score_base','score_high','conservative_score_base','public_cost_pv_2026_usd','credited_job_capacity']:
            row[key] = None
        if factor in matched.index:
            s = matched.loc[factor]
            row.update(predictive_signal=s.count_mae, signal_low=s.count_mae_low, signal_high=s.count_mae_high,
                       signal_split_min=s.split_min, signal_split_max=s.split_max, positive_partitions=int(s.positive_partitions),
                       regional_stress_signal=s.count_mae_region_stress)
        if row['group_signal_id'] in matched.index:
            g = matched.loc[row['group_signal_id']]
            row.update(group_signal=g.count_mae, group_low=g.count_mae_low, group_high=g.count_mae_high)
        if factor in scales.index:
            row['reference_sd'] = scales.loc[factor,'reference_sd']
            row['raw_baseline'] = math.exp(scales.loc[factor,'transformed_atlanta_value']) if factor.startswith('log_') else scales.loc[factor,'transformed_atlanta_value']
        row['attainable_change_units'] = 'Unknown net effect; source-specific units required'
        row['capacity_ceiling_note'] = ''
        row['comparison_set'] = 'Not admitted to numerical cross-program comparison'
        row['rank_min'], row['rank_max'], row['top_three_frequency'] = None, None, None
        row['ranking_stability'] = 'Not identifiable: supported net effect/cost comparison unavailable; unknown rows are not ranked last.'
        row['beneficial_direction'] = 'Not identified by importance; intervention-to-public-benefit evidence required.'
        if row['recommendation_status'] == 'Ineligible/currently unavailable':
            row['ranking_stability'] = 'Excluded by specific eligibility/availability gate; no factor-effect zero inferred.'
        if row['recommendation_status'] == 'External reference':
            row['ranking_stability'] = 'Outside Atlanta recommendation comparison.'
        if factor not in FEATURES:
            row['ranking_stability'] = 'Outside R1; direct project outcomes require their own evaluation.'
            row['beneficial_direction'] = 'Lower eligible project cost is mechanically relevant; location/public-benefit response unresolved.'
        if row['pathway_id'] == 'L12':
            row['comparison_budget'] = params['budget_pv_2026_usd']
            row['comparison_set'] = 'Georgia JTC assumption scenario only; not comparable to unestimated local programs'
            row['attainable_change_units'] = 'Additional sustained MSA private jobs; then natural-log employment and development-SD units'
            row['beneficial_direction'] = 'Additional sustained private jobs is the declared immediate objective; HQ response and net welfare remain unestimated.'
            for label in ['low','base','high']:
                scenario = jtc_scenario(params, params['discount_rate'], 5, params['additionality_'+label])
                delta = math.log1p(scenario['delta_jobs']/jobs_baseline)
                f = abs(delta)/employment_sd
                row['delta_raw_'+label] = scenario['delta_jobs']
                row['delta_transformed_'+label] = delta
                row['feasibility_'+label] = f
                row['score_'+label] = max(0, row['predictive_signal'])*f
                if label == 'base':
                    row['credited_job_capacity'] = scenario['credited_job_capacity']
                    row['public_cost_pv_2026_usd'] = scenario['public_cost_pv']
            row['conservative_score_base'] = max(0, row['signal_low'])*row['feasibility_base']
            row['ranking_stability'] = 'Not identifiable: only one quantified compatible program scenario; singleton rank is deliberately suppressed.'
            for discount, horizon, add, capture, persist in itertools.product(params['scenario_discounts'],params['scenario_horizons'],
                    [params['additionality_low'],params['additionality_base'],params['additionality_high']],
                    params['scenario_msa_capture'],params['scenario_persistence']):
                scenario = jtc_scenario(params, discount, horizon, add, capture, persist)
                f = abs(math.log1p(scenario['delta_jobs']/jobs_baseline))/employment_sd
                # Keep both importance split variation and the conservative interval screen visible.
                scenario_rows.append(dict(pathway_id='L12', **scenario, feasibility=f,
                                          score=max(0,row['predictive_signal'])*f,
                                          conservative_score=max(0,row['signal_low'])*f,
                                          rank_min=None, rank_max=None,
                                          ranking_status='Not identifiable: no second comparable supported pathway',
                                          estimate_status='government_assumption_scenario'))
        if 'announced_opportunities' in row:
            source = oews[oews.cbsa.eq(ATL) & oews.OCC_CODE.eq(row['capacity_soc'])].iloc[0]
            occupied = float(source.TOT_EMP)
            intensity = float(source.JOBS_1000)
            implied_total = occupied/intensity*1000
            n = row['announced_opportunities']
            change = 1000*(occupied+n)/(implied_total+n)-intensity
            within = 1000*n/implied_total
            capacity.append(dict(pathway_id=row['pathway_id'], announced_opportunities=n,
                                 announced_award_nominal_usd=row['announced_award_nominal_usd'], award_price_year=2025,
                                 baseline_occupied_computer_jobs=occupied, published_jobs_per_1000=intensity,
                                 approximate_source_implied_total_jobs=implied_total,
                                 if_all_net_new_jobs_delta_intensity=change,
                                 if_all_within_msa_occupation_switches_delta_intensity=within,
                                 standardized_net_new_capacity=change/scales.loc[factor,'reference_sd'],
                                 denominator_status='Approximate, inferred from rounded published TOT_EMP/JOBS_1000; not QCEW private jobs',
                                 interpretation='Capacity-only illustration; all jobs assumed in MSA/SOC and simultaneous; not a net effect, confidence bound or year-five attainable change'))
            row['capacity_ceiling_note'] = f'{n} announced opportunities; all-net-new simultaneous SOC/MSA illustration ~+{change:.5f} jobs/1000. Net low/base/high remain U/U/U.'
        rows.append(row)
    table = save('incentive_direction_recommendations', rows, 'tables')
    save('capacity_illustrations', capacity)
    save('planning_scenarios', scenario_rows)
    save('application_evidence_gaps', [dict(pathway_id=r['pathway_id'], program=r['program'], factor=r['factor'],
                                         gap=r['effect_gap'], required_records='Eligible addresses/recipients; all offers/awards/terminations; pre/post outcomes and comparator; paid/foregone tax and administration; SOC/NAICS identifiers; 12/36/60-month persistence; displacement',
                                         no_external_contact_made=True)
                                      for r in rows if r['pathway_id'].startswith('L') and r['eligibility_gate'] != 0])
    field_rows = []
    for field in table:
        if field in cfg['dimension_order']:
            meaning = 'Ordinal review judgment 0-3 or U using SCORING_FRAMEWORK anchors; not a probability or feasibility weight'
        elif field.startswith('feasibility_'):
            meaning = 'Attainable transformed move / 99-development-metro population SD; only numerically populated for labeled assumption scenario'
        elif field.startswith('delta_raw_'):
            meaning = 'Signed original-unit net change; low/base/high are declared scenarios, not confidence limits'
        elif field.startswith('score_') or field == 'conservative_score_base':
            meaning = 'Research heuristic: positive held-out signal times standardized movement; conservative uses signal interval lower bound'
        elif field in ['rank_min','rank_max','top_three_frequency']:
            meaning = 'Blank when cross-program ranking unidentified; no rank assigned to unknown effects or singleton comparison'
        else:
            meaning = field.replace('_',' ')+'; see protocol and row-specific details'
        field_rows.append(dict(field=field, meaning=meaning, missing='Blank means unestimated/not applicable; U is explicit qualitative unknown'))
    save('application_data_dictionary', field_rows, 'tables')
    # The original 42-input register stays untouched; show application coverage separately.
    save('application_factor_coverage', [dict(feature=r.feature, source_block=r.source_block, policy_role=r.policy_role,
                                            linked_pathways=';'.join(t.pathway_id for t in table.itertuples() if t.factor == r.feature),
                                            treatment='Dependent interaction; no independent weight' if r.feature in benchmark.INTERACTIONS else
                                            ('Program-specific assessment in final table' if r.feature in set(table.factor) else 'Retained predictive/segmentation context; no independently established policy effect'))
                                       for r in read(ROOT/'tables/parameter_assessment.csv').itertuples()], 'tables')
    return table, source_rows, evidence, cfg


def report(table, sources, evidence, cfg):
    domain = read(ROOT/'reports/predictive_signals.csv')
    domain = domain[domain.population.eq('original49') & domain.signal_type.eq('domain')].sort_values('count_mae',ascending=False)
    names = read(ROOT/'tables/application_domains.csv').set_index('signal_id').name.to_dict()
    scenario = table[table.pathway_id.eq('L12')].iloc[0]
    headline = ('The five-step assessment workflow is implemented: scope/rubric, evidence extraction, exact-unit translation, '
                'repeated predictive diagnostics, and the recommendation table with sensitivity. '
                'No local pathway met every requirement for an empirical numerical feasibility estimate. '
                'One government-assumption planning scenario is quantified separately; unsupported effects remain unknown. '
                'Cross-program ranking stability is not identifiable with only one quantified scenario.')
    md = ['# Evidence-informed incentive direction recommendations', '', '28 November 2026.', '', headline, '',
          'The assessment covers 19 local/scoped pathways and four external references. Labels are conditional directions, insufficient evidence, specific ineligibility and external references. None earns Supported direction under the frozen evidence rules. This is a completed assessment with explicit evidence limits, not a claim that all programs are ineffective.', '',
          'Start with [the detailed filterable table](reports/incentive_direction_recommendations.html), [the full CSV](tables/incentive_direction_recommendations.csv), [the protocol](APPLICATION_PROTOCOL.md), and [source/evidence notes](APPLICATION_EVIDENCE.md).', '',
          '## What the application supports', '',
          '- Technical training and employer-linked placements are conditional directions with concrete local award/capacity anchors. The occupational domain has predictive reliance, but computer/math intensity alone has uncertain incremental signal; it cannot inherit the whole domain score. Verify net positions, occupations, job locations and persistence before claiming a metro effect.',
          '- Site/property support is a conditional project direction. Direct project cost is a useful complementary measure; commercial assistance does not establish a residential-rent effect.',
          '- Job credits have a live eligible-address route, but the numerical employment illustration relies on published appraisal assumptions. It is not an evidence-established best program.',
          '- Specific recipient/availability gates exclude the small-startup waiver for Fortune parents and the legacy repealed HQ credit for new forward awards. External cities remain design references.', '',
          '## Quantified planning scenario', '',
          f'The state-OZ job-credit illustration uses a $1m PV envelope with a $100k assumed administration reserve and 3% real discounting. It accommodates {int(scenario.credited_job_capacity)} discrete credited jobs over five years, at ${scenario.public_cost_pv_2026_usd:,.0f} total scenario cost. Government appraisal additionality assumptions give low/base/high {scenario.delta_raw_low:.3f} / {scenario.delta_raw_base:.3f} / {scenario.delta_raw_high:.3f} additional sustained private jobs, conditional on full MSA capture and persistence. These are fractional expected scenario outcomes, not fractional positions to fund.', '',
          f'Using the frozen Atlanta employment baseline of {scenario.raw_baseline:,.0f} and the unique-development-metro reference SD, the resulting feasibility range is {fmt(scenario.feasibility_low)} / {fmt(scenario.feasibility_base)} / {fmt(scenario.feasibility_high)} SD. Its heuristic index is {fmt(scenario.score_low)} / {fmt(scenario.score_base)} / {fmt(scenario.score_high)}; the conservative base screen is {fmt(scenario.conservative_score_base)}. Full signed signal and intervals remain visible in the table.', '',
          'The 0% low case is an analyst no-additionality stress, not an estimated lower confidence limit. The 5% base and 11.4% high are assumptions used by a published Georgia government appraisal, not an Atlanta/OZ estimate or a universal range. The flat $3,500 real dose and reserve are explicit planning conventions. The grid varies discounting, horizon, MSA capture and persistence; it retains all five years of credit liabilities even at a three-year outcome horizon. Unquantified adverse/displacement/opportunity-cost effects remain unresolved. See the source-specific evidence notes before using any number.', '',
          '## Program-to-factor review table', '',
          'U = unknown. Changes are net original-unit low/base/high followed by standardized feasibility when available. Full mechanisms, eight dimensions, evidence limits, sources, capacity notes and eligibility conditions are in the HTML/CSV.', '',
          '| Pathway | Predictive signal: MAE increase [95% descriptive interval] | Attainable low/base/high | Evidence and eligibility | Cost/horizon | Recommendation / ranking stability |',
          '| --- | --- | --- | --- | --- | --- |']
    for r in table.to_dict('records'):
        signal = 'Outside R1' if not r['factor_in_r1'] else f"{fmt(r['predictive_signal'])} [{fmt(r['signal_low'])}, {fmt(r['signal_high'])}]; {fmt(r['positive_partitions'])}/6 positive"
        move = 'U / U / U'
        if r['estimate_status'] == 'government_assumption_scenario':
            move = ' / '.join(fmt(r['delta_raw_'+x]) for x in ['low','base','high'])+' jobs; scenario only'
        md.append(f"| {r['pathway_id']} {r['program']} → `{r['factor']}` | {signal} | {move} | {r['design_grade']}; {r['alignment']}. Eligibility: {r['eligibility']} | {r['cost_detail']} Horizon: {r['horizon_years']} years. | **{r['recommendation_status']}**. {r['recommendation']} {r['ranking_stability']} |")
    md += ['', '## Repeated predictive reliance', '',
           'Thirty permutations per held-out fold for 38 source factors and ten non-overlapping domains; 34 saved FULL models replayed across six fivefold partitions and the separate four-region stress test. Regional/company entity structure and the four interactions are preserved. Primary summaries score original49; added50/all99 are separately labeled. Regional shuffles use all metros in each outer held-out fold, including added metros. This differs from the older matched-original49-only shuffle pool, so old/new importance changes are not a paired model comparison. Intervals resample whole metros after averaging shuffles and partitions and omit full source, spatial and selection uncertainty. Sign counts use a 1e-12 numerical tolerance; raw values are retained.', '',
           '| Domain | Mean count-MAE increase | Descriptive interval | Positive partitions |', '| --- | ---: | --- | ---: |']
    for r in domain.itertuples():
        md.append(f'| {names[r.signal_id]} | {fmt(r.count_mae)} | [{fmt(r.count_mae_low)}, {fmt(r.count_mae_high)}] | {r.positive_partitions}/6 |')
    md += ['', 'A strong domain signal cannot be assigned to a convenient member; domain/member signals are never summed. Joint company-context shuffling preserves the entire roster of company trait bundles and therefore leaves aggregate counts invariant to numerical precision, although firm-level probability losses can change. This is not evidence that company context has no predictive value. Predictive importance supplies no beneficial direction or causal HQ effect. The unchanged benchmark has no validated negative Atlanta sector gap; Transportation concentration does not establish retention risk.', '',
           '## Reproduction', '',
           'Run `sh incentive_weighting/run.sh diagnostics`, then `sh incentive_weighting/run.sh build`, then `sh incentive_weighting/run.sh verify`. Diagnostics replay saved fits without retraining; build is offline from curated evidence. Reproduction overwrites only generated application outputs. The old research preparation script is not run and the original templates remain unchanged. Read [APPLICATION_README.md](APPLICATION_README.md) for file roles and update rules.', '']
    (ROOT/'DIRECTION_RECOMMENDATIONS.md').write_text('\n'.join(md))
    e = html.escape
    headers = ['Program → factor','Predictive signal','Attainable change','Evidence quality','Eligibility','Cost / horizon','Recommendation / stability']
    body = []
    for r in table.to_dict('records'):
        signal = 'Outside R1' if not r['factor_in_r1'] else f"{fmt(r['predictive_signal'])} [{fmt(r['signal_low'])}, {fmt(r['signal_high'])}]"
        group = f"Domain context: {r['source_block']} {fmt(r['group_signal'])} [{fmt(r['group_low'])}, {fmt(r['group_high'])}]. Not added to factor signal."
        move = 'U / U / U — net effects unestimated'
        if r['estimate_status'] == 'government_assumption_scenario':
            move = ' / '.join(fmt(r['delta_raw_'+x]) for x in ['low','base','high'])+' jobs (assumption scenario)'
        fs = ' / '.join(fmt(r['feasibility_'+x]) for x in ['low','base','high'])
        ss = ' / '.join(fmt(r['score_'+x]) for x in ['low','base','high'])
        dimensions = '; '.join(f'{name.replace("_"," ")}: {r[name]}' for name in cfg['dimension_order'])
        source_links = ', '.join(f'<a href="#source-{e(s)}">{e(s)}</a>' for s in r['sources'].split(';'))
        cells = [f'<b>{e(r["pathway_id"])} · {e(r["program"])}</b><br><code>{e(r["factor"])}</code><p>{e(r["target"])}</p><details><summary>Mechanism and review dimensions</summary><p>{e(r["mechanism"])}</p><p>{e(dimensions)}</p><p>Ordinal judgments are not numerical feasibility weights.</p></details>',
                 f'<b>{e(signal)}</b><p>{fmt(r["positive_partitions"])}/6 positive partitions; split range {fmt(r["signal_split_min"])}–{fmt(r["signal_split_max"])}; region stress {fmt(r["regional_stress_signal"])}.</p><details><summary>Domain and interpretation</summary><p>{e(group)}</p><p>Original49; count-MAE increase. Descriptive fixed-prediction intervals. No causal direction.</p></details>',
                 f'<b>{e(move)}</b><p>Feasibility SD: {e(fs)}<br>Index: {e(ss)}</p><p>{e(r["capacity_ceiling_note"])}</p><details><summary>Units and assumptions</summary><p>{e(r["attainable_change_units"])}</p><p>Baseline {fmt(r["raw_baseline"])}; transformed reference SD {fmt(r["reference_sd"])}.</p><p>{e(r["beneficial_direction"])}</p><p>Conservative base index: {fmt(r["conservative_score_base"])}.</p></details>',
                 f'<b>{e(r["design_grade"])}</b><p>{e(r["alignment"])}</p><p>{e(r["effect_gap"])}</p><p>Evidence: {e(r["evidence_ids"])}<br>Sources: {source_links}</p>',
                 f'<b>{e(r["scope"])}</b><p>Gate: {e(str(r["eligibility_gate"]))}</p><p>{e(r["eligibility"])}</p>',
                 f'<p>{e(r["cost_detail"])}</p><b>{r["horizon_years"]} years</b><p>{e(r["timing_detail"])}</p><p>Full comparable PV cost: {fmt(r["public_cost_pv_2026_usd"])}</p>',
                 f'<b class="status">{e(r["recommendation_status"])}</b><p>{e(r["recommendation"])}</p><p>{e(r["ranking_stability"])}</p><small>{e(r["estimate_status"])}</small>']
        body.append(f'<tr data-status="{e(r["recommendation_status"])}">'+''.join(f'<td>{c}</td>' for c in cells)+'</tr>')
    source_html = ''.join(f'<li id="source-{e(s["source_id"])}"><b>{e(s["source_id"])}</b> <a href="{e(s["url"])}">{e(s["title"])}</a>. {e(s["publication_date"])}. {e(s["locator"])}. {e(s["limitation"])}</li>' for s in sources if s['source_id'] in {x for r in table.sources for x in r.split(';')})
    statuses = list(dict.fromkeys(table.recommendation_status))
    output = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Incentive direction recommendations</title>
<style>body{{font:15px/1.5 system-ui,sans-serif;margin:28px;color:#172b3a;background:#f5f7f8}}h1{{font-size:30px;margin-bottom:8px}}.intro{{max-width:1100px}}.notice{{padding:18px;background:#fff3d6;border-left:5px solid #b47e16}}.controls{{display:flex;gap:12px;margin:22px 0;align-items:center;flex-wrap:wrap}}input,select{{font:inherit;padding:10px;border:1px solid #bbc8cf;border-radius:6px}}input{{min-width:300px}}.scroll{{overflow:auto;background:white;border:1px solid #cad5db}}table{{border-collapse:collapse;width:100%;min-width:1900px;table-layout:fixed}}th,td{{padding:15px;vertical-align:top;text-align:left;border-bottom:1px solid #dce4e8;overflow-wrap:anywhere}}th{{position:sticky;top:0;background:#173e50;color:white}}td:nth-child(1){{width:18%}}td p{{margin:9px 0}}td small{{color:#536777}}code{{font-size:12px}}details{{margin:12px 0}}summary{{cursor:pointer;color:#13677c}}a{{color:#08677e}}.status{{color:#81530a}}li{{margin:12px 0}}[hidden]{{display:none}}@media print{{.controls{{display:none}}body{{margin:0;background:white;font-size:10px}}table{{min-width:0}}th,td{{padding:5px}}details{{display:block}}}}</style>
<h1>Evidence-informed incentive direction recommendations</h1><p>28 November 2026 · Expanded R1 FULL_RAW preserved · Program-to-factor assessment</p>
<div class="intro"><p>{e(headline)}</p><p class="notice"><b>Read the labels before the numbers.</b> U means unknown, not zero. No pathway currently earns Supported direction. Announced opportunities are capacity anchors, not causal job estimates. The one numerical net-effect row is an explicitly labeled government-assumption scenario. Recommendations are conditional policy directions, with no spending amount or expected HQ gain implied.</p><p>Each row defines a program, measurement, target, scope, cost and horizon. Expand row details for the mechanism and all eight review dimensions. Factor and domain importances overlap and are not added. Evidence records and source locators remain auditable.</p><p><a href="../DIRECTION_RECOMMENDATIONS.md">Methods and findings</a> · <a href="../tables/incentive_direction_recommendations.csv">Full table CSV</a> · <a href="../tables/application_evidence_records.csv">Evidence records</a> · <a href="planning_scenarios.csv">Planning grid</a></p></div>
<div class="controls"><input id="query" type="search" placeholder="Search programs, factors or evidence" aria-label="Search table"><select id="status" aria-label="Filter recommendation"><option value="">All recommendation labels</option>{''.join(f'<option>{e(s)}</option>' for s in statuses)}</select><span id="count"></span></div>
<div class="scroll"><table><thead><tr>{''.join(f'<th>{e(h)}</th>' for h in headers)}</tr></thead><tbody>{''.join(body)}</tbody></table></div>
<h2>Sources used in this table</h2><p>Design grade and alignment are distinct. Current program rules do not establish additional effects. One analyst performed extraction and a consistency pass; no independent second review is claimed.</p><ul>{source_html}</ul>
<script>const rows=[...document.querySelectorAll('tbody tr')];const query=document.querySelector('#query'),status=document.querySelector('#status');function filter(){{let n=0;for(const row of rows){{row.hidden=!(row.textContent.toLowerCase().includes(query.value.toLowerCase())&&(!status.value||row.dataset.status===status.value));if(!row.hidden)n++;}}document.querySelector('#count').textContent=n+' of '+rows.length+' pathways';}}query.addEventListener('input',filter);status.addEventListener('change',filter);filter();</script></html>'''
    (ROOT/'reports/incentive_direction_recommendations.html').write_text(output)
    write_json(ROOT/'reports/application_build.json', dict(pathways=len(table), local_pathways=int(table.pathway_id.str.startswith('L').sum()),
               external_references=int(table.pathway_id.str.startswith('R').sum()), evidence_records=len(evidence['evidence_records']),
               empirical_numerical_weights=0, numerical_planning_scenarios=int(table.estimate_status.eq('government_assumption_scenario').sum()),
               recommendation_counts=table.recommendation_status.value_counts().to_dict(), scenario_grid_rows=len(read(ROOT/'reports/planning_scenarios.csv')),
               independent_reviewers=1, protocol_sha256=sha(ROOT/'APPLICATION_PROTOCOL.md'), built_utc=datetime.now(timezone.utc).isoformat()))


def main():
    report(*build_tables())
    print('Built detailed CSV, filterable HTML, findings, evidence tables and planning-scenario grid.', flush=True)


if __name__ == '__main__':
    main()

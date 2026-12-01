"""V2: source-traceable qualitative indices; saved HQ diagnostics stay unchanged."""
import html
import itertools
import json
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parent
FINDINGS=REPO/'findings'
DIMS=['authority','metric_fit','reach','additionality','delivery','cost_capacity','timing_persistence','transferability']
PARENTS={'tech_x_computer_math_intensity':'soc_computer_math_jobs_per_1000',
 'financials_x_finance_share':'cbp_finance_insurance_share_2023','health_care_x_health_share':'cbp_health_social_share_2023',
 'industrial_x_manufacturing_share':'cbp_manufacturing_share_2023'}
def read(p):return pd.read_csv(p,float_precision='round_trip')
def load(p):return json.loads(p.read_text())
def save(p,rows):
    p.parent.mkdir(parents=True,exist_ok=True)
    f=rows if isinstance(rows,pd.DataFrame) else pd.DataFrame(rows)
    f.to_csv(p,index=False);return f
def positive(x):return np.where(np.asarray(x)>1e-12,np.asarray(x),0.)
def share(x):
    x=np.asarray(x,float)
    total=np.nansum(x)
    return 100*x/total if total>0 else np.full(len(x),np.nan)
def label(f):
    names={'log_msa_private_employment':'Private employment level','log_msa_population':'Resident population','log_msa_gdp':'Metro GDP',
      'log_msa_private_average_pay':'Average private pay','private_establishments_per_1000_jobs':'Employer establishment density',
      'cbp_management_employment_share_2023':'Management-company industry share','project_property_carrying_cost_pv':'Project property carrying cost (outside R1)',
      'usable_project_sites':'Usable project sites (outside R1)'}
    return names.get(f,f.replace('_',' ').replace('soc ','Occupational: ').replace('cbp ','Industry: '))

def make_pathways(register,profiles):
    """Pre-existing source register defines candidate mechanisms, not model ranks."""
    pairs=[(r.feature,p) for r in register.itertuples() if pd.notna(r.program_ids) for p in r.program_ids.split(';')]
    pairs += [(f,'P12') for f in ['log_msa_private_employment','msa_private_employment_growth_q4_2023_2024']]
    pairs += [(f,p) for p in ['P13','P14'] for f in ['soc_computer_math_jobs_per_1000','log_msa_private_average_pay']]
    pairs += [(f,p) for p in ['P15','P16'] for f in ['log_msa_private_employment','log_msa_private_average_pay']]
    pairs += [('log_msa_private_employment','P17'),('project_property_carrying_cost_pv','P02'),('usable_project_sites','P04')]
    result=[]; lookup=register.set_index('feature')
    for i,(factor,pid) in enumerate(pairs,1):
        program=profiles[pid]; scores=list(program['profile']); why={}
        if factor in lookup.index:
            item=lookup.loc[factor]
            scores[0]=min(scores[0],int(item.authority_control_0_3));scores[1]=int(item.metric_proximity_0_3)
            why['authority']='Factor control capped by the existing input assessment, rather than power to award money.'
            why['metric_fit']='Existing exact-measurement assessment: '+item.rationale
            if factor=='log_msa_private_employment' and pid in ['P01','P03','P12']:
                scores[1]=2;why['metric_fit']='Contracted/credited private jobs are a measurable intermediate: log((J+delta_J)/J). Net additionality unresolved.'
            if factor.startswith('cbp_') and not factor.startswith('cbp_management'):
                scores[1]=2;why['metric_fit']='Target NAICS jobs translate through (N+delta_N)/(D+delta_D)-N/D. Coding, private-employer universe and net effects are conditions.'
            if factor.startswith('soc_') and factor.endswith('jobs_per_1000') and pid in ['P06','P07','P13','P14']:
                if any(x in factor for x in ['computer_math','architecture_engineering','business_financial','office_admin']):
                    scores[1]=2;why['metric_fit']='Occupation-coded placements translate through 1000*((O+delta_O)/(T+delta_T)-O/T). SOC, demand, displacement and net positions require verification.'
            if factor=='log_msa_private_average_pay' and pid in ['P06','P07','P13','P14']:
                scores[1]=2;why['metric_fit']='Wage/upskilling intermediate translates through payroll/jobs and composition; participant pay is not regional mean pay.'
            if factor=='transit_commute_share_2024':
                scores[1]=0;why['metric_fit']='General streets/site financing does not specify a funded transit-service or commuter-mode intervention.'
            scores[2]=0 if factor in ['log_msa_private_employment','msa_private_employment_growth_q4_2023_2024'] else 1
            why['reach']=('No substantiated movement at the full MSA employment denominator.' if scores[2]==0 else
                          'Narrow eligible City/district/worker scope; exact metro coverage unverified.')
        else:
            scores=[2,3,2,1,1,1,1,2]
            why['authority']='Agency influence on eligible project inputs, conditional on agreement.'
            why['metric_fit']='Direct property/site measure, outside R1; never assigned borrowed importance.'
            why['reach']='Project-level eligible scope, not claimed metro coverage.'
        gate=int(program['availability'] and scores[0]>0 and scores[1]>0)
        reason=('Conditional on a qualifying future case; no actual address/award certified.' if gate else
                'No identified exact-factor/current route for this scoped program; not a universal zero policy effect.')
        if pid=='P17':reason='DOR status excludes new awards under the legacy credit.'
        why.update(additionality='1 is a plausible conditional mechanism without an identified exact local counterfactual, not an empirical positive-effect finding.',
                   delivery=program['basis'],cost_capacity='Published schedules support 2 where available; partial/case-specific full costs support 1. Full partner/admin liabilities remain conditions.',
                   timing_persistence='2 denotes a specified within-horizon schedule/maintenance rule; 1 denotes plausible timing with durability unknown.',
                   transferability='Local route but exact metro-factor effect unmeasured; no universal causal rate transferred.')
        row=dict(pathway_id=f'Q{i:03}',program_id=pid,program=program['name'],factor=factor,factor_label=label(factor),gate=gate,gate_reason=reason,
                 requires_state_partner=program['partner'],eligibility=program['eligibility'],source_ids=';'.join(program['sources']),horizon_years=5,
                 planning_budget_pv_2026_usd=1000000,score_basis='Analyst judgment from official rules/mechanisms, not an empirical effect',
                 local_effect_evidence='D / exact local causal effect unestimated',target_scope='Eligible City cases plus explicitly named partners',
                 confidence='Provisional: source rules stronger than effect/reach/full-cost evidence')
        for d,s in zip(DIMS,scores):
            low=max(0,s-1);high=min(3,s+1)
            if d in ['authority','metric_fit']:low=max(1,s-1) if s else 0
            if d=='delivery':low=min(s,1)
            if s==0 and d in ['authority','metric_fit']:high=0
            row.update({d:s,d+'_low':low,d+'_high':high,d+'_rationale':why[d]})
        result.append(row)
    exclusion=next(r for r in result if r['factor']=='private_establishments_per_1000_jobs' and r['program_id']=='P05').copy()
    exclusion.update(pathway_id='QX1',gate=0,gate_reason='Fortune parent fails young/small recipient conditions; subsidiary eligibility not inferred.',target_scope='Fortune parent as direct recipient',reach=0)
    exclusion.update(reach_low=0,reach_high=0,reach_rationale='This explicitly scoped direct-parent recipient is excluded; separate small-employer ecosystem path remains.')
    result.append(exclusion)
    return pd.DataFrame(result)

def feasible(paths,weights,case='base',city=False):
    fields=[d+('' if case=='base' else '_'+case) for d in DIMS]
    w=np.asarray(weights,float);w=w/w.sum()
    values=100*(paths[fields].to_numpy(float)/3).dot(w)
    gates=paths.gate.to_numpy(bool)
    if city:gates &= ~paths.requires_state_partner.to_numpy(bool)
    return np.where(gates,values,0.)

def winners(paths,weights,case='base',city=False):
    out={}
    for factor,group in paths.assign(value=feasible(paths,weights,case,city)).groupby('factor',sort=False):
        ok=group[group.gate.eq(1)]
        if city:ok=ok[~ok.requires_state_partner]
        complete=ok.dropna(subset=['value'])
        if ok.empty:out[factor]=(0.,'','','')
        elif complete.empty:out[factor]=(np.nan,'','','')
        else:
            top=complete[complete.value.ge(complete.value.max()-1e-10)].sort_values(['program_id','pathway_id'])
            out[factor]=(float(top.value.iloc[0]),top.pathway_id.iloc[0],top.program.iloc[0],';'.join(sorted(top.program_id.unique())))
    return out

def build():
    cfg=load(ROOT/'config/scoring_rubric.json'); profiles={p['id']:p for p in load(ROOT/'config/program_profiles.json')['programs']}
    register=read(ROOT/'tables/parameter_assessment.csv'); paths=make_pathways(register,profiles)
    save(ROOT/'tables/scored_program_inventory.csv',[dict(program_id=p['id'],program=p['name'],source_ids=';'.join(p['sources']),requires_state_partner=p['partner'],availability_gate=p['availability'],eligibility=p['eligibility'],basis=p['basis']) for p in profiles.values()])
    audit=[dict(pathway_id=r['pathway_id'],factor=r['factor'],program_id=r['program_id'],dimension=d,low=r[d+'_low'],base=r[d],high=r[d+'_high'],
                source_ids=r['source_ids'],rationale=r[d+'_rationale'],basis='Analyst rating: source provides facts, not score') for r in paths.to_dict('records') for d in DIMS]
    save(ROOT/'tables/scoring_dimension_audit.csv',audit)
    signals=read(ROOT/'reports/predictive_signals.csv')
    factors=signals[signals.population.eq('original49') & signals.signal_type.eq('factor')].copy()
    factors['factor']=factors.signal_id;factors['factor_label']=factors.factor.map(label)
    factors['predictive_share_pct']=share(positive(factors.count_mae))
    factors['predictive_rank']=factors.predictive_share_pct.where(factors.predictive_share_pct.gt(0)).rank(method='min',ascending=False)
    factors['source_block']=factors.factor.map(register.set_index('feature').source_block)
    factors['raw_importance_note']='Model-reliance index share, not additive explained HQ presence; raw negative values retained.'
    base=winners(paths,cfg['base_weights']);city=winners(paths,cfg['base_weights'],city=True)
    low=winners(paths,cfg['base_weights'],'low');high=winners(paths,cfg['base_weights'],'high')
    table=factors.copy()
    for key,pos in [('feasibility_pct',0),('best_pathway',1),('best_program',2),('tied_best_program_ids',3)]:
        table[key]=[base.get(f,(0,'','',''))[pos] for f in table.factor]
    for key,win in [('feasibility_low_pct',low),('feasibility_high_pct',high),('city_only_feasibility_pct',city)]:
        table[key]=[win.get(f,(0,'','',''))[0] for f in table.factor]
    table['combined_score']=table.predictive_share_pct*table.feasibility_pct/100
    table['adjusted_priority_pct']=share(table.combined_score)
    table['adjusted_rank']=table.combined_score.where(table.combined_score.gt(1e-12)).rank(method='min',ascending=False)
    table['rank_change']=table.predictive_rank-table.adjusted_rank
    table['city_only_priority_pct']=share(table.predictive_share_pct*table.city_only_feasibility_pct/100)
    table['source_ids']=table.best_pathway.map(paths.set_index('pathway_id').source_ids).fillna('')
    chosen=paths.set_index('pathway_id')
    for field in ['eligibility','gate_reason','confidence',*DIMS]:
        table[field]=table.best_pathway.map(chosen[field])
    table['recommendation']=[('Conditional relative incentive priority' if a>0 else 'No positive incremental predictive signal; pathway may have other value' if i<=1e-12 else
                             'Predictive context / no identified current exact-factor pathway') for a,i in zip(table.combined_score,table.count_mae)]
    table['empirical_factor_effect']='Unestimated; index is not a success probability or fraction of factor moved'
    table['scope']=cfg['scope'];table['horizon_years']=5;table['planning_budget_pv_2026_usd']=1000000
    split=read(ROOT/'reports/signal_partition_summary.csv');split=split[split.population.eq('original49')].set_index(['partition','signal_id'])
    predictive={'repeat_mean':factors.set_index('factor').count_mae,'lower_interval':factors.set_index('factor').count_mae_low}
    for name in ['provided',*[f'random_{i}' for i in range(1,6)]]:predictive[name]=split.loc[name].count_mae.reindex(table.factor)
    grid=[]
    for (wn,weights),case,scope,(pn,raw) in itertools.product(cfg['weight_scenarios'].items(),['low','base','high'],['city','partners'],predictive.items()):
        win=winners(paths,weights,case,scope=='city');p=share(positive(raw.reindex(table.factor).to_numpy()))
        f=np.array([win.get(x,(0,'','',''))[0] for x in table.factor]);a=p*f/100;w=share(a)
        rmin=pd.Series(a).where(a>1e-12).rank(method='min',ascending=False).to_numpy()
        rmax=pd.Series(a).where(a>1e-12).rank(method='max',ascending=False).to_numpy()
        scenario=f'{wn}|{case}|{scope}|{pn}'
        grid.extend(dict(scenario=scenario,factor=x,predictive_share_pct=p[i],feasibility_pct=f[i],combined_score=a[i],priority_pct=w[i],
                         rank_min=rmin[i],rank_max=rmax[i],top_three=bool(rmax[i]<=3),best_pathway=win.get(x,(0,'','',''))[1]) for i,x in enumerate(table.factor))
    grid=save(ROOT/'reports/scoring_scenarios.csv',grid)
    stability=grid.groupby('factor').agg(rank_min=('rank_min','min'),rank_max=('rank_max','max'),top_three_grid_fraction=('top_three','mean'),
                ranked_grid_cases=('rank_min','count'),priority_min_pct=('priority_pct','min'),priority_max_pct=('priority_pct','max')).reset_index()
    stability['grid_cases']=grid.scenario.nunique();save(ROOT/'reports/scoring_stability.csv',stability)
    table=table.merge(stability,on='factor',validate='one_to_one')
    for child,parent in PARENTS.items():
        factors=pd.concat([factors,pd.DataFrame([dict(factor=child,factor_label=label(child),source_block='Derived interaction',raw_importance_note='Inherits '+parent+'; no independent share')])],ignore_index=True)
        table=pd.concat([table,pd.DataFrame([dict(factor=child,factor_label=label(child),source_block='Derived interaction',recommendation='Inherit '+parent+'; no separate policy weight',empirical_factor_effect='Dependent input')])],ignore_index=True)
    for nonr1 in ['project_property_carrying_cost_pv','usable_project_sites']:
        value,pid,name,ties=base[nonr1]
        extra=dict(factor=nonr1,factor_label=label(nonr1),source_block='Complementary project measure',feasibility_pct=value,
                best_pathway=pid,best_program=name,tied_best_program_ids=ties,source_ids=paths.set_index('pathway_id').loc[pid,'source_ids'],
                recommendation='Practical project pathway outside R1; no borrowed predictive share or combined rank',empirical_factor_effect='Direct project outcomes require separate evaluation',
                scope=cfg['scope'],horizon_years=5,planning_budget_pv_2026_usd=1000000)
        extra.update({field:chosen.loc[pid,field] for field in ['eligibility','gate_reason','confidence',*DIMS]})
        table=pd.concat([table,pd.DataFrame([extra])],ignore_index=True)
    factors=factors.sort_values(['predictive_share_pct','factor'],ascending=[False,True],na_position='last')
    table=table.sort_values(['adjusted_priority_pct','predictive_share_pct','factor'],ascending=[False,False,True],na_position='last')
    save(ROOT/'tables/factor_predictive_strength.csv',factors);save(ROOT/'tables/factor_practical_priorities.csv',table)
    for case in ['low','base','high']:paths['feasibility_'+case+'_pct']=feasible(paths,cfg['base_weights'],case)
    save(ROOT/'tables/pathway_feasibility_scores.csv',paths);save(ROOT/'tables/incentive_direction_recommendations.csv',paths)
    save(ROOT/'tables/application_factor_coverage.csv',[dict(feature=r.feature,source_block=r.source_block,
          pathway_ids=';'.join(paths.loc[paths.factor.eq(r.feature),'pathway_id']),
          treatment='Inherit '+PARENTS[r.feature] if r.feature in PARENTS else 'Source factor; retain raw signal and context/gate status') for r in register.itertuples()])
    meanings={'predictive_share_pct':'Normalized positive source-factor MAE importance; totals 100%, not additive explanation',
      'feasibility_pct':'Highest complete eligible 0-3 rubric pathway index /100; not success probability or attainable fraction',
      'combined_score':'Predictive share times feasibility/100 before normalization',
      'adjusted_priority_pct':'Normalized positive combined score; relative incentive direction, not spending share',
      'top_three_grid_fraction':'Fraction of the declared 240 cases with maximum tied rank <=3; not statistical confidence',
      'rank_min':'Best rank among positive modeled products in the grid; blank when never ranked',
      'rank_max':'Worst rank among positive modeled products in the grid; blank when never ranked',
      'source_ids':'References in sources/scoring_sources.json and SCORING_SOURCES.md',
      'tied_best_program_ids':'All equal-scoring routes; displayed lowest-ID label does not imply superiority'}
    save(ROOT/'tables/application_data_dictionary.csv',[dict(field=c,meaning=meanings.get(c,c.replace('_',' ')+'; see protocol and source audit'),missing='Blank: unestimated/not applicable; zero index: explicit gate/no positive modeled product, not zero causal effect') for c in table.columns])
    summary=dict(version='2.0',date='2026-11-30',factor_rows=len(factors),source_factors=38,dependent_inputs=4,practical_rows=len(table),pathways=len(paths),
                 dimensions=8,scenario_cases=int(grid.scenario.nunique()),ranked_factors=int(table.adjusted_priority_pct.gt(0).sum()),
                 predictive_share_total=float(factors.predictive_share_pct.sum()),adjusted_share_total=float(table.adjusted_priority_pct.sum()),raw_combined_total=float(table.combined_score.sum()),
                 predictive_mass_with_modeled_pathway=float(table.loc[table.feasibility_pct.gt(0),'predictive_share_pct'].sum()),factor_assessment_coverage_pct=100,
                 empirical_local_factor_effect_coverage_pct=0,scoring_sources=len(load(ROOT/'sources/scoring_sources.json')['sources']),new_model_fits=0,
                 interpretation='Conditional relative investment directions; no causal/budget interpretation')
    summary['input_hashes']={str(p.relative_to(REPO)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'config/scoring_rubric.json',ROOT/'config/program_profiles.json',ROOT/'sources/scoring_sources.json',ROOT/'scripts/application_build.py']}
    (ROOT/'reports/scoring_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (ROOT/'reports/application_build.json').write_text(json.dumps(summary,indent=2)+'\n')
    render(factors,table,paths,summary)
    print(json.dumps(summary,indent=2),flush=True)

def fmt(x):
    if pd.isna(x):return '—'
    return f'{x:.2f}' if isinstance(x,(float,np.floating,int,np.integer)) and not isinstance(x,bool) else str(x)

def html_table(title,data,columns,notice):
    e=html.escape
    rows=[]
    for r in data.to_dict('records'):
        cells=[]
        for k,_ in columns:
            content=e(fmt(r.get(k)))
            if k=='factor_label' and 'feasibility_pct' in r:
                dimensions='; '.join(d.replace('_',' ')+': '+fmt(r.get(d)) for d in DIMS)
                content+='<details><summary>Pathway details</summary><p>'+e(fmt(r.get('factor','')))+'<br>'+e(fmt(r.get('best_pathway','')))+'<br>'+e(fmt(r.get('source_ids','')))+'<br>'+e(fmt(r.get('tied_best_program_ids','')))+' (tied program IDs)</p><p>'+e(fmt(r.get('eligibility','Not applicable to independent factor scoring')))+'<br>'+e(fmt(r.get('confidence','')))+'<br>'+e(dimensions)+'</p><p>Five-year horizon; $1m PV planning envelope. Full actual cost/dose and participant/project eligibility require verification. No appropriation implied.</p><p>'+e(fmt(r.get('empirical_factor_effect','')))+'<br>'+e(fmt(r.get('recommendation','')))+'<br>City-led priority: '+e(fmt(r.get('city_only_priority_pct')))+'%</p></details>'
            cells.append('<td>'+content+'</td>')
        rows.append('<tr>'+''.join(cells)+'</tr>')
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title>
<style>body{{font:15px/1.5 system-ui;margin:28px;color:#193340;background:#f5f7fa}}.notice{{max-width:1150px;background:#fff2d0;padding:18px;border-left:5px solid #ba841d}}.scroll{{overflow:auto}}table{{border-collapse:collapse;min-width:1400px;background:white}}th,td{{text-align:left;padding:12px;border-bottom:1px solid #d5e0e6;vertical-align:top;max-width:300px;overflow-wrap:anywhere}}th{{background:#173e50;color:white}}input{{font:inherit;padding:10px;min-width:320px;margin:18px 0}}a{{color:#086780}}[hidden]{{display:none}}</style>
<h1>{e(title)}</h1><p>Version 2 · 30 November 2026 · HQ benchmark unchanged</p><p class="notice">{e(notice)}</p>
<p><a href="../results.md">Findings</a> · <a href="../process.md">Process</a> · <a href="../../incentive_weighting/SCORING_SOURCES.md">Scoring sources</a> · <a href="../../incentive_weighting/SCORING_FRAMEWORK.md">Equations and rubric</a> · <a href="../../incentive_weighting/tables/pathway_feasibility_scores.csv">All pathway scores</a></p>
<input type="search" id="search" aria-label="Search factors and programs" placeholder="Search factors or programs"><span id="count"></span><div class="scroll"><table><thead><tr>{''.join('<th>'+e(t)+'</th>' for _,t in columns)}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<script>const rows=[...document.querySelectorAll('tbody tr')],q=document.querySelector('#search');function filter(){{let n=0;for(const row of rows){{row.hidden=!row.textContent.toLowerCase().includes(q.value.toLowerCase());if(!row.hidden)n++;}}document.querySelector('#count').textContent=n+' / '+rows.length+' rows';}}q.addEventListener('input',filter);filter();</script></html>'''

def render(factors,table,paths,s):
    dest=FINDINGS/'deliverables';dest.mkdir(parents=True,exist_ok=True)
    c1=[('factor_label','Factor'),('factor','Exact input'),('source_block','Domain'),('count_mae','Raw MAE increase'),('count_mae_low','Descriptive interval low'),
        ('count_mae_high','Descriptive interval high'),('predictive_share_pct','Predictive share %'),('predictive_rank','Rank'),('positive_partitions','Positive partitions /6'),('raw_importance_note','Interpretation')]
    c2=[('factor_label','Factor / details'),('predictive_share_pct','Predictive %'),('best_program','Highest-scoring modeled route'),('feasibility_low_pct','Feasibility low'),
        ('feasibility_pct','Feasibility /100'),('feasibility_high_pct','Feasibility high'),('adjusted_priority_pct','Adjusted share %'),('adjusted_rank','Rank'),
        ('rank_min','Grid best rank'),('rank_max','Grid worst rank'),('top_three_grid_fraction','Top-three grid fraction'),('ranked_grid_cases','Ranked cases /240')]
    notices=['38 source factors have normalized positive-importance shares totaling 100%; four derived inputs inherit parents. Raw negative values remain. Shares describe model reliance, not additive explained HQ presence. Correlations and uncertainty matter.',
      f'Feasibility is an analyst index, not a success probability or fraction moved. Adjusted shares total 100% of positive combined scores. Absolute combined total: {s["raw_combined_total"]:.2f}/100. Modeled-route coverage: {s["predictive_mass_with_modeled_pathway"]:.2f}% of original positive predictive mass. No automatic budget allocation. Grid frequencies are not confidence levels.']
    for name,data,cols,notice,title in zip(['deliverable_1_hq_predictive_strength','deliverable_2_practical_incentive_priorities'],[factors,table],[c1,c2],notices,
            ['Deliverable 1: What helps predict HQ presence','Deliverable 2: Where practical incentive opportunities appear strongest']):
        save(dest/(name+'.csv'),data)
        markup=html_table(title,data,cols,notice);(dest/(name+'.html')).write_text(markup)
        local=markup.replace('href="../results.md"','href="../../findings/results.md"').replace('href="../process.md"','href="../../findings/process.md"').replace('href="../../incentive_weighting/','href="../')
        (ROOT/'reports'/(name+'.html')).write_text(local)
    lines=['# Quantitative incentive direction results','','Version 2 · 30 November 2026. HQ benchmark and saved diagnostics unchanged.','',
       f'Predictive shares total {s["predictive_share_total"]:.2f}%; adjusted shares total {s["adjusted_share_total"]:.2f}%. Absolute combined total: {s["raw_combined_total"]:.2f}/100. Modeled-route coverage: {s["predictive_mass_with_modeled_pathway"]:.2f}% of original positive predictive mass. Empirical local factor-effect coverage remains zero.','',
       '| Factor | Predictive % | Feasibility /100 | Adjusted % | Program route |','| --- | ---: | ---: | ---: | --- |']
    for r in table[table.adjusted_priority_pct.gt(0)].head(8).itertuples():lines.append(f'| {r.factor_label} | {r.predictive_share_pct:.2f} | {r.feasibility_pct:.2f} | {r.adjusted_priority_pct:.2f} | {r.best_program} |')
    lines+=['','These are conditional relative incentive directions, not causal effects or spending percentages. All tied routes remain visible; display tie-breaking does not establish superiority. Population, GDP and management-company concentration remain important predictive context where no independent exact-factor route is identified.','',
       'Five weight vectors × three assessment bounds × eight predictive cases × two scopes = 240 explicit grid cases. Top-three fractions describe this grid, not confidence. City-led and named-partner scopes are distinct. Zero base shares do not establish a program has no public value.','',
       'See [equations and rubric](SCORING_FRAMEWORK.md), [scoring sources](SCORING_SOURCES.md), [Deliverable 1](../findings/deliverables/deliverable_1_hq_predictive_strength.html) and [Deliverable 2](../findings/deliverables/deliverable_2_practical_incentive_priorities.html).','']
    (ROOT/'DIRECTION_RECOMMENDATIONS.md').write_text('\n'.join(lines))

if __name__=='__main__':build()

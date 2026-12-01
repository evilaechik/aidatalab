"""Prepare research tables and verify coverage, references and frozen inputs.

Only the standard library is needed. Curated judgments below are qualitative;
this script never fits a model, changes benchmark data or estimates weights.
"""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
DATE = '2026-11-28'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(path, rows, fields=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields or list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


# A primary-source registry: original research, official rules and public reports.
SOURCES = [
 ('S01','Bartik: But For Percentages for Economic Development Incentives','2018','https://research.upjohn.org/up_workingpapers/289/','Research synthesis','Typical decision additionality estimated at 2–25% across heterogeneous studies.','Not a universal parameter, confidence interval or Atlanta estimate.','Reviewed original abstract'),
 ('S02','Slattery and Zidar: Evaluating State and Local Business Incentives','2020','https://www.aeaweb.org/articles?id=10.1257/jep.34.2.90','Research and location comparison','Distinguishes direct industry employment gains from broader growth.','Does not identify each R1 factor response or a universal HQ effect.','Reviewed original article abstract'),
 ('S03','Criscuolo et al.: Some Causal Effects of an Industrial Policy','2019','https://www.aeaweb.org/articles?id=10.1257/aer.20160034','Quasi-experimental research','UK manufacturing subsidy effects differ by firm size.','External setting and small-firm results have weak direct Fortune-HQ transfer.','Reviewed original article abstract'),
 ('S04','MDRC: Effects of Sector-Focused Training After 10 Years','2025-09','https://www.mdrc.org/work/publications/effects-sector-focused-training-after-10-years','Randomized evaluation','Long-run earnings effects vary substantially across four providers.','Participant earnings are not metro degree/occupation shares or HQ decisions.','Reviewed full official summary'),
 ('S05','Bartik: Effects of Tulsa Remote on Inducing Moves to Tulsa','2025-05','https://research.upjohn.org/up_technicalreports/50/','Observational evaluation and simulation','Induced household moves estimated using approved and non-approved applicants.','Program-sponsored; selection assumptions; households rather than corporate HQs.','Reviewed original abstract and sponsorship'),
 ('S06','Upjohn: Benefits and Costs of Incentives for Clean Energy Projects','2026-06','https://research.upjohn.org/up_technicalreports/57/','Project evaluation and modeling','Specialized 50-project results differ from generic incentive estimates.','Model-based estimates and specialized sector; not an observed universal success rate.','Reviewed original abstract and sponsorship'),
 ('S07','OECD/JRC: Handbook on Constructing Composite Indicators','2008','https://www.oecd.org/en/publications/handbook-on-constructing-composite-indicators-methodology-and-user-guide_9789264043466-en.html','Methodological guidance','Documents judgment, normalization, aggregation and ranking sensitivity.','Does not validate any proposed local scoring coefficients.','Reviewed publisher record and indexed handbook sensitivity section'),
 ('S08','HM Treasury: The Green Book 2026','2026; updated 2026-10-28','https://www.gov.uk/government/publications/the-green-book--2/the-green-book-2026','Official appraisal guidance','Defines counterfactual additionality, displacement, substitution and leakage.','Conceptual guidance; not a Georgia mandate or an empirical effect estimate.','Reviewed relevant HTML sections'),
 ('S09','scikit-learn: Permutation feature importance','Current 2026 documentation','https://scikit-learn.org/stable/modules/permutation_importance.html','Official technical documentation','Importance measures model reliance; correlation can obscure individual reliance.','No causal interpretation; current docs do not change the pinned model runtime.','Reviewed metric, algorithm and correlated-feature sections'),
 ('S10','scikit-learn: StandardScaler','Current 2026 documentation','https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html','Official technical documentation','Centering and scaling explain cancellation of constant input multipliers.','Mathematical implication is our derivation; no model refit performed.','Reviewed formula and fitted-transform definition'),
 ('S11','scikit-learn: Principal component analysis','Current 2026 documentation','https://scikit-learn.org/stable/modules/decomposition.html#pca','Official technical documentation','PCA targets directions of variance rather than policy interventions.','Not evidence that PCA improves this benchmark.','Reviewed PCA description'),
 ('S12','Strobl et al.: Conditional variable importance for random forests','2008','https://pmc.ncbi.nlm.nih.gov/articles/PMC2491635/','Original methodological research','Shows the importance of dependence-aware interpretation.','Random-forest method is not automatically an R1 logistic procedure.','Reviewed original methodological abstract/discussion'),
 ('C01','Invest Atlanta: Bonds Loans Grants and Incentives','Current 2026 rules page','https://www.investatlanta.com/site-selectors/resources/bonds-loans-grants-incentives','Official program rules','Names EOF, lease-purchase and manufacturing financing tools and eligibility.','Program existence does not establish additionality; operative agreements govern.','Reviewed program criteria and requirements'),
 ('C02','Invest Atlanta: Tax Allocation District Financing','Current 2026 rules page','https://www.investatlanta.com/developers/opportunities-incentives/tax-allocation-district-financing','Official program rules','District-based infrastructure and redevelopment mechanism.','Not metro-wide reach or a causal evaluation.','Reviewed financing and geography sections'),
 ('C03','Invest Atlanta: New and Emerging Technology Business Tax Waiver','Current 2026 rules page','https://www.investatlanta.com/businesses/startups-creatives/new-and-emerging-technology-business-tax-waiver','Official program rules','Young qualifying businesses below $1m revenue; time-limited tax/fee waiver.','Startup eligibility is not a Fortune-company HQ tool or Fortune sector definition.','Reviewed eligibility and FAQ'),
 ('C04','TCSG: Georgia Quick Start','Current 2026 rules page','https://www.tcsg.edu/quick-start/','Official program description','Customized training for qualified businesses through State/college delivery.','Training availability is not a causal local factor effect.','Reviewed official description'),
 ('C05','Invest Atlanta homepage: 2025 reported results','2025 results; accessed 2026','https://www.investatlanta.com/','Agency-reported outputs','2025 created/retained jobs, investment and housing outputs.','No comparable applicant denominator or untreated counterfactual supplied.','Reviewed official displayed totals'),
 ('C06','Invest Atlanta: Impact and Insights','2026 snapshot','https://www.investatlanta.com/impact-insights','Agency-reported outputs and scope','City-limit scope and a separately labeled 2026 activity snapshot.','Dynamic snapshot; different period/definitions from 2025 totals.','Reviewed displayed snapshot; do not annualize'),
 ('C07','City Auditor: Tax Allocation District Follow-Up','2026-06','https://www.atlaudit.org/tax-allocation-district-follow-up---june-2026.html','Official audit summary','Calls for measurable redevelopment goals.','Direct page and PDF retrieval returned 404; no quantitative full-report inference used.','Indexed primary summary only; corroborated by C08'),
 ('C08','Invest Atlanta response to 2026 TAD audit','2026-06-04','https://www.investatlanta.com/about-us/news-press/2026-tax-allocation-district-tad-audit-finds-significant-program-performance-progress-by-invest-atlanta-and-city-of-atlanta','Official agency response','Acknowledges recommendations on measurement and project-to-outcome reporting.','Agency response is not an independent effectiveness evaluation.','Reviewed recommendations and implementation response'),
 ('C09','Invest Atlanta: Annual Reports Statements and Records','Current 2026 index','https://www.investatlanta.com/about-us/statements-records','Official disclosure index','Links 2025 annual report and financial/public records.','FlippingBook report text not accessible; 2025 metrics verified from C05 instead.','Index reviewed; annual-report viewer could not be read'),
 ('C10','Austin: Business Expansion Program','Current 2026 rules page','https://www.austintexas.gov/economic-development/programs/business-expansion-program','Official program rules','Annual pay-for-performance conditional on compliance.','No causal success rate or full cohort reconstruction performed.','Reviewed program description'),
 ('C11','Austin: Place-Based Enhancement Program','Current 2026 rules page','https://www.austintexas.gov/economic-development/place-based-enhancement-program','Official program rules','Commercial-affordability program for defined business/community uses.','Do not translate to residential metro median rent.','Reviewed program description'),
 ('C12','Austin: Business Incentives and linked disclosures','Current 2026 disclosure page','https://www.austintexas.gov/economic-development/programs/business-incentives','Official rules and data index','Links agreement, payment and compliance datasets.','Open-data links reviewed; longitudinal cohort dataset not analyzed.','Reviewed program and disclosure links'),
 ('C13','NYCIDA FY2025 performance attachment in September board minutes','2025-09-29; FY2025','https://edc.nyc/sites/default/files/2025-12/NYCIDA-September-29-2025-board-meeting-minutes-approved-at-november-meeting.pdf','Agency performance report','Reports contract activity, field visits and no-default good standing.','Compliance is not causal success; tax revenues identified as projected.','PDF pages 68–69 visually inspected, including footnotes'),
 ('C14','NY State Comptroller: NYCIDA business tax-break administration audit','2024-06-12','https://www.osc.ny.gov/press/releases/2024/06/dinapoli-nyc-ida-needs-improve-its-administration-business-tax-breaks-and-monitoring-job-creation','Independent public audit','Identifies financial-vetting and monitoring problems in sampled projects.','Sampled process audit is not a treatment-effect estimate.','Reviewed official audit summary'),
 ('C15','TCSG: Services for Employers and Trainers','Current 2026 rules page','https://www.tcsg.edu/worksource/worksource-georgia-services/services-for-employers-trainers/','Official program description','Explains on-the-job/customized training and relevant participant eligibility.','Eligibility and delivery do not establish net additional regional skilled jobs.','Reviewed official service descriptions'),
]

# Program IDs allow every parameter route to be inspected without duplicate prose.
PROGRAMS = [
 ('P01','Invest Atlanta Economic Opportunity Fund','Invest Atlanta / City','Eligible City projects','Project-specific facilities, relocation and training support','Potential project cost/capacity pathway; regional first stage unestimated','C01'),
 ('P02','Invest Atlanta Lease Purchase Bonds','Invest Atlanta and relevant assessment partners','Eligible City real/personal-property projects','Property financing / assessment schedule','Targets project carrying cost; not residential rent or regional prices','C01'),
 ('P03','Invest Atlanta Industrial Revenue Bonds','Invest Atlanta / relevant financing partners','Eligible manufacturing facilities in City','Facility financing','Manufacturing-specific; not automatic office-HQ eligibility','C01'),
 ('P04','Invest Atlanta Tax Allocation District financing','Invest Atlanta / City and participating taxing jurisdictions','Eligible sites in designated districts','Infrastructure and redevelopment','Local reach; net metro spillovers/additionality unestimated','C02;C08'),
 ('P05','New and Emerging Technology Business Tax Waiver','City occupation-tax / business-license administration','Qualifying young small technology businesses','Occupation tax and fee relief','Direct startup cost route; Fortune-company mismatch','C03'),
 ('P06','Georgia Quick Start','State TCSG / Quick Start / college partners','Qualified Georgia businesses','Customized workforce training','Partner scope; training-to-R1-metric translation required','C04'),
 ('P07','WorkSource / TCSG employer training services','Relevant workforce boards / TCSG / employers','Eligible workers, employers and programs','Work-based skills and training support','Eligibility differs from Fortune cohort; occupied-job effects unestimated','C15'),
 ('P08','Austin Business Expansion Program','City of Austin','Eligible local/relocating/expanding projects','Annual performance-based awards','Peer design comparison; not Atlanta authority or a causal success rate','C10;C12'),
 ('P09','Austin Place-Based Enhancement Program','City of Austin','Eligible commercial/community uses','Commercial affordability','Peer example concerns commercial space, not ACS residential median rent','C11'),
 ('P10','New York City Industrial Development Agency','NYCIDA and relevant City/State rules','Eligible projects in five boroughs','Tax/financing assistance and monitoring','Peer compliance definitions; not causal regional factor movement','C13;C14'),
 ('P11','Tulsa Remote','Tulsa Remote program; not Invest Atlanta','Eligible remote-worker households moving to Tulsa','Relocation payment and support','Household/location-specific evaluation; not a corporate-HQ effect','S05'),
]


def parameter(feature, block, role, control, proximity, potential, programs, evidence, required, rationale):
    return dict(feature=feature, source_block=block, policy_role=role,
                authority_control_0_3=control, metric_proximity_0_3=proximity,
                provisional_triage=potential, program_ids=programs, source_ids=evidence,
                required_first_stage=required, rationale=rationale,
                scope='City-only primary; named partners separately', planning_horizon='5 years; 3/10-year sensitivity proposed',
                exact_msa_effect_status='not_estimated', final_feasibility_weight='',
                score_interpretation='Analyst ordinal triage; not probability or estimated causal weight')


def assessments():
    rows = []
    add = lambda *args: rows.append(parameter(*args))
    add('log_msa_private_employment','Scale and growth','predictive_context',1,1,'very_low_macro','P01;P02;P03','C01;S01;S02;S08','Net additional sustained MSA private jobs at feasible budget','Project jobs can change; total MSA scale is a diffuse outcome with displacement and a large denominator.')
    add('log_msa_population','Scale and growth','predictive_context',1,0,'very_low_macro','P04','C02;S05;S08','Net additional MSA residents, persistence and housing capacity','Current local redevelopment tool is not a verified population incentive. Tulsa is a different program/population.')
    add('log_msa_gdp','Scale and growth','predictive_context',1,0,'very_low_macro','P01;P03;P04','C01;C02;S02;S08','Net additional MSA value added rather than project spending','Investment or modeled economic impact is not measured additional regional GDP.')
    add('msa_private_employment_growth_q4_2023_2024','Scale and growth','indirect_outcome_proxy',1,1,'low_indirect','P01;P03;P06','C01;C04;S01;S03','Net additional jobs relative to employment baseline over matched period','Growth is an endogenous regional outcome, not an independently purchased policy input; historical period stays fixed.')
    add('msa_population_growth_2023_2024','Scale and growth','indirect_outcome_proxy',1,0,'very_low_macro','P04','C02;S05;S08','Additional resident inflow/retention versus counterfactual and denominator','Household relocation evidence does not establish an available Atlanta population-growth program.')
    add('bachelors_plus_share_2024','Education','proxy_mismatch',1,0,'low_long_horizon','P06;P07','C04;C15;S04','Net additional residents aged 25+ with bachelors degree and changing population','Short occupational training generally does not award a bachelor degree. Exact-degree and migration effects need separate evidence.')
    add('log_median_household_income','Household costs and access','indirect_outcome_proxy',1,1,'low_indirect','P01;P06;P07','C01;C04;C15;S04','Distributional effect on MSA household median, not participant mean earnings','Participant earnings effects do not establish a shift in the metro household median; household composition matters.')
    add('log_median_gross_rent','Household costs and access','proxy_mismatch',1,0,'low_macro_proxy','P04','C02;C11;S08','Effect of additional housing on ACS residential gross-rent median','Office/commercial lease subsidy is a different price. District housing output is not automatically a metro rent change.')
    add('transit_commute_share_2024','Household costs and access','indirect_outcome_proxy',1,1,'conditional_low_macro','P04','C02;S08','Additional transit commuters and commuter denominator; transport partner commitment','Site access can change locally; commuting share depends on service, residence, mode choice and remote work beyond the agency.')
    add('regional_price_parity_2024','Household costs and access','predictive_context',0,0,'context_only','P02','C01;S02','Effect on broad BEA regional consumption-price index','A property-tax concession changes beneficiary cost, not the broad regional price index; no direct route established.')
    add('log_msa_private_average_pay','Pay levels and relative wages','predictive_context',1,1,'low_indirect','P01;P06;P07','C01;C04;C15;S04','Net payroll/employment and composition effects across MSA private jobs','Agency may affect supported job quality; sector mix and denominator determine metro average pay. Lower pay is not assumed desirable.')
    add('private_establishments_per_1000_jobs','Employer establishment density','conditional_mechanism_proxy',2,1,'conditional_low_macro','P01;P04;P05','C01;C02;C03;S01;S08','Additional employer establishments and jobs; convert both sides of ratio','Startup/site support can reach businesses; consultations or licenses are not employer establishments and Fortune-HQ transfer is indirect.')
    industry_names = {
        'manufacturing':('P03;P04','Facility/plant pathway; manufacturing support does not identify HQ relocation effects.'),
        'retail':('P01;P04','Place/site support may affect local retail employment; sector eligibility and displacement matter.'),
        'transport_warehousing':('P01;P04','Logistics/facility pathway requires suitable eligible sites and function-specific evidence.'),
        'information':('P01;P04;P06','Sector ecosystem effect needs net occupied jobs; startup technology labels are not Fortune sectors.'),
        'finance_insurance':('P01;P04','Office/project support is possible; cluster employment share is not directly set by agency.'),
        'professional_technical':('P01;P04;P06','Business services/project pathway; additional employment and total-industry denominator needed.'),
        'health_social':('P01;P04','Health/service investments have specific eligibility and site/function limits; not a general health-HQ mechanism.'),
    }
    for name,(programs,why) in industry_names.items():
        add('cbp_'+name+'_share_2023','Industry structure','conditional_mechanism_proxy',1,1,'conditional_low_macro',programs,'C01;C02;S02;S03;S08',
            'Net additional relevant NAICS employment and CBP employment denominator',why)
    occupations = ['management','business_financial','computer_math','architecture_engineering','legal','office_admin']
    for occupation in occupations:
        specific = {
            'management':'Management occupations differ from NAICS management companies. Training does not automatically create executive jobs.',
            'business_financial':'Training/placements can affect workers; existing occupied-job intensity is not a skill-vacancy measure.',
            'computer_math':'A plausible technical-training pathway, but additional occupied regional jobs require employer demand and net placement evidence.',
            'architecture_engineering':'Technical workforce pathway requires relevant qualifications, demand and additional occupied jobs.',
            'legal':'Professional qualifications and demand limit a short-training mechanism; office recruitment is an indirect route.',
            'office_admin':'Training/placements may affect supported positions; record substitution and job quality rather than assume all added share is desirable.',
        }[occupation]
        control = 2 if occupation in ['business_financial','computer_math','architecture_engineering','office_admin'] else 1
        add('soc_'+occupation+'_jobs_per_1000','Occupational job composition','conditional_mechanism_proxy',control,1,'conditional_low_macro','P01;P06;P07',
            'C01;C04;C15;S04;S08','Additional occupied jobs in SOC group and total occupational employment',specific)
        add('soc_'+occupation+'_wage_us_relative','Pay levels and relative wages','predictive_context',1,0,'low_macro_proxy','P01;P06;P07',
            'C01;C04;C15;S04','Local occupation wage distribution and national-relative denominator',
            'Participant earnings/job-quality effects do not establish occupation-wide wage changes relative to US; desired direction is not universally lower.')
    for feature,why in [
        ('log_company_revenue','Global firm revenue is company context; local incentive exposure does not provide an independent manipulable global size factor.'),
        ('log_company_workforce','Global workforce is not local additional jobs; a local project can have negligible effect on the global total.'),
        ('company_broad_industry','Preserve consistent publisher taxonomy; industry is targeting/context, not a category to change for a preferred policy result.'),
        ('ownership_listing_type_2025','Ownership/listing is company context and possible eligibility information, not an independent local policy lever.'),
    ]:
        add(feature,'Company context','segmentation_or_control',0,0,'context_only','','S02;S03',
            'No independent local factor-change weight; use eligibility/segmentation where justified',why)
    dependencies = {
        'tech_x_computer_math_intensity':'soc_computer_math_jobs_per_1000 × Technology category',
        'financials_x_finance_share':'cbp_finance_insurance_share_2023 × Financials category',
        'health_care_x_health_share':'cbp_health_social_share_2023 × Health Care category',
        'industrial_x_manufacturing_share':'cbp_manufacturing_share_2023 × specified industrial categories',
    }
    for feature,parent in dependencies.items():
        add(feature,'Derived interactions','inherit_underlying_pathway','','','not_separate_lever','','S09',parent,
            'Deterministic interaction; inherit parent pathway and regenerate after coherent changes. Never allocate an independent weight or add duplicate importance.')
    add('cbp_management_employment_share_2023','Management-company industry','conditional_mechanism_proxy',1,0,'low_macro_proxy','P01;P02;P04','C01;C02;S02;S08',
        'Net additional NAICS management-company employment and CBP denominator',
        'Existing management-company concentration may reflect HQ clustering itself. Strong prediction does not identify an independent policy mechanism.')
    add('bds_establishment_entry_rate_2023','Business dynamics','conditional_mechanism_proxy',2,1,'conditional_low_macro','P01;P04;P05','C01;C02;C03;S01;S08',
        'Additional employer establishment births and exact BDS rate denominator',
        'New employer establishments differ from licenses/support cases and from Fortune HQ arrivals. Current model signal is weak; do not equate to policy ineffectiveness.')
    add('bds_establishment_exit_rate_2023','Business dynamics','conditional_mechanism_proxy',2,1,'conditional_low_macro','P01;P04;P07','C01;C02;C15;S01;S08',
        'Avoided employer establishment exits and BDS denominator versus counterfactual',
        'Persistence/layoff-aversion mechanism needs at-risk counterfactual and displacement; lower exits are not automatically greater welfare or Fortune retention.')
    return rows


def main():
    for folder in ['sources','tables','templates','reports']: (ROOT/folder).mkdir(parents=True,exist_ok=True)
    # Verify the earlier studies are unchanged before generating research outputs.
    input_paths = [
        'study_1/feature_refinement/config/company_hq_feature_spec.json',
        'study_1/scripts/train_hq_2025.py',
        'Artem/EMPLOYMENT_NORMALIZED_CORPORATE_ANCHOR_MODEL.md',
        'expanded_approach/RESEARCH_STATUS.md',
        'expanded_approach/calibration_analysis/FINAL_RESULTS.md',
        'expanded_approach/sector_validation/FINAL_RESULTS.md',
        'expanded_approach/reports/expanded_permutation_importance.csv',
    ]
    frozen = [dict(path=p,sha256=digest(REPO/p)) for p in input_paths]
    snapshot_path = ROOT/'sources/local_input_snapshot.csv'
    if snapshot_path.exists():
        assert read_csv(snapshot_path)==frozen, 'An upstream research input changed'
    else:
        write_csv(snapshot_path,frozen)
    source_rows = [dict(source_id=i,title=t,publication_date=d,url=u,source_type=k,finding=f,
                        limitation=l,access_status=a,accessed_on=DATE) for i,t,d,u,k,f,l,a in SOURCES]
    write_csv(ROOT/'sources/source_registry.csv',source_rows)
    program_rows = [dict(program_id=i,program=n,authority=a,eligible_reach=g,mechanism=m,
                         limitation=l,source_ids=s,current_rules_reviewed_on=DATE) for i,n,a,g,m,l,s in PROGRAMS]
    write_csv(ROOT/'tables/program_inventory.csv',program_rows)
    spec = json.loads((REPO/input_paths[0]).read_text())
    assessments_by_name = {r['feature']:r for r in assessments()}
    assert set(assessments_by_name)==set(spec['primary_predictors']) and len(assessments_by_name)==42
    importance = {r['factor']:r for r in read_csv(REPO/input_paths[-1]) if r['population']=='original_49_matched'}
    rows = [assessments_by_name[f] for f in spec['primary_predictors']]
    for row in rows:
        value = importance.get(row['feature'],{})
        row.update(existing_count_mae_importance=value.get('count_mae_increase',''),
                   importance_ci_low=value.get('count_mae_ci_low',''),importance_ci_high=value.get('count_mae_ci_high',''),
                   importance_context='Existing provided-partition matched original49; no new permutations or weights')
    write_csv(ROOT/'tables/parameter_assessment.csv',rows)
    # Templates contain headers only. Empty effects are intentionally not zeros.
    write_csv(ROOT/'templates/evidence_extraction.csv',[],[
        'record_id','program_id','parameter','policy_scope','eligible_population','geography','rule_date','study_period',
        'source_id','source_url','locator','study_funding','design','counterfactual','outcome_definition','effect_units',
        'effect_low','effect_base','effect_high','effect_is_itt_or_conditional','sample_size','maturity_date',
        'eligible_n','awarded_n','implemented_n','terminated_n','verified_outcome_n','public_cost_pv_2026_usd',
        'included_displacement_deadweight_persistence','design_grade','alignment','reviewer_1','reviewer_2','unresolved_issues'])
    write_csv(ROOT/'templates/weight_estimation.csv',[],[
        'weight_id','parameter_or_source_group','program_id','scope','target_function','budget_pv_2026_usd','horizon_years',
        'raw_baseline','delta_raw_low','delta_raw_base','delta_raw_high','transformation','reference_sd','reference_population',
        'attainable_standardized_change_low','attainable_standardized_change_base','attainable_standardized_change_high',
        'authority_gate','eligibility_gate','evidence_grade','alignment','assumptions','source_record_ids','estimate_status'])
    source_index = '\n'.join(f'- **{r["source_id"]}** [{r["title"]}]({r["url"]}) ({r["publication_date"]}). {r["access_status"]}. {r["limitation"]}' for r in source_rows)
    (ROOT/'SOURCES.md').write_text('# Sources and review scope\n\nReviewed 28 November 2026. Primary research and official sources only support the findings. This targeted review does not certify every project or constitute a full systematic review. Access limitations are recorded rather than silently filled with secondary claims.\n\n'+source_index+'\n\nThe NYCIDA performance table and its footnotes were visually checked on PDF pages 68–69 after download to a temporary research location. The Atlanta auditor URL returned 404 on direct retrieval; only its indexed primary summary and the accessible agency response support the limited audit statements. The linked Atlanta 2025 annual-report viewer exposed no text; official homepage totals were used instead.\n')
    table = ['| Parameter | Source block | Policy role | Control / metric fit | Triage | Sources |',
             '| --- | --- | --- | --- | --- | --- |']
    display_tiers = {'very_low_macro':'Very limited direct metro influence', 'low_indirect':'Low; indirect',
                     'low_long_horizon':'Low; longer horizon', 'low_macro_proxy':'Low; proxy mismatch',
                     'conditional_low_macro':'Conditional; metro effect unproven',
                     'context_only':'Context', 'not_separate_lever':'Derived only'}
    for r in rows:
        rating = 'inherit' if r['policy_role']=='inherit_underlying_pathway' else f'{r["authority_control_0_3"]} / {r["metric_proximity_0_3"]}'
        role = r['policy_role'].replace('_',' ')
        table.append(f'| `{r["feature"]}` | {r["source_block"]} | {role} | {rating} | {display_tiers[r["provisional_triage"]]} | {r["source_ids"]} |')
    intro = '''# Assessment of all 42 R1 inputs

These are preliminary **analyst judgments grounded in program rules and mechanism evidence**, not final estimated weights. Control and exact-metric proximity use the 0–3 anchors in [the framework](SCORING_FRAMEWORK.md). U/unknown is required where a program-specific effect cannot be estimated; the final numerical-weight column in the CSV remains empty for every input. A zero proximity rating means the identified tool does not directly establish a change in this measurement, not that all public policy has no effect.

The [complete CSV](tables/parameter_assessment.csv) contains required first-stage outcomes, feature-specific reasoning, program IDs, source IDs and existing predictive diagnostics. Those diagnostics come from the existing provided partition's matched original49 analysis; they are not newly repeated permutation estimates. Source IDs link to [the source index](SOURCES.md); program IDs link to [the program inventory](tables/program_inventory.csv).

## Main conclusions

- Keep employment, population, GDP and broad price/pay measures as context. Their low direct feasibility does not reduce their legitimate forecasting role.
- Treat training and employer/site support as plausible pathways with low or uncertain **metro-scale** movement. No current macro input is certified as a directly adjustable high-feasibility lever.
- A degree share is not a short-course credential measure. Residential rent is not commercial occupancy cost. Occupied occupational jobs are not the supply of suitably skilled applicants. Management occupations and the management-company industry are different measurements.
- Company-level global traits and publisher categories remain context/segmentation. Derived interactions inherit an underlying pathway and receive no independent policy weight.
- Density/entry/exit can be relevant to smaller employer businesses while offering an indirect link to Fortune-company HQ stock. Lower exit rates are not automatically better welfare.

## Parameter-by-parameter register

'''
    (ROOT/'PARAMETER_REVIEW.md').write_text(intro+'\n'.join(table)+'\n\n## Reporting groups\n\nThe 38 source inputs occupy ten non-overlapping source blocks (nine regional blocks and company context). The four interactions are derived and must be rebuilt after changes to their parents. These reporting groups were defined for this research; no new grouped permutation score was calculated. The older importance groups overlap these domains and must not be summed into independent policy priorities.\n')
    source_ids = {r['source_id'] for r in source_rows}
    program_ids = {r['program_id'] for r in program_rows}
    checks = {
        'all_42_raw_inputs_covered_once':len(rows)==42 and len({r['feature'] for r in rows})==42,
        'feature_order_matches_frozen_contract':[r['feature'] for r in rows]==spec['primary_predictors'],
        'all_parameter_source_ids_resolve':all(set(r['source_ids'].split(';'))<=source_ids for r in rows),
        'all_program_source_ids_resolve':all(set(r['source_ids'].split(';'))<=source_ids for r in program_rows),
        'all_parameter_program_ids_resolve':all(not r['program_ids'] or set(r['program_ids'].split(';'))<=program_ids for r in rows),
        'ordinal_anchors_in_range':all(r['authority_control_0_3'] in ['',0,1,2,3] and r['metric_proximity_0_3'] in ['',0,1,2,3] for r in rows),
        'no_final_numerical_weights_fabricated':all(r['final_feasibility_weight']=='' and r['exact_msa_effect_status']=='not_estimated' for r in rows),
        'all_four_interactions_inherit':sum(r['policy_role']=='inherit_underlying_pathway' for r in rows)==4,
        'all_38_source_importances_keyed':sum(r['existing_count_mae_importance']!='' for r in rows)==38,
        'source_blocks_nonoverlapping_and_complete':len({r['source_block'] for r in rows if r['policy_role']!='inherit_underlying_pathway'})==10,
        'upstream_files_unchanged':all(digest(REPO/r['path'])==r['sha256'] for r in frozen),
        'evidence_template_contains_no_assumed_effects':len(read_csv(ROOT/'templates/evidence_extraction.csv'))==0,
        'weight_template_contains_no_assumed_effects':len(read_csv(ROOT/'templates/weight_estimation.csv'))==0,
        'no_model_artifacts_created':not any(ROOT.rglob('*.joblib')),
    }
    # Check local report links, including links to earlier frozen study reports.
    broken = []
    for path in ROOT.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',path.read_text()):
            # The check report itself is written immediately after this loop.
            target_path = path.parent/target.split('#')[0]
            if not target.startswith(('https://','http://','#')) and not target_path.exists() and target_path!=ROOT/'reports/research_checks.json':
                broken.append(str(path.name)+': '+target)
    checks['local_document_links_resolve'] = not broken
    result = dict(passed=all(checks.values()),checks=checks,broken_links=broken,
                  parameters=len(rows),sources=len(source_rows),programs=len(program_rows),research_only=True,
                  estimated_feasibility_weights=0,refitted_models=0)
    (ROOT/'reports/research_checks.json').write_text(json.dumps(result,indent=2)+'\n')
    artifacts = [dict(path=str(p.relative_to(ROOT)),sha256=digest(p),bytes=p.stat().st_size)
                 for p in sorted(ROOT.rglob('*')) if p.is_file() and p!=ROOT/'reports/output_manifest.csv']
    write_csv(ROOT/'reports/output_manifest.csv',artifacts)
    print(json.dumps(dict(passed=result['passed'],checks=len(checks),parameters=len(rows),sources=len(source_rows),programs=len(program_rows))))
    assert result['passed'],result


if __name__=='__main__':
    raise SystemExit('Retired version-1 research generator. Use: sh incentive_weighting/run.sh build ; sh incentive_weighting/run.sh verify. Original source is preserved in archive/2026-11-28_application_v1.zip.')

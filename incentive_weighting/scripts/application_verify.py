"""Independent v2 numerical/source/link checks; no fitting or source rebaselining."""
import hashlib
import importlib.util
import json
import re
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote,urlsplit
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent; FINDINGS=REPO/'findings'
DIMS=['authority','metric_fit','reach','additionality','delivery','cost_capacity','timing_persistence','transferability']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return pd.read_csv(p,float_precision='round_trip')

def main():
    checks=[]
    def check(name,ok,detail=''):checks.append(dict(check=name,passed=bool(ok),detail=detail))
    frozen=read(ROOT/'config/scoring_input_snapshot.csv')
    for r in frozen.itertuples():check('unchanged:'+r.path,(REPO/r.path).exists() and sha(REPO/r.path)==r.sha256)
    with zipfile.ZipFile(ROOT/'archive/2026-11-28_application_v1.zip') as z:
        manifest=json.loads(z.read('ARCHIVE_MANIFEST.json'))
        for path,digest in manifest.items():check('archived_v1:'+path,hashlib.sha256(z.read(path)).hexdigest()==digest)
        old_protocol=hashlib.sha256(z.read('incentive_weighting/APPLICATION_PROTOCOL.md')).hexdigest()
        check('diagnostic_protocol_history_preserved',old_protocol==json.loads((ROOT/'config/application_diagnostics.json').read_text())['protocol_sha256'])
        old_findings=z.read('findings/results.md').decode()
        new_findings=(FINDINGS/'results.md').read_text()
        check('benchmark_findings_body_unchanged',old_findings.split('## Benchmark selection and predictive performance')[1].split('## Incentive feasibility and program connections')[0]==new_findings.split('## Benchmark selection and predictive performance')[1].split('## Incentive feasibility and program connections')[0])
    summary=json.loads((ROOT/'reports/scoring_summary.json').read_text())
    for path,digest in summary['input_hashes'].items():check('build_input:'+path,sha(REPO/path)==digest)
    cfg=json.loads((ROOT/'config/scoring_rubric.json').read_text())
    sources=json.loads((ROOT/'sources/scoring_sources.json').read_text())['sources']
    ids={s['id'] for s in sources}
    check('standard_primary_sources',len(ids)==11 and all(urlsplit(s['url']).hostname in {'www.investatlanta.com','www.tcsg.edu','dca.georgia.gov','dor.georgia.gov','www.audits.ga.gov','www.gov.uk'} for s in sources))
    paths=read(ROOT/'tables/pathway_feasibility_scores.csv')
    audit=read(ROOT/'tables/scoring_dimension_audit.csv')
    check('100_unique_candidates',len(paths)==100 and paths.pathway_id.is_unique)
    check('800_traceable_dimension_records',len(audit)==800 and not audit.duplicated(['pathway_id','dimension']).any())
    for r in paths.itertuples():
        values=np.array([getattr(r,d) for d in DIMS],float)
        low=np.array([getattr(r,d+'_low') for d in DIMS],float)
        high=np.array([getattr(r,d+'_high') for d in DIMS],float)
        check('bounded_scores:'+r.pathway_id, np.all((0<=low)&(low<=values)&(values<=high)&(high<=3)))
        for case,v in [('low',low),('base',values),('high',high)]:
            expected=r.gate*100*sum(v)/24
            check('independent_index:'+r.pathway_id+':'+case,np.isclose(expected,getattr(r,'feasibility_'+case+'_pct'),atol=1e-12))
        check('sources_and_rationale:'+r.pathway_id,set(r.source_ids.split(';'))<=ids and all(bool(getattr(r,d+'_rationale')) for d in DIMS))
    check('excluded_gates_zero',paths.loc[paths.gate.eq(0),'feasibility_base_pct'].eq(0).all())
    check('legacy_credit_and_recipient_gates',paths.loc[paths.program_id.eq('P17'),'gate'].eq(0).all() and paths.set_index('pathway_id').loc['QX1','gate']==0)
    first=read(ROOT/'tables/factor_predictive_strength.csv')
    second=read(ROOT/'tables/factor_practical_priorities.csv')
    raw=read(ROOT/'reports/predictive_signals.csv')
    raw=raw[raw.population.eq('original49') & raw.signal_type.eq('factor')].set_index('signal_id')
    actual=first[first.factor.isin(raw.index)].set_index('factor').reindex(raw.index)
    expected=np.array([max(0,x) if x>1e-12 else 0 for x in raw.count_mae])
    expected=100*expected/sum(expected)
    check('predictive_raw_values_preserved',np.array_equal(actual.count_mae.to_numpy(),raw.count_mae.to_numpy()))
    check('independent_100pct_predictive_shares',np.allclose(actual.predictive_share_pct,expected,atol=1e-12) and np.isclose(actual.predictive_share_pct.sum(),100))
    check('full_inventory_42_44',len(first)==42 and first.factor.is_unique and len(second)==44 and second.factor.is_unique)
    dep=first[first.source_block.eq('Derived interaction')]
    check('four_interactions_not_double_counted',len(dep)==4 and dep.predictive_share_pct.isna().all() and second[second.source_block.eq('Derived interaction')].adjusted_priority_pct.isna().all())
    current=second[second.factor.isin(raw.index)].set_index('factor').reindex(raw.index)
    for factor,row in current.iterrows():
        candidates=paths[paths.factor.eq(factor) & paths.gate.eq(1)]
        best=max(candidates.feasibility_base_pct,default=0)
        tied=';'.join(sorted(candidates.loc[np.isclose(candidates.feasibility_base_pct,best),'program_id'].unique()))
        check('maximum_pathway_and_ties:'+factor,np.isclose(row.feasibility_pct,best) and (pd.isna(row.tied_best_program_ids) and not tied or row.tied_best_program_ids==tied))
    products=expected*current.feasibility_pct.to_numpy()/100
    priorities=100*products/products.sum()
    check('independent_combination',np.allclose(current.combined_score,products) and np.allclose(current.adjusted_priority_pct,priorities) and np.isclose(sum(priorities),100))
    check('absolute_total_and_coverage',np.isclose(products.sum(),summary['raw_combined_total']) and np.isclose(sum(expected[current.feasibility_pct.gt(0)]),summary['predictive_mass_with_modeled_pathway']))
    check('negative_signal_not_boosted',current.loc[raw.count_mae.le(0),'adjusted_priority_pct'].eq(0).all())
    check('zero_products_unranked',current.loc[current.combined_score.eq(0),'adjusted_rank'].isna().all())
    projects=second[second.source_block.eq('Complementary project measure')]
    check('project_measures_never_borrow_signal',len(projects)==2 and projects.predictive_share_pct.isna().all() and projects.adjusted_priority_pct.isna().all())
    check('zero_empirical_effect_claim',summary['empirical_local_factor_effect_coverage_pct']==0 and summary['new_model_fits']==0)
    # Reconstruct every scenario from its criterion vector and saved split signal,
    # without importing the production scoring functions.
    grid=read(ROOT/'reports/scoring_scenarios.csv')
    splits=read(ROOT/'reports/signal_partition_summary.csv')
    splits=splits[splits.population.eq('original49')].set_index(['partition','signal_id'])
    check('240_complete_scenario_cases',grid.scenario.nunique()==240 and len(grid)==240*38 and not grid.duplicated(['scenario','factor']).any())
    for name,g in grid.groupby('scenario'):
        wn,case,scope,pn=name.split('|'); weights=cfg['weight_scenarios'][wn]; weight_total=sum(weights)
        signal=raw.count_mae if pn=='repeat_mean' else raw.count_mae_low if pn=='lower_interval' else splits.loc[pn].count_mae.reindex(raw.index)
        p=np.maximum(0,signal.to_numpy());p[p<=1e-12]=0;p=100*p/p.sum()
        estimates={}
        for factor in raw.index:
            candidates=paths[paths.factor.eq(factor) & paths.gate.eq(1)]
            if scope=='city':candidates=candidates[~candidates.requires_state_partner]
            values=[100*sum(w*getattr(r,d+('' if case=='base' else '_'+case))/3 for w,d in zip(weights,DIMS))/weight_total for r in candidates.itertuples()]
            estimates[factor]=max(values,default=0)
        f=np.array([estimates[x] for x in raw.index]);a=p*f/100;w=100*a/a.sum()
        observed=g.set_index('factor').reindex(raw.index)
        check('independent_scenario:'+name,np.allclose(observed.predictive_share_pct,p) and np.allclose(observed.feasibility_pct,f) and np.allclose(observed.combined_score,a) and np.allclose(observed.priority_pct,w))
        minrank=pd.Series(a).where(a>1e-12).rank(method='min',ascending=False).to_numpy()
        maxrank=pd.Series(a).where(a>1e-12).rank(method='max',ascending=False).to_numpy()
        check('scenario_rank_ties:'+name,np.allclose(observed.rank_min,minrank,equal_nan=True) and np.allclose(observed.rank_max,maxrank,equal_nan=True) and np.array_equal(observed.top_three.to_numpy(),maxrank<=3))
    for factor,g in grid.groupby('factor'):
        row=current.loc[factor]
        check('stability_summary:'+factor,np.isclose(row.top_three_grid_fraction,g.top_three.mean()) and row.ranked_grid_cases==g.rank_min.notna().sum() and (pd.isna(row.rank_min) and g.rank_min.isna().all() or row.rank_min==g.rank_min.min()))
    # Meaningful edge cases: unknown criteria cannot silently disappear;
    # all-zero products cannot manufacture a ranking.
    spec=importlib.util.spec_from_file_location('scoring_build',ROOT/'scripts/application_build.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    unknown=paths[paths.gate.eq(1)].head(1).copy();unknown.loc[unknown.index[0],'additionality']=np.nan
    check('unknown_dimension_not_renormalized',np.isnan(module.feasible(unknown,[1]*8)[0]) and np.isnan(next(iter(module.winners(unknown,[1]*8).values()))[0]))
    check('zero_denominator_undefined',np.isnan(module.share([0,0])).all())
    check('uniform_dimension_rescaling_invariant',np.allclose(module.feasible(paths,[1]*8),module.feasible(paths,[5]*8)))
    class Parser(HTMLParser):
        def __init__(self):super().__init__();self.rows=0;self.links=[]
        def handle_starttag(self,tag,attrs):
            attrs=dict(attrs)
            if tag=='tr':self.rows+=1
            if tag=='a' and 'href' in attrs:self.links.append(attrs['href'])
    for base,count,frame in [('deliverable_1_hq_predictive_strength',42,first),('deliverable_2_practical_incentive_priorities',44,second)]:
        expected_path=ROOT/'tables'/('factor_predictive_strength.csv' if count==42 else 'factor_practical_priorities.csv')
        check('export_csv_exact:'+base,expected_path.read_bytes()==(FINDINGS/'deliverables'/(base+'.csv')).read_bytes())
        for folder in [FINDINGS/'deliverables',ROOT/'reports']:
            p=folder/(base+'.html');parser=Parser();parser.feed(p.read_text())
            check('html_rows:'+str(p.relative_to(REPO)),parser.rows==count+1)
    for p in [*ROOT.glob('*.md'),*FINDINGS.rglob('*.md'),*ROOT.joinpath('reports').glob('*.html'),*FINDINGS.joinpath('deliverables').glob('*.html')]:
        content=p.read_text()
        links=re.findall(r'\[[^\]]*\]\(([^)]+)\)',content) if p.suffix=='.md' else re.findall(r'href="([^"]+)"',content)
        for link in links:
            target=urlsplit(link)
            if target.scheme or target.netloc or not target.path:continue
            check('local_link:'+str(p.relative_to(REPO))+':'+link,(p.parent/unquote(target.path)).resolve().exists())
    data=pd.DataFrame(checks);data.to_csv(ROOT/'reports/application_validation_checks.csv',index=False)
    failed=data[~data.passed].to_dict('records')
    result=dict(version='2.0',passed=not failed,checks=len(checks),failed=failed,frozen_inputs_checked=len(frozen),
                archived_files_verified=len(manifest),model_fits=0,limits='Checks validate computation/source integrity, not empirical effects or expert certification')
    (ROOT/'reports/application_validation.json').write_text(json.dumps(result,indent=2)+'\n')
    files=[p for base in [ROOT,FINDINGS] for p in base.rglob('*') if p.is_file() and 'archive' not in p.parts and '__pycache__' not in p.parts and p.name!='application_manifest.csv']
    pd.DataFrame([dict(path=str(p.relative_to(REPO)),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(files)]).to_csv(ROOT/'reports/application_manifest.csv',index=False)
    if failed:raise AssertionError(f'{len(failed)} failed checks: {failed[:8]}')
    print(json.dumps(result,indent=2),flush=True)

if __name__=='__main__':main()

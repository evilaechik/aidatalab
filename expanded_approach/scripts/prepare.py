"""Build the same R1 predictors for 100 metros from cached official bulk data.

Existing 50-metro inputs remain byte-value equivalent to R1. Fresh overlap
extraction is an audit and a separate refresh control, never a silent rewrite.
"""
import io
import subprocess
import zipfile
from datetime import datetime, timezone

import numpy as np
import openpyxl
import pandas as pd

from common import *

RAW = ROOT / 'raw_inputs'
URLS = {
    'population_2024.csv': 'https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/metro/totals/cbsa-est2024-alldata.csv',
    'cbp_2023.zip': 'https://www2.census.gov/programs-surveys/cbp/datasets/2023/cbp23msa.zip',
    'gdp.zip': 'https://apps.bea.gov/regional/zip/CAGDP2.zip',
    'rpp.zip': 'https://apps.bea.gov/regional/zip/MARPP.zip',
    'oews_metro_2024.zip': 'https://blsmon1.bls.gov/oes/special-requests/oesm24ma.zip',
    'oews_national_2024.zip': 'https://blsmon1.bls.gov/oes/special-requests/oesm24nat.zip',
    'qcew_annual_2024.csv': 'https://data.bls.gov/cew/data/api/2024/a/industry/10.csv',
    **{f'acs_{table}_2024.dat': f'https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/1YRData/acsdt1y2024-{table}.dat'
       for table in ['b15003', 'b19013', 'b25064', 'b08301']},
}
SECTORS = {'manufacturing': '31----', 'retail': '44----', 'transport_warehousing': '48----',
           'information': '51----', 'finance_insurance': '52----', 'professional_technical': '54----',
           'health_social': '62----', 'management_employment': '55----'}
OCCUPATIONS = {'management': '11-0000', 'business_financial': '13-0000', 'computer_math': '15-0000',
               'architecture_engineering': '17-0000', 'legal': '23-0000', 'office_admin': '43-0000'}
# BEA publishes these Virginia county/city combinations as indivisible GDP
# areas. Add each whole area once only when every member is inside the MSA.
GDP_COMBINATIONS = {
    '51918': ['51053', '51570', '51730'],
    '51919': ['51059', '51600', '51610'],
    '51931': ['51095', '51830'],
    '51941': ['51149', '51670'],
    '51942': ['51153', '51683', '51685'],
    '51951': ['51177', '51630'],
    '51958': ['51199', '51735'],
}


def cached_sources():
    """One cache per public payload; source hashes make subsequent runs offline."""
    RAW.mkdir(exist_ok=True)
    sources = []
    for filename, url in URLS.items():
        path = RAW / filename
        if not path.exists():
            subprocess.run(['curl', '-sS', '-L', '--fail', '--retry', '1', '--max-time', '240', url, '-o', str(path)], check=True)
        sources.append(dict(path=str(path.relative_to(REPO)), source_url=url, sha256=sha(path), bytes=path.stat().st_size,
                            retrieved_or_audited_utc=datetime.now(timezone.utc).isoformat(), treatment='cached_official_bulk_payload'))
    for path in [REPO/'Artem/data/business_entry_models/raw_inputs/census_bds_2023_msa.csv',
                 REPO/'Artem/data/business_entry_models/top100_xgboost/top_100_msa_roster.csv',
                 BASE/'tables/company_hq_features_2025.csv', BASE/'tables/company_cohort_500.csv',
                 R1/'raw_archive/omb_cbsa_counties_july_2023.xlsx', R1/'raw_archive/cbp_msa_county_reference_2022_2023.txt',
                 *[REPO/f'Artem/data/nine_metro_models/raw_qcew_industry_slices/qcew_{year}_q4_industry_10.csv' for year in [2023, 2024]]]:
        sources.append(dict(path=str(path.relative_to(REPO)), sha256=sha(path), bytes=path.stat().st_size,
                            treatment='read_only_existing_public_source', source_url='See SOURCES.md'))
    save('source_registry', sources, 'config')


def zip_csv(filename, contains):
    archive = zipfile.ZipFile(RAW / filename)
    member = next(n for n in archive.namelist() if contains in n and n.endswith(('.csv', '.txt')))
    return pd.read_csv(archive.open(member), dtype=str, encoding='latin1', low_memory=False, skipinitialspace=True)


def numeric(values):
    """Disclosure symbols and ACS missing-value sentinels stay missing."""
    result = pd.to_numeric(values, errors='coerce')
    return result.where(result >= 0)


def oews_rows(filename, metros=None):
    """Stream each workbook once and retain only six occupational groups."""
    archive = zipfile.ZipFile(RAW / filename)
    member = next(n for n in archive.namelist() if n.endswith('.xlsx') and
                  ('/MSA_' in n if metros is not None else 'national_' in n))
    workbook = openpyxl.load_workbook(archive.open(member), read_only=True, data_only=True)
    wanted = set(OCCUPATIONS.values())
    retained = []
    for sheet in workbook:
        iterator = sheet.iter_rows(values_only=True)
        header = [str(x).upper() for x in next(iterator, [])]
        if 'OCC_CODE' not in header: continue
        occ_i = header.index('OCC_CODE')
        area_i = header.index('AREA') if 'AREA' in header else None
        for row in iterator:
            if str(row[occ_i]) not in wanted: continue
            area = str(row[area_i]).replace('.0', '').zfill(5) if area_i is not None else '00000'
            if metros is not None and area not in metros: continue
            retained.append(dict(zip(header, row), cbsa=area))
    workbook.close()
    return pd.DataFrame(retained)


def regional_features(roster):
    codes = set(roster.cbsa)
    out = roster.set_index('cbsa')[['metro_name']].copy()
    # The same July-2023 physical counties drive GDP and Q4 growth sums.
    counties = pd.read_excel(R1/'raw_archive/omb_cbsa_counties_july_2023.xlsx', header=2, dtype=str)
    counties['cbsa'] = counties['CBSA Code']
    counties['county_fips'] = counties['FIPS State Code'].str.zfill(2) + counties['FIPS County Code'].str.zfill(3)
    counties = counties[counties.cbsa.isin(codes)][['cbsa', 'county_fips']].drop_duplicates()
    save('metro_counties_2023', counties, 'tables')
    cbp_geo = pd.read_csv(R1/'raw_archive/cbp_msa_county_reference_2022_2023.txt', dtype=str, encoding='cp1252')
    cbp_geo['county_fips'] = cbp_geo.fipstate + cbp_geo.fipscty
    geography = []
    for code, g in counties.groupby('cbsa'):
        a = set(g.county_fips)
        b = set(cbp_geo.loc[cbp_geo.msa.eq(code) & cbp_geo.fipscty.ne('999'), 'county_fips'])
        geography.append(dict(cbsa=code, expected_counties=len(a), cbp_counties=len(b), county_match=a == b))
    save('geography_audit', geography)
    assert all(r['county_match'] for r in geography), 'Resolve county membership before fitting'

    annual = pd.read_csv(RAW/'qcew_annual_2024.csv', dtype=str)
    annual = annual[annual.own_code.eq('5') & annual.industry_code.eq('10') & annual.size_code.eq('0')].copy()
    annual['cbsa'] = annual.area_fips.where(annual.area_fips.str.startswith('C')).str[1:] + '0'
    annual = annual[annual.cbsa.isin(codes)].set_index('cbsa')
    assert annual.index.is_unique
    disclosed = annual.disclosure_code.fillna('').ne('N')
    jobs = numeric(annual.annual_avg_emplvl).where(disclosed)
    out['log_msa_private_employment'] = np.log(jobs)
    out['log_msa_private_average_pay'] = np.log(numeric(annual.avg_annual_pay).where(disclosed))
    out['private_establishments_per_1000_jobs'] = numeric(annual.annual_avg_estabs) / jobs * 1000
    save('qcew_annual_inputs_2024', annual.reset_index(), 'tables')
    q4 = []
    for year in [2023, 2024]:
        source = read(REPO/f'Artem/data/nine_metro_models/raw_qcew_industry_slices/qcew_{year}_q4_industry_10.csv')
        source = source[source.own_code.eq(5) & source.industry_code.eq(10) & source.size_code.eq(0)].copy()
        source['county_fips'] = source.area_fips.astype(str).str.zfill(5)
        source['q4_jobs'] = source[['month1_emplvl', 'month2_emplvl', 'month3_emplvl']].mean(axis=1).where(source.disclosure_code.fillna('').ne('N'))
        joined = counties.merge(source[['county_fips', 'q4_jobs']], on='county_fips', how='left', validate='many_to_one')
        q4.append(joined.assign(year=year))
        # min_count prevents an incomplete county sum from becoming a false total.
        total = joined.groupby('cbsa').q4_jobs.agg(lambda s: s.sum() if s.notna().all() else np.nan)
        out[f'q4_jobs_{year}'] = total
    save('qcew_fixed_county_inputs', pd.concat(q4), 'tables')
    out['msa_private_employment_growth_q4_2023_2024'] = out.q4_jobs_2024 / out.q4_jobs_2023 - 1

    gdp = zip_csv('gdp.zip', 'ALL_AREAS')
    gdp['county_fips'] = gdp.GeoFIPS.str.strip().str.strip('"').str.zfill(5)
    gdp = gdp[gdp.LineCode.eq('1')][['county_fips', '2024']].copy()
    gdp['gdp_2024'] = numeric(gdp['2024'])
    joined = counties.merge(gdp[['county_fips', 'gdp_2024']], on='county_fips', how='left', validate='many_to_one')
    save('gdp_county_inputs_2024', joined, 'tables')
    totals, combination_audit = {}, []
    gdp_values = gdp.set_index('county_fips').gdp_2024
    for code, group in joined.groupby('cbsa'):
        unresolved = set(group.loc[group.gdp_2024.isna(), 'county_fips'])
        total = group.gdp_2024.sum()
        for combined_code, members in GDP_COMBINATIONS.items():
            if set(members) <= unresolved:
                value = gdp_values.loc[combined_code]
                assert np.isfinite(value)
                total += value
                unresolved -= set(members)
                combination_audit.append(dict(cbsa=code, bea_combined_area=combined_code,
                                              member_counties=';'.join(members), gdp_2024=value,
                                              rule='all_members_inside_metro; combined_area_counted_once'))
        totals[code] = total if not unresolved else np.nan
    save('gdp_combination_audit', combination_audit)
    out['log_msa_gdp'] = np.log(pd.Series(totals))
    population = pd.read_csv(RAW/'population_2024.csv', dtype=str, encoding='latin1')
    population = population[population.STCOU.isna() & population.MDIV.isna() & population.CBSA.isin(codes)].set_index('CBSA')
    assert population.index.is_unique
    out['log_msa_population'] = np.log(numeric(population.POPESTIMATE2024))
    out['msa_population_growth_2023_2024'] = numeric(population.POPESTIMATE2024) / numeric(population.POPESTIMATE2023) - 1

    for table in ['B15003', 'B19013', 'B25064', 'B08301']:
        acs = pd.read_csv(RAW/f'acs_{table.lower()}_2024.dat', sep='|', dtype=str)
        acs = acs[acs.GEO_ID.str.startswith('310')].copy()
        acs['cbsa'] = acs.GEO_ID.str.split('US').str[-1]
        acs = acs[acs.cbsa.isin(codes)].set_index('cbsa')
        assert acs.index.is_unique
        if table == 'B15003':
            out['bachelors_plus_share_2024'] = sum(numeric(acs[f'{table}_E{i:03}']) for i in range(22, 26)) / numeric(acs[f'{table}_E001'])
        elif table == 'B08301':
            out['transit_commute_share_2024'] = numeric(acs[f'{table}_E010']) / numeric(acs[f'{table}_E001'])
        else:
            field = 'log_median_household_income' if table == 'B19013' else 'log_median_gross_rent'
            out[field] = np.log(numeric(acs[f'{table}_E001']))
    rpp = zip_csv('rpp.zip', 'MARPP_MSA')
    rpp['cbsa'] = rpp.GeoFIPS.str.strip().str.strip('"').str.zfill(5)
    out['regional_price_parity_2024'] = numeric(rpp[rpp.LineCode.eq('1')].set_index('cbsa')['2024'])
    cbp = zip_csv('cbp_2023.zip', 'cbp23msa')
    cbp = cbp[cbp.msa.isin(codes) & cbp.naics.isin(['------', *SECTORS.values()])].copy()
    save('cbp_sector_inputs_2023', cbp, 'tables')
    pivot = cbp.pivot(index='msa', columns='naics', values='emp').apply(numeric)
    for name, code in SECTORS.items():
        out[f'cbp_{name}_share_2023'] = pivot[code] / pivot['------']
    bds = read(REPO/'Artem/data/business_entry_models/raw_inputs/census_bds_2023_msa.csv')
    bds = bds[bds.year.eq(2023) & bds.msa.isin(codes)].set_index('msa')
    save('bds_inputs_2023', bds.reset_index(), 'tables')
    out['bds_establishment_entry_rate_2023'] = numeric(bds.estabs_entry_rate)
    out['bds_establishment_exit_rate_2023'] = numeric(bds.estabs_exit_rate)
    print('Regional scale, ACS, CBP and BDS inputs assembled; reading OEWS.', flush=True)
    national = oews_rows('oews_national_2024.zip').set_index('OCC_CODE')
    local = oews_rows('oews_metro_2024.zip', codes)
    save('oews_inputs_2024', local, 'tables')
    for name, soc in OCCUPATIONS.items():
        rows = local[local.OCC_CODE.eq(soc)].set_index('cbsa')
        assert rows.index.is_unique
        out[f'soc_{name}_jobs_per_1000'] = numeric(rows.JOBS_1000)
        denominator = pd.to_numeric(national.loc[soc, 'A_MEAN'], errors='raise')
        out[f'soc_{name}_wage_us_relative'] = numeric(rows.A_MEAN) / denominator
    return out[REGIONAL].reset_index()


def company_matrix(macro, companies):
    """Only the selected-HQ assignment creates labels; source coverage is not X."""
    out = macro.merge(companies, how='cross')
    out['reported_hq_presence'] = out.cbsa.eq(out.publisher_hq_cbsa).astype(int)
    return interactions(out)


def main():
    cached_sources()
    roster = read(REPO/'Artem/data/business_entry_models/top100_xgboost/top_100_msa_roster.csv').rename(columns={'msa': 'cbsa', 'msa_title': 'metro_name'})[['cbsa', 'metro_name']]
    old = pd.concat([read(R1/'tables/training_development_2025.csv'), read(R1/'tables/training_atlanta_2025.csv')], ignore_index=True)
    old_ids = set(old.cbsa)
    assert len(roster) == 100 and old_ids <= set(roster.cbsa)
    roster['cohort'] = np.where(roster.cbsa.isin(old_ids), 'original', 'added')
    folds = old.set_index('cbsa').validation_fold.to_dict()
    # Hash-balanced added folds are independent of their HQ counts.
    added = sorted(set(roster.cbsa)-old_ids, key=lambda c: hashlib.sha256((str(SEED)+c).encode()).hexdigest())
    folds.update({c: i % 5 for i, c in enumerate(added)})
    roster['validation_fold'] = roster.cbsa.map(folds)
    roster['split_role'] = np.where(roster.cbsa.eq(ATL), 'atlanta_assessment', 'development')
    save('metro_roster', roster, 'tables')
    fresh = regional_features(roster)
    save('fresh_regional_features', fresh, 'tables')
    audit = old[['cbsa', *REGIONAL]].merge(fresh, on='cbsa', suffixes=('_original', '_fresh'), validate='one_to_one')
    rows = []
    for field in REGIONAL:
        for r in audit[['cbsa', field+'_original', field+'_fresh']].itertuples(index=False, name=None):
            code, a, b = r
            rows.append(dict(cbsa=code, feature=field, original=a, fresh=b, difference=b-a,
                             matches=bool(np.isclose(a, b, rtol=1e-8, atol=1e-10, equal_nan=True))))
    save('overlap_feature_audit', rows)
    # Retain all original values, including their four justified source gaps.
    inherited = old.set_index('cbsa')[REGIONAL]
    combined = fresh.set_index('cbsa')
    combined.loc[inherited.index, REGIONAL] = inherited
    macro = roster.merge(combined.reset_index(), on='cbsa', validate='one_to_one')
    refreshed = roster.merge(fresh, on='cbsa', validate='one_to_one')
    company = read(BASE/'tables/company_hq_features_2025.csv')[['company_id', *COMPANY]]
    cohort = read(BASE/'tables/company_cohort_500.csv')[['company_id', 'publisher_hq_cbsa', 'company']]
    eligible = set(read(R1/'tables/training_company_hq_atlanta_2025.csv').company_id)
    company = company[company.company_id.isin(eligible)].merge(cohort, on='company_id', validate='one_to_one')
    assert len(company) == 498 and company[COMPANY].notna().all().all()
    mismatch_n = sum(not r['matches'] for r in rows)
    variants = [('expanded', macro)]
    if mismatch_n:
        variants.append(('refreshed', refreshed))
    else:
        # Discard only this run's obsolete refresh intermediates, if present.
        for filename in ['refreshed_company_metro.csv', 'refreshed_metro_inputs.csv']:
            (ROOT/'tables'/filename).unlink(missing_ok=True)
    for name, region in variants:
        matrix = company_matrix(region, company)
        counts = matrix.groupby('cbsa').reported_hq_presence.sum()
        region = region.assign(reported_hq_count_2025=region.cbsa.map(counts))
        save(name+'_metro_inputs', region, 'tables')
        save(name+'_company_metro', matrix, 'tables')
    save('company_inputs', company, 'tables')
    missing = []
    for field in REGIONAL:
        for cohort_name, g in macro.groupby('cohort'):
            missing.append(dict(feature=field, cohort=cohort_name, missing=int(g[field].isna().sum()), metros=len(g)))
    save('feature_missingness', missing)
    assert macro.log_msa_private_employment.notna().all(), 'Employment exposure required for every metro'
    assert all(macro[f].notna().any() for f in REGIONAL)
    old_rebuilt = company_matrix(macro[macro.cohort.eq('original')], company)
    reference = read(R1/'tables/training_company_metro_hq_2025.csv').set_index(['company_id', 'cbsa'])
    check = old_rebuilt.set_index(['company_id', 'cbsa']).loc[reference.index]
    for field in [*SPEC['primary_predictors'], 'reported_hq_presence', 'validation_fold']:
        if field in SPEC['categorical_predictors']: assert check[field].equals(reference[field])
        else: np.testing.assert_allclose(check[field], reference[field], rtol=1e-9, atol=1e-10, equal_nan=True)
    write_json(ROOT/'config/data_contract.json', dict(metros=100, original=50, added=50, companies=498, rows=49800,
               positives=int(company_matrix(macro, company).reported_hq_presence.sum()), overlap_mismatches=mismatch_n,
               original_predictors_and_labels_preserved=True, refreshed_control=bool(mismatch_n), broader_footprint=False))
    print('Prepared 100 metros and 49,800 company-metro rows; original inputs preserved.', flush=True)


if __name__ == '__main__':
    main()

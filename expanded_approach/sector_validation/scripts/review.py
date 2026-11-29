"""Build the dated evidence ledger from manually reviewed primary filings.

The notes are paraphrases. URLs and locators make every conclusion reviewable.
This script does not download or substitute current SEC address metadata.
"""
from local import *

# company ID: (historical role, filing locator, evidence summary, decision)
NOTES = {
 'f2025_024': ('corporate_hq','Cover; Business; Properties','Atlanta corporate headquarters at Paces Ferry Road.','Retain Atlanta selected point.'),
 'f2025_047': ('corporate_hq','Item 2 Properties','Corporate headquarters in Atlanta; IT headquarters in New Jersey is a different function.','Retain Atlanta. Do not add the IT location to this target.'),
 'f2025_070': ('principal_executive_office','Cover; Properties','Atlanta principal executive office; principal offices and substantial facilities near Atlanta airport.','Retain Atlanta selected point.'),
 'f2025_097': ('worldwide_hq','Cover; Item 2 Properties','Worldwide headquarters complex in Atlanta.','Retain Atlanta selected point.'),
 'f2025_161': ('parent_registrant_office','Combined 10-K cover, Southern Company row','Southern parent registrant address is 30 Ivan Allen Jr Boulevard, Atlanta. Subsidiary registrants have separate addresses.','Retain Atlanta parent-company point; do not confuse subsidiary offices with parent HQ.'),
 'f2025_187': ('corporate_hq','Cover; Item 2 Properties','Corporate and US Automotive headquarters in Atlanta.','Retain Atlanta selected point.'),
 'f2025_229': ('corporate_hq','Cover; Item 2 Properties','Corporate and homebuilding headquarters in Atlanta; mortgage office in Englewood is a separate function.','Retain Atlanta selected point.'),
 'f2025_242': ('corporate_hq','Cover; Item 2 Properties','Corporate HQ in Duluth, Georgia; planned move to Sandy Springs later in 2025. Both are in the Atlanta MSA.','Retain Atlanta CBSA. Within-metro address timing does not alter this label.'),
 'f2025_346': ('principal_executive_office','Cover; Business and Properties','Atlanta principal executive office and Atlanta-based parent company.','Retain Atlanta selected point.'),
 'f2025_356': ('corporate_hq','Cover; Item 2 Properties','Atlanta shared headquarters houses corporate and two business headquarters, plus an IT center.','Retain Atlanta. Role evidence supports the parent HQ rather than only an operating branch.'),
 'f2025_361': ('dual_hq','Item 2 Properties','Headquarters and principal executive offices in Atlanta and New York, with substantial headquarters space in both.','Retain publisher-selected Atlanta; record New York as an additional HQ without expanding labels.'),
 'f2025_364': ('corporate_hq','Cover; Item 2 Properties','Corporate HQ in Duluth, Georgia; administrative offices in other locations.','Retain Atlanta CBSA selected point.'),
 'f2025_413': ('principal_executive_office','Cover; Business, Merchant Solutions','Principal executive offices in Atlanta; business provides payments technology and software.','Retain Atlanta and Fortune Business Services sector. Technology-related functions can exist outside Technology sector.'),
 'f2025_444': ('principal_executive_office','Item 2 Properties, Headquarters','Principal executive offices in Atlanta; property list also identifies Atlanta HQ and research functions.','Retain Atlanta selected point.'),
 'f2025_487': ('corporate_hq_multiple_offices','Cover; Properties; Liquidity','Atlanta principal executive office and a new Atlanta HQ lease; primary corporate offices also include Norwalk, Connecticut.','Retain Atlanta selected point; do not interpret as the only corporate office.'),
 'f2025_166': ('co_hq','Cover; Item 2 Properties','Principal executive office in Pittsburgh; corporate co-headquarters in Pittsburgh and Chicago.','Retain publisher-selected Chicago for comparability; Pittsburgh co-HQ is not absence and remains outside this target.'),
 'f2025_179': ('distributed_no_formal_hq','Cover footnote; Corporate Information; Item 2 Properties','No formal or designated HQ under a distributed work model; Oakland is the SEC-required principal executive office.','Flag publisher point as contested for physical-HQ interpretation. Run whole-roster exclusion sensitivity.'),
 'f2025_401': ('foreign_hq_us_distribution','Cover; Item 2 Properties','Executive and administrative offices in Vancouver; Sumner, Washington is a distribution center.','Keep exclusion from all 100 training metros. Do not convert unknown US HQ role to 100 zeros.'),
 'f2025_407': ('foreign_principal_executive_office','Cover; Item 2 Properties','Principal executive offices in Stockholm in the filing issued in 2025.','Keep existing global training exclusion. A later SEC address cannot establish the 2025 HQ role.'),
}

cohort = read(REPO/'study_1/expanded_500/tables/company_cohort_500.csv').set_index('company_id')
sec = read(REPO/'study_1/expanded_500/tables/sec_source_checks.csv').set_index('company_id')
rows = []
for company_id,(role,locator,evidence,decision) in NOTES.items():
    c,s = cohort.loc[company_id],sec.loc[company_id]
    rows.append(dict(company_id=company_id,company=c.company,issue='HQ role',historical_role=role,
        publisher_location=c.publisher_reported_location,publisher_cbsa=c.publisher_hq_cbsa,
        source_url=s.annual_2025_url,filing_date=s.annual_2025_filing_date,
        source_locator=locator,evidence_summary=evidence,decision=decision,reviewed_on='2026-11-28'))
q = cohort.loc['f2025_416']
rows.append(dict(company_id='f2025_416',company=q.company,issue='Parent identity and within-year timing',
    historical_role='parent_office_changed_2025_05_29',publisher_location=q.publisher_reported_location,
    publisher_cbsa=q.publisher_hq_cbsa,
    source_url='https://www.sec.gov/Archives/edgar/data/1355096/000155837025010714/qvcga-20250630x10q.htm',
    filing_date='2025-08-07',source_locator='Cover; Part II Item 5 Change of Address',
    evidence_summary='Fortune parent QVC Group (CIK 1355096) changed its principal executive office to West Chester, Pennsylvania effective May 29, 2025.',
    decision='Preserve publisher snapshot Denver; run Philadelphia CBSA 37980 timing sensitivity. Use the parent filing route.',reviewed_on='2026-11-28'))
rows.append(dict(company_id='f2025_416',company=q.company,issue='Supplementary source-route correction',
    historical_role='operating_subsidiary_not_fortune_parent',publisher_location=q.publisher_reported_location,
    publisher_cbsa=q.publisher_hq_cbsa,
    source_url='https://www.sec.gov/Archives/edgar/data/1254699/000125469925000014/qvc-20241231.htm',
    filing_date='2025-02-27',source_locator='Cover; Item 5 Market for Common Equity; signatures',
    evidence_summary='The saved supplementary CIK 1254699 filing is QVC, Inc., an indirectly wholly-owned subsidiary of QVC Group. Its equity has no public trading market.',
    decision='Correct interpretation in this ledger: CIK 1355096 identifies the 2025 Fortune parent. Supplementary current-name matching does not verify historical entity identity. Original publisher-derived labels were not created from this route.',reviewed_on='2026-11-28'))
save('hq_role_review',rows,'tables')

population = read(ROOT/'tables/review_population.csv')
population['hq_primary_source_reviewed'] = population.company_id.isin(set(NOTES)|{'f2025_416'})
population['taxonomy_review'] = 'Matched retained Fortune 2025 sector and detailed industry'
save('review_population',population,'tables')
identity = read(REPO/'study_1/expanded_500/tables/company_identity_matches.csv')
conflict = identity[~identity.industry_agrees].merge(cohort.reset_index()[['company_id',SECTOR]], on='company_id',validate='one_to_one')
save('publisher_industry_conflicts',conflict,'tables')
print('Saved',len(rows),'dated evidence records for',len(set(r['company_id'] for r in rows)),'firms')

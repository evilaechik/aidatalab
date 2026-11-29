# Sources, reference periods and geography

The source registry records public payload locations, hashes and URLs. New
downloads are cached under raw_inputs and ignored by Git. Normalized data and
the source registry remain sufficient to inspect results; rebuilding from a
fresh checkout requires the cited public downloads and the existing Study 1
normalized source bundle. No private or licensed location dataset is consumed.

| Measure | Period and definition | Source |
| --- | --- | --- |
| Metro roster | Top 100 MSAs by 2023 BDS establishments | Artem/data/business_entry_models/top100_xgboost/top_100_msa_roster.csv |
| Company traits and HQ assignments | Same 498 eligible companies; one publisher-selected 2025 point; financial basis primarily FY2024 | study_1/expanded_500/tables/company_hq_features_2025.csv and company_cohort_500.csv; [original source guide](../study_1/expanded_500/SOURCES.md) |
| County membership | July 2023 CBSA geography | [Census delineation workbook](https://www2.census.gov/programs-surveys/metro-micro/geographies/reference-files/2023/delineation-files/list1_2023.xlsx) |
| CBP geography check | Physical county membership, 2022-2023 reference; Providence statewide reporting code is not an additional county | [Official county reference](https://www2.census.gov/programs-surveys/cbp/technical-documentation/reference/metro-area-geography-reference/msa_county_reference22.txt) |
| Private employment, establishments, annual average pay | QCEW annual 2024, own_code=5, industry=10, size=0 | [National industry slice](https://data.bls.gov/cew/data/api/2024/a/industry/10.csv) |
| Employment growth | Mean of three monthly employment levels in Q4 2023 and Q4 2024, complete July-2023 county sums | [2023 Q4](https://data.bls.gov/cew/data/api/2023/4/industry/10.csv), [2024 Q4](https://data.bls.gov/cew/data/api/2024/4/industry/10.csv); reused cached Artem payloads |
| GDP | 2024 current-dollar GDP, thousands of dollars, complete county/combined-area sums; current retained release matches original values | [BEA CAGDP2](https://apps.bea.gov/regional/zip/CAGDP2.zip) |
| Population and growth | July 2024 and July 2023 estimates, common vintage 2024 | [Census PEP](https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/metro/totals/cbsa-est2024-alldata.csv) |
| Education | ACS 2024 one-year B15003, E022:E025 divided by E001 | [Official bulk table](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/1YRData/acsdt1y2024-b15003.dat) |
| Household income | ACS 2024 one-year B19013 E001; natural log | [Official bulk table](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/1YRData/acsdt1y2024-b19013.dat) |
| Residential rent | ACS 2024 one-year B25064 E001; natural log | [Official bulk table](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/1YRData/acsdt1y2024-b25064.dat) |
| Transit commuting | ACS 2024 one-year B08301 E010/E001 | [Official bulk table](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/1YRData/acsdt1y2024-b08301.dat) |
| Price level | BEA MARPP 2024 line 1, all items, US=100 | [MARPP archive](https://apps.bea.gov/regional/zip/MARPP.zip) |
| Sector and management employment shares | CBP 2023, same all-employer universe; two-digit sector employment / all-industry employment | [National MSA file](https://www2.census.gov/programs-surveys/cbp/datasets/2023/cbp23msa.zip) |
| Establishment entry/exit rates | Published BDS 2023 rates in percent units; not Artem's custom entries/prior-establishments target | [BDS MSA file](https://www2.census.gov/programs-surveys/bds/tables/time-series/2023/bds2023_msa.csv), reused cached Artem payload |
| Occupation intensity and pay | OEWS May 2024, six broad occupations; JOBS_1000 and local A_MEAN / national A_MEAN | [MSA workbook](https://blsmon1.bls.gov/oes/special-requests/oesm24ma.zip), [national workbook](https://blsmon1.bls.gov/oes/special-requests/oesm24nat.zip) |

The seven BEA combined Virginia GDP areas needed here are 51918, 51919, 51931,
51941, 51942, 51951 and 51958. Their source names and physical county/city
constituents are explicit in the source archive and GDP combination audit.
Their total is added once only when all members belong to the same MSA. No
economic value is allocated to an individual component county.

The original 50 regional profiles remain unchanged. Re-extraction reproduces
their 1,700 predictor cells within rounding tolerance. Data reference periods
and publication/retrieval dates are different: later GDP/RPP vintages remain
part of the original retrospective design, not information available in 2025.
All 100 physical county checks pass, but OEWS and QCEW retain program-native
qualifications; no independent source-microdata geocoding is claimed.

The three Connecticut Q4-growth gaps remain missing because older county slices
do not supply the corresponding planning-region geography. One management
occupation intensity and two legal wage cells are suppressed/missing. These
six cells remain null and are handled only by fold-fitted preprocessing.

## Method references

- [Scikit-learn permutation importance](https://scikit-learn.org/stable/modules/permutation_importance.html): held-out, model-specific inspection and correlated-feature limitations. Entity-block permutations here are explicitly implemented for the repeated company-metro structure.
- Original R1 [run guide](../study_1/feature_refinement/TRAINING_RUN.md) and [fitting code](../study_1/scripts/train_hq_2025.py): exact estimator, preprocessing, small grid and nested whole-metro tuning.
- Grouping study [saved metro predictions](../grouping%20study/reports/oof_metro_predictions.csv): unchanged original covariate-only Atlanta-focus weights. No grouping model is fitted here.

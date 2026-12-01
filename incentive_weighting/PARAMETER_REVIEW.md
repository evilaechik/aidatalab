> Background research snapshot: 28 November 2026. Current version-2 indices and deliverables are in [README.md](README.md), [SCORING_FRAMEWORK.md](SCORING_FRAMEWORK.md) and [SCORING_SOURCES.md](SCORING_SOURCES.md). This retained research content is not the current numerical-results specification.

# Assessment of all 42 R1 inputs

These are preliminary **analyst judgments grounded in program rules and mechanism evidence**, not final estimated weights. Control and exact-metric proximity use the 0–3 anchors in [the framework](SCORING_FRAMEWORK.md). U/unknown is required where a program-specific effect cannot be estimated; the final numerical-weight column in the CSV remains empty for every input. A zero proximity rating means the identified tool does not directly establish a change in this measurement, not that all public policy has no effect.

The [complete CSV](tables/parameter_assessment.csv) contains required first-stage outcomes, feature-specific reasoning, program IDs, source IDs and existing predictive diagnostics. Those diagnostics come from the existing provided partition's matched original49 analysis; they are not newly repeated permutation estimates. Source IDs link to [the source index](SOURCES.md); program IDs link to [the program inventory](tables/program_inventory.csv).

## Main conclusions

- Keep employment, population, GDP and broad price/pay measures as context. Their low direct feasibility does not reduce their legitimate forecasting role.
- Treat training and employer/site support as plausible pathways with low or uncertain **metro-scale** movement. No current macro input is certified as a directly adjustable high-feasibility lever.
- A degree share is not a short-course credential measure. Residential rent is not commercial occupancy cost. Occupied occupational jobs are not the supply of suitably skilled applicants. Management occupations and the management-company industry are different measurements.
- Company-level global traits and publisher categories remain context/segmentation. Derived interactions inherit an underlying pathway and receive no independent policy weight.
- Density/entry/exit can be relevant to smaller employer businesses while offering an indirect link to Fortune-company HQ stock. Lower exit rates are not automatically better welfare.

## Parameter-by-parameter register

| Parameter | Source block | Policy role | Control / metric fit | Triage | Sources |
| --- | --- | --- | --- | --- | --- |
| `log_msa_private_employment` | Scale and growth | predictive context | 1 / 1 | Very limited direct metro influence | C01;S01;S02;S08 |
| `log_msa_population` | Scale and growth | predictive context | 1 / 0 | Very limited direct metro influence | C02;S05;S08 |
| `log_msa_gdp` | Scale and growth | predictive context | 1 / 0 | Very limited direct metro influence | C01;C02;S02;S08 |
| `msa_private_employment_growth_q4_2023_2024` | Scale and growth | indirect outcome proxy | 1 / 1 | Low; indirect | C01;C04;S01;S03 |
| `msa_population_growth_2023_2024` | Scale and growth | indirect outcome proxy | 1 / 0 | Very limited direct metro influence | C02;S05;S08 |
| `bachelors_plus_share_2024` | Education | proxy mismatch | 1 / 0 | Low; longer horizon | C04;C15;S04 |
| `log_median_household_income` | Household costs and access | indirect outcome proxy | 1 / 1 | Low; indirect | C01;C04;C15;S04 |
| `log_median_gross_rent` | Household costs and access | proxy mismatch | 1 / 0 | Low; proxy mismatch | C02;C11;S08 |
| `transit_commute_share_2024` | Household costs and access | indirect outcome proxy | 1 / 1 | Conditional; metro effect unproven | C02;S08 |
| `regional_price_parity_2024` | Household costs and access | predictive context | 0 / 0 | Context | C01;S02 |
| `log_msa_private_average_pay` | Pay levels and relative wages | predictive context | 1 / 1 | Low; indirect | C01;C04;C15;S04 |
| `private_establishments_per_1000_jobs` | Employer establishment density | conditional mechanism proxy | 2 / 1 | Conditional; metro effect unproven | C01;C02;C03;S01;S08 |
| `cbp_manufacturing_share_2023` | Industry structure | conditional mechanism proxy | 1 / 1 | Conditional; metro effect unproven | C01;C02;S02;S03;S08 |
| `cbp_retail_share_2023` | Industry structure | conditional mechanism proxy | 1 / 1 | Conditional; metro effect unproven | C01;C02;S02;S03;S08 |
| `cbp_transport_warehousing_share_2023` | Industry structure | conditional mechanism proxy | 1 / 1 | Conditional; metro effect unproven | C01;C02;S02;S03;S08 |
| `cbp_information_share_2023` | Industry structure | conditional mechanism proxy | 1 / 1 | Conditional; metro effect unproven | C01;C02;S02;S03;S08 |
| `cbp_finance_insurance_share_2023` | Industry structure | conditional mechanism proxy | 1 / 1 | Conditional; metro effect unproven | C01;C02;S02;S03;S08 |
| `cbp_professional_technical_share_2023` | Industry structure | conditional mechanism proxy | 1 / 1 | Conditional; metro effect unproven | C01;C02;S02;S03;S08 |
| `cbp_health_social_share_2023` | Industry structure | conditional mechanism proxy | 1 / 1 | Conditional; metro effect unproven | C01;C02;S02;S03;S08 |
| `soc_management_jobs_per_1000` | Occupational job composition | conditional mechanism proxy | 1 / 1 | Conditional; metro effect unproven | C01;C04;C15;S04;S08 |
| `soc_management_wage_us_relative` | Pay levels and relative wages | predictive context | 1 / 0 | Low; proxy mismatch | C01;C04;C15;S04 |
| `soc_business_financial_jobs_per_1000` | Occupational job composition | conditional mechanism proxy | 2 / 1 | Conditional; metro effect unproven | C01;C04;C15;S04;S08 |
| `soc_business_financial_wage_us_relative` | Pay levels and relative wages | predictive context | 1 / 0 | Low; proxy mismatch | C01;C04;C15;S04 |
| `soc_computer_math_jobs_per_1000` | Occupational job composition | conditional mechanism proxy | 2 / 1 | Conditional; metro effect unproven | C01;C04;C15;S04;S08 |
| `soc_computer_math_wage_us_relative` | Pay levels and relative wages | predictive context | 1 / 0 | Low; proxy mismatch | C01;C04;C15;S04 |
| `soc_architecture_engineering_jobs_per_1000` | Occupational job composition | conditional mechanism proxy | 2 / 1 | Conditional; metro effect unproven | C01;C04;C15;S04;S08 |
| `soc_architecture_engineering_wage_us_relative` | Pay levels and relative wages | predictive context | 1 / 0 | Low; proxy mismatch | C01;C04;C15;S04 |
| `soc_legal_jobs_per_1000` | Occupational job composition | conditional mechanism proxy | 1 / 1 | Conditional; metro effect unproven | C01;C04;C15;S04;S08 |
| `soc_legal_wage_us_relative` | Pay levels and relative wages | predictive context | 1 / 0 | Low; proxy mismatch | C01;C04;C15;S04 |
| `soc_office_admin_jobs_per_1000` | Occupational job composition | conditional mechanism proxy | 2 / 1 | Conditional; metro effect unproven | C01;C04;C15;S04;S08 |
| `soc_office_admin_wage_us_relative` | Pay levels and relative wages | predictive context | 1 / 0 | Low; proxy mismatch | C01;C04;C15;S04 |
| `log_company_revenue` | Company context | segmentation or control | 0 / 0 | Context | S02;S03 |
| `log_company_workforce` | Company context | segmentation or control | 0 / 0 | Context | S02;S03 |
| `company_broad_industry` | Company context | segmentation or control | 0 / 0 | Context | S02;S03 |
| `ownership_listing_type_2025` | Company context | segmentation or control | 0 / 0 | Context | S02;S03 |
| `tech_x_computer_math_intensity` | Derived interactions | inherit underlying pathway | inherit | Derived only | S09 |
| `financials_x_finance_share` | Derived interactions | inherit underlying pathway | inherit | Derived only | S09 |
| `health_care_x_health_share` | Derived interactions | inherit underlying pathway | inherit | Derived only | S09 |
| `industrial_x_manufacturing_share` | Derived interactions | inherit underlying pathway | inherit | Derived only | S09 |
| `cbp_management_employment_share_2023` | Management-company industry | conditional mechanism proxy | 1 / 0 | Low; proxy mismatch | C01;C02;S02;S08 |
| `bds_establishment_entry_rate_2023` | Business dynamics | conditional mechanism proxy | 2 / 1 | Conditional; metro effect unproven | C01;C02;C03;S01;S08 |
| `bds_establishment_exit_rate_2023` | Business dynamics | conditional mechanism proxy | 2 / 1 | Conditional; metro effect unproven | C01;C02;C15;S01;S08 |

## Reporting groups

The 38 source inputs occupy ten non-overlapping source blocks (nine regional blocks and company context). The four interactions are derived and must be rebuilt after changes to their parents. These reporting groups were defined for this research; no new grouped permutation score was calculated. The older importance groups overlap these domains and must not be summed into independent policy priorities.

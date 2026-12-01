# Results and application

Updated 30 November 2026. Metro benchmarking, sector validation and saved predictive diagnostics remain the completed November 28 snapshot. The program-scoring overlay and official-source review were revised on November 30. See [process.md](process.md) and the [two-deliverable catalog](deliverables/README.md).

## Overall conclusion

The study provides an evidence-informed framework for prioritizing incentive directions by combining predictive relevance with program mechanisms, eligibility and practical constraints. It can help Invest Atlanta focus program development, staff attention and evaluation on plausible pathways.

Expanded R1 FULL_RAW is the preferred HQ benchmark. It improves prediction across comparison metros and does not establish an overall Atlanta HQ shortage. The updated program assessment produces normalized quantitative priorities using documented qualitative feasibility scores. These support conditional relative incentive directions under an explicit rubric; they remain analyst indices, rather than empirical success rates, causal effect estimates or spending allocations. Predictive relevance and a feasible mechanism do not establish an incentive's causal return.

## Research question and measurement

The broader question is: **Where is Atlanta lagging in attracting and retaining businesses, what explains the differences, and which feasible incentives or place-based interventions should be considered?** The work answers three parts to different degrees:

| Research component | Current finding | Practical implication |
| --- | --- | --- |
| Atlanta's comparative position | A validated spatial benchmark of selected Fortune HQ locations, including sector uncertainty | Assess apparent gaps relative to prediction error before treating them as targets |
| Conditions associated with HQ presence | Held-out predictive diagnostics identify useful regional information | Use this information to screen policy mechanisms while establishing manipulability separately |
| Feasible incentive directions | Source-traceable feasibility indices and normalized practical priorities | Use conditional index rankings and sensitivity to guide incentive directions; obtain empirical effects and full costs before causal spending claims |

The final dataset contains **498 eligible companies across 100 metros**, including Atlanta: 49,800 company–metro rows and 42 raw inputs (34 regional indicators, four company characteristics and four derived interactions). Development excludes Atlanta and comprises 99 metros, 49,302 rows and 447 selected HQ positives. The enlarged frame contains 462 positives including Atlanta's 15. Firms with selected HQs outside the frame retain within-frame zeros; Lululemon and Autoliv remain excluded from supervised comparison throughout.

The outcome is a stock of publisher-selected 2025 HQ points. It does not directly measure moves, closures, retention decisions, ordinary offices, jobs at named sites or incentive acceptance. Source reference periods, publication dates and revisions differ, so this is a retrospective geographic benchmark rather than an as-of-2025 forecast. City of Atlanta eligibility and the Atlanta MSA outcome are distinct geographies. Broader corporate footprint remains deferred. [Data and scope](../expanded_approach/PROCESS.md), [source definitions](../expanded_approach/SOURCES.md)

## Benchmark selection and predictive performance

Study 1's refined R1 logistic model reduced provided-partition count MAE from **4.113 to 3.564**, versus **4.016** for the employment baseline. It performed better in point estimates than the tested tree alternatives. Localized grouping subsequently produced Atlanta-focused MAE **4.204**, compared with **3.812** for unchanged global R1; final grouping selected zero local weight. The global model was retained. [Refinement](../study_1/feature_refinement/FINAL_RESULTS.md), [grouping](../grouping%20study/FINAL_RESULTS.md)

Expansion preserved all 1,700 original regional input cells within the declared tolerance and added 50 comparison metros. Six regional cells remain explicitly missing and use training-only imputation. Added metros contribute 27 selected HQ positives; 31 of the added 50 have zero selected HQs. The original 49 non-Atlanta metros remain the primary matched scoring population, so easier added metros do not manufacture the headline improvement.

| Comparison on the original 49 metros | Earlier 50-metro R1 | Expanded R1 | Result |
| --- | ---: | ---: | --- |
| Count MAE, supplied partition | 3.564 | 2.879 | 19.2% lower error |
| Count RMSE, supplied partition | 4.697 | 3.975 | 15.4% lower error |
| Rate MAE per 100,000 private jobs, supplied partition | 0.297 | 0.272 | Point improvement; interval includes no improvement |
| Atlanta-focused MAE, supplied partition | 3.812 | 2.873 | 24.6% lower error |
| Count MAE, mean across six partitions | 3.551 | 3.072 | 13.5% lower error; all six partitions improve |
| Count MAE, separate regional stress test | 3.544 | 3.397 | Lower point error under geographic holdout |

MAE is average absolute HQ-count error per metro; lower is better. The repeated comparison is the main stability summary: mean difference **-0.479 HQs per metro**, with a descriptive paired interval of **[-0.871, -0.119]**. The earlier 19.2% result describes one supplied partition. Repeats reuse the same economies and do not create independent samples. Bootstrap intervals retain predictions and omit full source, spatial and selection uncertainty. [Expansion results](../expanded_approach/FINAL_RESULTS.md), [repeated validation](../expanded_approach/calibration_analysis/FINAL_RESULTS.md)

### Calibration and feature-removal tests

| Expanded procedure | Six-partition mean count MAE | Decision |
| --- | ---: | --- |
| FULL_RAW | **3.072** | Retain as primary |
| Remove entry/exit rates | 3.028 | Credible lean alternative; 0.044 improvement is below the frozen 0.05 practical threshold |
| Remove management-company industry share | 3.459 | Reject removal; all six partitions worsen |
| Full model with sigmoid calibration | 3.169 | Do not adopt tested correction |
| Full model with size-aware calibration | 3.423 | Do not adopt tested correction |

Calibration improved pooled count alignment without improving held-out accuracy. Conditional bias remains: across repeats, the raw model expects **370.8 versus 420 observed** HQs in original metros and **51.3 versus 27** in added metros. Totals were not forced to match. Count/rate reporting changes units, not fitting weights or the outcome. [Calibration and removal findings](../expanded_approach/calibration_analysis/FINAL_RESULTS.md)

## Atlanta's overall and sector position

The final benchmark expects **10.962 HQ points versus 15 observed**, giving an observed-minus-expected residual of **+4.038**. Rates are approximately **0.433 expected versus 0.593 observed per 100,000 2024 private jobs**. The supplied-partition heuristic 90% error band is **3.32–18.60**, containing 15. Across 30 ordinary outer refits, Atlanta expectations range **9.27–12.51**. The band is an error diagnostic and the range is fit sensitivity; neither is a confidence interval for Atlanta's true expectation.

These results provide no overall Atlanta HQ-deficit finding. The positive residual also does not establish that incentives caused exceptional performance, especially given remaining conditional bias.

Sector validation covers all 21 Fortune sectors. R1 has lower point MAE than an employment-based sector baseline in **17/21** sectors, with a wholly favorable descriptive paired interval in **9/21** before adjustment for multiple comparisons. Predictive reliability varies by sector.

| Atlanta sector | Observed / final expected HQs | Interpretation |
| --- | --- | --- |
| Technology | 0 / 1.670 | Stable apparent negative gap, but held-out sector error radius is about 4.95 HQs; unusual shortage not established |
| Health Care | 0 / 0.999 | Stable apparent negative gap, but error radius is about 1.75; unusual shortage not established |
| Financials | 2 / 2.177 | Small gap changes sign across refits |
| Transportation | 3 / 0.324 | Persistent positive concentration; a lead for retention research, without demonstrated retention risk or incentive responsiveness |

Technology is the largest negative gap in 90% of ordinary refits, and Technology/Health Care occupy the first two negative-gap ranks throughout. Stable ordering does not establish a meaningful shortage: zero observations produce a negative residual for any positive expectation. **None of the 21 sectors passes the exploratory negative-gap screen.** Empirical sector envelopes are heuristic diagnostics, without formal coverage guarantees. [Sector findings](../expanded_approach/sector_validation/FINAL_RESULTS.md)

### HQ-role and taxonomy checks

All **500** source sector/industry assignments match the historical ranking, and dated office/HQ evidence supports all **15 Atlanta records**. The bounded independent HQ-role review covers 20 firms rather than every physical corporate location. Block's distributed model, QVC's within-2025 office move and parent/subsidiary distinction, and ICE/Kraft Heinz co-HQs remain documented qualifications. GuideWell's source sector is Financials; its Health Care alternative is a sensitivity, not a correction.

Four isolated role/classification sensitivity scenarios leave Atlanta at 15 observed and approximately **10.72–10.96 expected** HQs, preserving the overall conclusion. Fortune sectors also differ from policy functions: Global Payments is Business Services despite its payments technology activities. A zero in the publisher's Technology category does not establish absence of technology-related business activity. [Classification and role review](../expanded_approach/sector_validation/CLASSIFICATION_REVIEW.md)

## Which factors inform incentive directions?

The incentive application replayed **34 saved FULL outer models** and ran **48,960 held-out permutations**: 38 source factors plus ten non-overlapping domains, 30 shuffles per fold across six ordinary partitions and the separate regional stress test. Derived interactions were rebuilt. Regional correlations and reference scales use the 99 unique development metros.

| Source domain | Mean increase in count MAE when shuffled | Descriptive 95% interval |
| --- | ---: | --- |
| Scale and growth | 3.364 | [1.877, 5.382] |
| Pay levels and relative wages | 1.245 | [0.367, 2.336] |
| Management-company industry | 0.780 | [0.426, 1.187] |
| Industry structure | 0.553 | [0.177, 1.027] |
| Occupational job composition | 0.359 | [-0.077, 0.923] |
| Household costs and access | 0.249 | [0.052, 0.466] |
| Employer establishment density | 0.110 | [-0.042, 0.286] |
| Company context, jointly shuffled | Approximately 0 | Aggregate-count invariance; firm-level probability losses can change |
| Education | -0.029 | [-0.059, -0.004] |
| Business dynamics | -0.038 | [-0.075, -0.003] |

These values measure predictive reliance, not HQ gains from an intervention, beneficial direction or causal elasticities. Structural scale is useful context even when a City program can barely move its metro-wide measurement. Occupational composition has a positive mean signal with material uncertainty; the individual computer/math factor's signal is also uncertain. A training pathway cannot inherit the whole domain's importance. Negative diagnostics remain visible and do not prove policy ineffectiveness or independently justify feature removal.

The scored population above is original49, while shuffles draw from all metros in each held-out fold, including added metros. Domain definitions and shuffle pools differ from the earlier overlapping-group diagnostics, so old/new importance changes are not a paired model comparison. Full company-bundle shuffling preserves the roster and therefore aggregate predicted counts, making near-zero joint count importance a mathematical property of that diagnostic rather than evidence that company traits are useless. Group and member importances are never added. [Current diagnostics](../incentive_weighting/reports/predictive_signals.csv), [interpretation and methods](../incentive_weighting/DIRECTION_RECOMMENDATIONS.md#repeated-predictive-reliance)

## Incentive feasibility and program connections

Version 2 implements the revised quantitative approach: **predictive strength → program-to-factor feasibility → relative practical incentive priority**. Metro outcomes, model selection, fits and probabilities remain unchanged. The earlier empirical-effect-only application is archived with original paths and hashes.

The unit is program × exact factor × eligible population/function × geography × public cost × horizon. The base scenario includes City delivery and named state/workforce partners, a five-year horizon and a $1m-PV planning envelope. That envelope is a scoring convention, not a purchased dose or actual appropriation. City-led alternatives are reported separately; full contractual liabilities and partner costs still need project records.

### Scoring method

Eight dimensions—authority, metric fit, reach, additionality, delivery, cost/capacity, timing/persistence and transferability—receive documented 0–3 ratings. Each has equal base weight, with four alternative weight vectors tested. The source set is standardized: Invest Atlanta official toolkit/rules and related award notices; TCSG training rules; DCA/DOR credit rules and a government JTC evaluation. There are ten program/evaluation source records plus one methodological reference. They supply facts, not percentages.

For the 38 original source factors:

`P_j = 100 * max(I_j,0) / sum_k max(I_k,0)`

`F_jp = 100 * G_jp * sum_d a_d*(s_jpd/3)`

`F_j = highest complete eligible program-pathway index in the declared scope`

`A_j = P_j * F_j / 100`

`W_j = 100 * A_j / sum_k A_k`

P is the normalized predictive-strength share; F is a qualitative feasibility index; A is the unnormalized combined score; W is the normalized practical-priority share. P and W each total 100%. F does not need to total 100 and is not a probability or fraction of the factor moved. Raw negative importance and uncertainty remain visible. Numerical dust <=1e-12 receives no positive share. The four derived interactions inherit their parents rather than receiving independent percentages.

Specific mechanism/availability/recipient failures have zero gates. Legal authority to award funds does not imply direct control over a metro factor. A measured or contracted intermediate with an explicit denominator equation can earn fit 2, without claiming its net additional effect is known. A plausible indirect connection earns 1; a different measurement or unidentified mechanism earns 0. Additionality 1 remains weak: the counterfactual is unresolved. Unknown dimensions cannot be dropped and remaining weights renormalized. Low/base/high criterion values are assessment scenarios, not effect intervals.

All tied highest-scoring programs are retained. Lowest-ID display tie-breaking is not evidence of superiority. Program scores are not added, and multiple factor links do not generate multiple independent budget allocations. These are factor-direction indices using correlated model information, not an optimal program portfolio.

### Scope, evidence and coverage

The updated register contains **100 candidate pathways across 13 programs**, including 67 passing conditional mechanism/availability gates and 33 excluded routes. It audits **800 dimension judgments** with source IDs and a rationale for each. Of the 38 source factors, 20 have a conditionally modeled route; all 42 raw inputs remain accounted for. Two additional direct project measures are evaluated outside R1.

The prior 27-source literature review and 16 application extraction records remain background; they are not relabeled independent validation of the new scores. Local empirical factor-effect coverage is still **0%**. One analyst performed the mapping and consistency review. No independent expert/agency validation, stakeholder swing-weight elicitation or formal Green Book-compliant MCDA is claimed. The methodological source explicitly distinguishes such full appraisal from simple scoring; this is a transparent prioritization heuristic.

The base's original positive predictive mass with a modeled route is **44.32%**. The rest remains context, blocked mechanism or no currently modeled route. The absolute combined-score total is **19.04/100**, despite normalized W totaling 100%. This prevents a relative ranking from concealing limited actionability. Zero modeled feasibility is not a claim that every possible policy has zero effect.

[Full rubric](../incentive_weighting/SCORING_FRAMEWORK.md), [concise source/score provenance](../incentive_weighting/SCORING_SOURCES.md), [all dimension judgments](../incentive_weighting/tables/scoring_dimension_audit.csv).

### Final results: two deliverables

**Deliverable 1: What helps predict HQ presence.** This table includes 38 source-factor strengths, descriptive intervals, positive-partition counts, normalized predictive shares and ranks, plus four dependent-input rows. The leading normalized factor shares are:

| Factor | Predictive-strength share |
| --- | ---: |
| Resident population | 17.61% |
| Private employment level | 16.36% |
| Metro GDP | 16.34% |
| Management-company industry share | 10.77% |
| Average private pay | 8.43% |

These are normalized model-reliance shares, not percentages of HQ presence causally explained. Whole domains and individual members are not combined into the same denominator. In particular, company-context bundle count invariance does not erase the separate individual-factor diagnostics.

**Deliverable 2: Where practical incentive opportunities appear strongest.** This table adds program route, feasibility bounds, adjusted shares, rank movement, source/eligibility details, City-led alternatives and rank stability. It has 42 input rows, with no independent shares for interactions, plus two complementary project measures. Thirteen source factors have positive base practical-priority shares.

| Direction / factor | Original predictive share | Feasibility index | Adjusted priority share | Highest-scoring modeled route |
| --- | ---: | ---: | ---: | --- |
| Private employment level | 16.36% | 45.83/100 | 39.38% | Georgia state Opportunity Zone Job Tax Credit |
| Average private pay | 8.43% | 45.83/100 | 20.29% | WorkSource employer training |
| Industry: retail share 2023 | 5.43% | 37.50/100 | 10.69% | Economic Opportunity Fund |
| Occupational: management jobs per 1000 | 4.52% | 41.67/100 | 9.90% | WorkSource employer training |
| Industry: finance insurance share 2023 | 4.44% | 37.50/100 | 8.75% | Economic Opportunity Fund |
| Employer establishment density | 1.68% | 41.67/100 | 3.67% | New/Emerging Technology Tax Waiver |
| Occupational: legal jobs per 1000 | 1.67% | 41.67/100 | 3.66% | WorkSource employer training |
| Industry: transport warehousing share 2023 | 0.51% | 37.50/100 | 1.00% | Economic Opportunity Fund |

These results recommend conditional emphasis on eligible net-job support, wage/job-quality pathways and selected employer/industry staffing mechanisms. They do not mean that the City should allocate those percentages of its budget or that these are sectors with established HQ shortages. For example, a retail employment-share score is a local economic-condition pathway, not a finding that Atlanta needs more Fortune Retailing HQs.

Population, GDP and management-company industry share remain useful predictors but receive no independent practical share under the currently identified exact-factor routes. Their contextual value remains in R1. National-relative wages, residential rent and other measurement mismatches are not forced into convenient program labels.

Average private pay's route through WorkSource is a conditional wage/skills mechanism, not a claim that participant pay equals the metro average. Management/legal occupation results have weaker proxy fit and qualification/demand conditions; they are prompts for review of employer staffing needs, not verified shortages or a directive to subsidize executive/lawyer hiring. Exact occupation, employee, employer and program eligibility must be established.

Computer/math intensity has a negative base mean incremental signal, so technical training does not acquire a positive combined HQ-priority share through that factor. Training programs can still appear through pay or other supported mechanisms and may have valuable resident outcomes. A whole occupational-domain signal is never assigned to a convenient member. The same zero-share caveat applies to manufacturing and other nonpositive mean signals.

Direct project property costs and usable sites each score **54.17/100** at their own project scale. They are complementary practical opportunities, with blank predictive and adjusted shares because R1 does not measure those inputs. They remain visible without fabricated model support.

### Ranking stability and interpretation

The declared grid has **240 cases**: five criterion-weight vectors × three assessment bounds × eight predictive cases (repeat mean, lower interval, six saved partitions) × two scopes. Only positive combined products are ranked. Ties have minimum/maximum ranks; top-three status requires the maximum tie rank to be at most three.

- Private employment and average private pay remain in ranks **1–2 in every grid case**. Their 100% top-three grid frequency describes this set of assumptions, not statistical certainty or causal validation.
- Retail share ranges **3–7** and appears unambiguously in the top three in **30.0%** of cases. Management occupations range **3–6**, with **36.7%** top-three frequency. Finance/insurance share ranges **3–7**, with **25.8%** frequency. Third-place ordering is therefore assumption-sensitive.
- City-led scope reduces the employment direction's base share from **39.38% to 32.09%** and changes average private pay from **20.29% to 22.73%**. State-credit availability is part of the default employment route; it is not City-controlled funding.
- Grid ranges are sensitivity diagnostics, not confidence intervals. The exercise does not capture every possible program, score structure, effect uncertainty or spatial dependency. Equal criterion spacing, compensating dimensions and best-pathway selection are analyst choices.

Actual effect sizes, attainable original-unit changes and cost-benefit returns remain unestimated. The old 0/5/11.4% job-credit assumption illustration is archived and does not supply current feasibility percentages. Current 0–100 values are standardized rubric scores.

## Overall application for Invest Atlanta

The study now offers two complementary views: **which conditions help predict HQ presence** and **which corresponding incentive pathways look most practical under a documented framework**. It supports quantitative, conditional relative investment directions and helps focus agency review, project development and evaluation. It preserves the earlier conclusion that Atlanta has no established overall HQ deficit and no sector passing the negative-gap screen.

The leading broad directions are eligible job support and wage/job-quality pathways, followed by more assumption-sensitive industry/staffing opportunities. New project proposals should identify actual City addresses, authority and partner commitments, full public cost, targeted occupations/industries, net additional outcomes and persistence. Attraction and retention need distinct cohorts. Distributional benefits, displacement and alternative uses of public funds remain part of any spending appraisal.

The next improvement is independent review of the rating judgments and better project/recipient records, rather than another HQ model search. Those records can replace weak qualitative assumptions with measured scale, delivery, cost and additionality evidence. A future causal evaluation can then assess whether programs change decisions and benefits; the current indices cannot establish that response.

## Verification and deliverables

Historical benchmark checks remain recorded in the underlying studies: expansion 500; earlier expanded permutation 22; calibration/repeated validation 1,470; sector/HQ review 251. The former incentive application recorded 758 checks and 244 unchanged prior artifacts; those results belong to the archived version. Current version-2 numerical, source, link and frozen-input checks are in [application_validation.json](../incentive_weighting/reports/application_validation.json). Check counts do not establish policy effectiveness or independent validation.

The original metro files and saved diagnostic inputs are unchanged. The prior incentive approach and findings are preserved in [the version-1 archive](../incentive_weighting/archive/2026-11-28_application_v1.zip). Current table exports are generated together with their research-folder CSVs; the [deliverables catalog](deliverables/README.md) identifies the two outputs.

- [Deliverable 1: HQ predictive strength](deliverables/deliverable_1_hq_predictive_strength.html) · [CSV](deliverables/deliverable_1_hq_predictive_strength.csv)
- [Deliverable 2: practical incentive priorities](deliverables/deliverable_2_practical_incentive_priorities.html) · [CSV](deliverables/deliverable_2_practical_incentive_priorities.csv)
- [Current quantitative scoring results](../incentive_weighting/DIRECTION_RECOMMENDATIONS.md)
- [Concise scoring sources](../incentive_weighting/SCORING_SOURCES.md)

# Results and application

Compiled 29 November 2026. Analytical results and program-source reviews are the completed 28 November 2026 snapshot; this document does not represent a new data collection or model run. See [process.md](process.md) for the study sequence and [Deliverable 1](deliverables/deliverable_1_incentive_direction_recommendations.html) for the detailed recommendation table.

## Overall conclusion

The study provides an evidence-informed framework for prioritizing incentive directions by combining predictive relevance with program mechanisms, eligibility and practical constraints. It can help Invest Atlanta focus program development, staff attention and evaluation on plausible pathways.

Expanded R1 FULL_RAW is the preferred HQ benchmark. It improves prediction across comparison metros and does not establish an overall Atlanta HQ shortage. The program assessment produces conditional incentive directions, but the reviewed evidence does not yet support empirical numerical Atlanta feasibility weights, a reliable cross-program ranking, or a spending allocation. Predictive relevance and a plausible mechanism are useful prioritization evidence; neither establishes an incentive's causal return.

## Research question and measurement

The broader question is: **Where is Atlanta lagging in attracting and retaining businesses, what explains the differences, and which feasible incentives or place-based interventions should be considered?** The work answers three parts to different degrees:

| Research component | Current finding | Practical implication |
| --- | --- | --- |
| Atlanta's comparative position | A validated spatial benchmark of selected Fortune HQ locations, including sector uncertainty | Assess apparent gaps relative to prediction error before treating them as targets |
| Conditions associated with HQ presence | Held-out predictive diagnostics identify useful regional information | Use this information to screen policy mechanisms while establishing manipulability separately |
| Feasible incentive directions | Named program-to-factor pathways, evidence assessments and eligibility/cost conditions | Develop and evaluate a qualitative shortlist; obtain program effects before assigning precise ranks or budgets |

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

The assessment unit is **program × exact measured factor × target business function/population × geography × public cost × horizon**. The same factor can have different feasibility under different programs. The eight dimensions are authority, metric fit, reach, additionality, delivery, cost/capacity, timing/persistence and transferability. Ordinal 0–3/U judgments organize the evidence; they are not averaged into success probabilities. Design quality and relevance to the local measurement remain separate.

The initial research covered all 42 inputs, 11 program pathways and 27 primary-source references. The application registered 16 additional source records, including refreshed/overlapping references, and populated 16 extraction records; these are not 16 independent new studies. One analyst performed extraction and a consistency pass. No independent second reviewer is claimed.

Where an effect can be defensibly translated, feasibility is the absolute transformed change divided by the observed standard deviation across the 99 development metros. Signed original-unit change stays visible. The proposed investigation index is:

`max(0, held-out predictive importance) × attainable standardized change`

This is a prioritization heuristic, not a marginal HQ response, success probability or return per dollar. Missing evidence stays unknown; only a specific failed eligibility gate receives zero. No PCA, coefficient modification, feature multiplier, class/sample weighting or model refitting was used for the incentive application. [Assessment protocol](../incentive_weighting/APPLICATION_PROTOCOL.md), [evidence and limits](../incentive_weighting/APPLICATION_EVIDENCE.md)

### Final recommendation table

Deliverable 1 contains **23 program-to-factor pathways covering 17 program IDs**: 19 local/scoped cases and four external references. Some programs have multiple rows for different factors or populations.

| Recommendation label | Rows | Meaning |
| --- | ---: | --- |
| Conditional direction | 13 | Plausible intervention route with explicit evidence, eligibility or implementation conditions |
| Insufficient evidence | 4 | The proposed program-to-measurement link cannot yet support a recommendation |
| Ineligible/currently unavailable | 2 | Specific recipient or current-availability gate fails |
| External reference | 4 | Useful evaluation/design example outside Atlanta's delivery authority |
| Supported direction | 0 | No local pathway meets all frozen requirements for this stronger label |

Each row details the program/factor mechanism, predictive signal and interval, attainable low/base/high changes, evidence strength/alignment, all eight dimensions, eligibility, cost/horizon, investigation index, recommendation conditions and ranking stability. The table's practical contribution is a transparent qualitative shortlist, with unsupported connections and remaining evidence needs exposed.

Conditional directions include employer-linked technical training and placements, direct site/property-cost support, eligible employer/site creation, and documented at-risk-employer retention. The startup waiver can be considered for qualifying small employers but does not fit Fortune parents directly. A legacy HQ credit is excluded for new forward awards under the reviewed availability notice. Austin, NYCIDA and Tulsa are external design/evaluation references.

Program inputs must match the measurement. Training certificates are not bachelor's degrees; placements need not be new occupied regional jobs; commercial occupancy relief is not residential median rent; and a suburb-to-City relocation may leave the MSA total unchanged. Site costs can be evaluated directly alongside R1 where the existing macro inputs do not represent the mechanism.

### Numerical scenario and ranking limits

No reviewed local pathway met every requirement for an **empirical numerical feasibility estimate**. One separately labeled Georgia state-Opportunity-Zone job-credit scenario uses assumptions from a published government appraisal and explicit planning conventions:

| Planning component | Value / assumption |
| --- | --- |
| Budget and cost convention | $1m present-value envelope in constant 2026 dollars; assumed $100,000 reserve and 3% real discount rate |
| Credit dose | $3,500 annually per eligible job for five maintained years, modeled as a flat real dose |
| Discrete credited-job capacity | 56 gross credited jobs; approximately $997,623 scenario public cost |
| Additionality assumptions | 0% no-additionality stress; 5% base and 11.4% high from the government appraisal |
| Low / base / high additional sustained MSA jobs | **0 / 2.8 / 6.384**, conditional on full MSA capture and persistence |
| Low / base / high standardized factor change | Approximately **0 / 1.29e-6 / 2.93e-6** development-metro SD |
| Sensitivity | 243 cases varying additionality, discounting, horizon, MSA capture and persistence |

These are assumption-based scenario outcomes, not an observed Atlanta/OZ causal effect, confidence bounds or a count of HQs attracted. The reserve, timing, flat real dose and capture/persistence assumptions require actual project records before practical use. All five years of credit liabilities remain charged even for three-year outcome scenarios. Unquantified adverse, displacement and opportunity-cost effects remain unresolved.

Atlanta training announcements provide real award and capacity anchors: TAG-ED and Techbridge each have a $300,000 nominal 2025 award tied to 150 opportunities over three years. Separate 2026 Goodwill/Urban League awards use different participant targets. Commitments and participants are not measured net additional jobs; the capacity illustrations never become empirical feasibility weights.

With only one compatible quantified net-effect planning scenario, **cross-program ranking stability is not identifiable**. Rank ranges and top-three frequencies remain blank. Unknown programs are not assigned zero effects or ranked last. The quantitative calculation demonstrates how evidence could enter the framework; it does not establish a preferred program. [Scenario and source details](../incentive_weighting/APPLICATION_EVIDENCE.md), [planning grid](../incentive_weighting/reports/planning_scenarios.csv)

## Overall application for Invest Atlanta

The strongest supported use is **direction-setting**: connect relevant regional conditions to actual agency tools, rule out mismatched pathways, and focus staff effort on a manageable set of program-development and evaluation opportunities. The study can prioritize what to investigate and develop while distinguishing predictive support from program-effect evidence. It does not establish that any conditional direction has the highest return, or that increasing its related factor causes HQ attraction.

The next evidence-building phase should select a small number of concrete pathways, verify project addresses and delivery authority, and obtain all eligible/awarded/terminated cases with baseline and follow-up outcomes, complete public costs and a credible comparison group. Attraction and retention need separate cohorts. Outcomes should identify additional sustained jobs, recipient benefits or changed location decisions, with 12/36/60-month persistence and City-versus-MSA effects. These records can support empirical feasibility ranges, meaningful program comparisons and later spending appraisal. Benchmark labels and historical probabilities can remain fixed while the project evidence develops.

## Verification and deliverables

Recorded checks include expansion **500**, earlier expanded permutation **22**, calibration/repeated validation **1,470**, sector/HQ review **251**, initial incentive research **15**, and incentive application **758**. Application verification checked **244 prior artifacts unchanged** and created no new fitted models. These counts concern computational consistency and provenance, not independent causal validation; they should not be summed as independent evidence.

The findings-folder consolidation copied the final table and adjusted its local navigation only. Original analytical files remain in their source folders. The [deliverables catalog](deliverables/README.md) identifies the snapshot, source locations and the place for future tables/charts.

- [Deliverable 1: searchable recommendation table](deliverables/deliverable_1_incentive_direction_recommendations.html)
- [Deliverable 1: full table CSV](deliverables/deliverable_1_incentive_direction_recommendations.csv)
- [Detailed application findings and reproduction](../incentive_weighting/DIRECTION_RECOMMENDATIONS.md)
- [Cross-study decision history](../RESEARCH_HANDOFF.md) (historical pre-application handoff; use the completed application documents for later status)

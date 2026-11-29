# Research handoff: current state, reasoning and remaining work

Updated 28 November 2026 after the incentive-feasibility research discussion. This records the substantive context of the chat so another agent can continue without reconstructing it from old study documents. It summarizes decisions and evidence rather than treating every exploratory suggestion as an adopted specification.

## Research question and current scope

The original question is: **Where is Atlanta lagging in attracting and retaining businesses, what explains the differences, and which feasible incentives or place-based interventions should be considered?** The user wanted studies evaluated on statistical performance, methodological quality, and usefulness for finding incentive opportunities.

The completed quantitative benchmark answers a narrower question: where a fixed roster's **publisher-selected 2025 Fortune 500 HQ points** occur across metros, and how Atlanta's count compares with conditional predictions. It does not observe a historical flow of firms into/out of Atlanta, every office/co-HQ, local jobs at those firms, or incentive acceptance. That difference is central to subsequent policy interpretation.

Keep these distinctions explicit:

- City of Atlanta/Invest Atlanta jurisdiction versus the whole Atlanta MSA.
- HQ stock versus attraction, expansion and retention events.
- Publisher-selected HQ location versus complete physical corporate footprint.
- Predictive reliance versus feasible policy influence versus causal incentive effectiveness.
- A company's Fortune sector versus the functions an incentive might target.

The user explicitly deferred broader corporate footprint because it adds too much uncertainty. The current model outcome and roster have not been broadened. Their latest analytical instruction was **research and reporting only** for the feasibility framework. The present instruction updates documentation; it does not apply weights, run PCA, retrain models or initiate a new causal evaluation.

## Sequence of decisions and their reasons

### 1. Start from Study 1's refined R1 logistic benchmark

Study 1 provides a clear fixed company–metro outcome, source-preserving inputs, whole-metro held-out evaluation and nested tuning. Its 42 raw inputs comprise 34 regional indicators, four company characteristics and four derived interactions. Companies stay separate until probabilities are aggregated to metro HQ counts. Model selection emphasizes held-out count error; ordinary threshold classification accuracy would be misleading for this rare outcome.

Original R1's supplied-partition count MAE is **3.564**, compared with **4.113** for the earlier logistic specification and **4.016** for the employment reference. Its Atlanta expectation is **9.173** versus 15 observed. These are the original 50-metro results, not the latest expanded/repeated results. [Refined Study 1](study_1/feature_refinement/FINAL_RESULTS.md)

Artem contributed useful expansion, size-normalization, diagnostic and policy-actionability ideas, but its different outcomes and datasets prevent declaring a direct numerical winner from unrelated model scores. The adopted direction was to transfer stronger design features into the comparable R1 benchmark. [Artem's normalized model and realism overlay](Artem/EMPLOYMENT_NORMALIZED_CORPORATE_ANCHOR_MODEL.md)

### 2. Do not adopt localized grouping

The grouping study tested global/local probability blending and Atlanta-focused validation. Focus MAE was **4.204** for grouping, **4.106** for focused global tuning and **3.812** for unchanged R1. Final grouping chose **alpha=0**, and four of five outer folds also chose zero local weight. The added complexity did not improve the stated benchmark. Retain the global model; do not describe the old grouping preparation README as evidence that execution is still pending. [Executed grouping results](grouping%20study/FINAL_RESULTS.md)

### 3. Add size reporting and held-out explanation, then test geography

The user authorized, in order: size-adjusted reporting and held-out permutation diagnostics for current R1; then a matched test of expanded-geography R1; later, expanded-model permutation diagnostics. Broader footprint was explicitly excluded.

Size adjustment reports HQs and errors per **100,000 2024 private jobs**. It changes the denominator/reporting units, not the logistic target, training weights or fitted coefficients. Atlanta's 15 observations equal approximately **0.593 per 100,000 jobs**, versus expanded expectation **0.433**. This does not adopt Artem's different workforce vintage or regional/divisional-HQ numerator.

Geography expanded from 50 to 100 MSAs while retaining the same 498 eligible firms, 42 inputs, original labels and original macro values. All 1,700 original macro cells reconciled within the declared tolerance; six unique regional cells remain explicitly missing and use train-only imputation. There are 49,800 company–metro rows, 462 selected points in the 100-MSA frame and **447 positives in the 99 non-Atlanta development metros**. Added metros contribute 27 positives; 31 of the added 50 have zero selected HQs. Outside-frame firms remain in the candidate roster with selected-point zeros in the frame.

On the identical original 49 held-out metros and supplied partition, expansion improved count MAE **3.564 → 2.879 (19.2%)**, RMSE **4.697 → 3.975**, and Atlanta-focused MAE **3.812 → 2.873**. The paired fixed-prediction MAE interval favored expansion. This supported adoption, with original49 as the matched primary population. Do not use the easier pooled all99 MAE as the headline improvement. [Expansion results](expanded_approach/FINAL_RESULTS.md)

Both original and expanded permutation analyses are complete: 38 source factors plus five joint groups, 30 shuffles per fold, on held-out data with saved models. Expanded diagnostics report matched original49 and all99 separately. Regional blocks move between metros; company traits move consistently between companies; interactions are rebuilt. No refitting follows a shuffle.

Expanded matched-original49 count-MAE degradation when permuted is approximately **3.248 for regional scale**, **1.056 for industry structure**, **0.912 for occupations**, **0.778 for management-company share**, and **0.671 for average private pay**. Entry/exit dynamics have weak/negative mean incremental count importance. These are model-reliance diagnostics, not effect directions or causal weights. Groups overlap individual factors, so do not add or normalize all these values together. Current factor importances come from the supplied partition, **not a completed six-partition repeat of permutation analysis**. [Expanded diagnostics](expanded_approach/reports/expanded_permutation_importance.csv)

### 4. Repeated validation, calibration and ablations

Six fivefold whole-metro partitions were evaluated: the supplied partition and five seeded partitions. A separate four-region holdout provides a geographic stress test. Atlanta remains excluded from fitting/tuning, and all company rows for a metro stay together. The same firms can appear across geographic folds because this is transfer across places for a fixed roster, not unseen-company generalization.

| Procedure | Repeat-mean count MAE on original49 | Decision and reason |
| --- | ---: | --- |
| Original 50-metro R1 | 3.551 | Historical comparison |
| Expanded FULL_RAW | **3.072** | Retain as primary |
| NO_RATES_RAW: remove entry/exit rates | 3.028 | Best point estimate, but gain 0.044 is below frozen practical minimum of 0.05 HQ/metro; credible lean alternative |
| NO_MANAGEMENT_RAW | 3.459 | Worse in all six partitions; retain management share for prediction |
| FULL_SIGMOID | 3.169 | Pooled totals improve, held-out performance does not earn adoption |
| FULL_SIZE | 3.423 | Same conclusion; keep as diagnostic rather than adopted correction |

The stronger summary for expansion is **13.5% lower MAE**, with improvement in all six partitions and paired mean difference **−0.479**, descriptive interval approximately **[−0.871, −0.119]**. The earlier 19.2% remains correct for one supplied partition. Always identify which evaluation is being quoted. Expanded regional-stress MAE is **3.397**, versus **3.544** for original R1.

Calibrators were fitted from inner out-of-fold predictions within outer training metros. Better pooled count alignment did not translate into better MAE/probability losses. Conditional imbalance remains: repeat-mean FULL_RAW expects **370.8 versus 420 observed** in original49 and **51.3 versus 27** in added50. Preserve those flags. Do not force totals to match or select a calibration because Atlanta looks more attractive.

Average losses within metro across repeats before comparisons; repeats reuse economies and do not create independent samples. Bootstrap intervals condition on retained predictions and omit full selection, source and spatial uncertainty. The 49,302 development rows do not provide 49,302 independent regional environments. [Calibration/repeated-validation results](expanded_approach/calibration_analysis/FINAL_RESULTS.md)

### 5. Validate sectors and review HQ roles before policy interpretation

The sector study evaluated all 21 sectors across the six partitions plus geographic stress, with sector-specific employment baselines learned from outer training metros. R1 has lower point MAE in **17/21** sectors and wholly favorable paired intervals in **9/21**, before multiple-comparison adjustment. Health Care and Financials show clearer advantages; Technology's advantage remains uncertain.

| Atlanta sector | Observed / final expected | Interpretation |
| --- | --- | --- |
| Technology | 0 / 1.670 | Stable apparent negative gap; held-out uncertainty too large to establish an unusual shortage |
| Health Care | 0 / 0.999 | Same conclusion despite clearer sector predictive improvement |
| Financials | 2 / 2.177 | Small residual changes sign across refits |
| Transportation | 3 / 0.324 | Persistent positive local concentration; a retention-research lead |

Technology is the largest apparent deficit in 90% of ordinary refits, and Technology/Health Care occupy the first two deficit ranks throughout. Their rank/sign stability does not establish meaningful shortage magnitude. With zero observations, any positive expectation produces a negative residual. Empirical 95th-percentile sector error radii are **4.949 Technology** and **1.753 Health Care**, larger than the respective gaps. **No negative sector gap passes the predeclared exploratory screen.** The envelopes are heuristic error diagnostics, not formal confidence/prediction intervals or familywise tests.

Transportation's concentration persists under ordinary/regional and feature-removal refits. It is not proof of retention risk, past incentive success or future incentive responsiveness. [Sector findings and gates](expanded_approach/sector_validation/FINAL_RESULTS.md)

All **500** broad sectors and detailed industries match the historical ranking. Dated primary office/HQ evidence supports all **15 Atlanta selected records**. The bounded HQ-role review covers 20 firms, not an exhaustive physical-HQ census or a formal influence-statistic audit of all 498 cases.

| Issue | Recorded treatment and reasoning |
| --- | --- |
| Block | Filing says no formal HQ under distributed work; preserve publisher Oakland point in primary comparator, test exclusion of its entire panel as physical-HQ sensitivity |
| QVC Group | Parent CIK is 1355096; saved supplementary CIK 1254699 route identifies the operating subsidiary. Parent office moved to West Chester on 29 May 2025; test later-year Philadelphia timing rather than silently overwrite Denver snapshot |
| ICE | Atlanta and New York HQs; Atlanta point is supported, New York is not inferred absent |
| Kraft Heinz | Chicago/Pittsburgh co-HQs; preserve publisher-selected Chicago and defer broader multi-HQ target |
| Lululemon / Autoliv | Preserve exclusions from every supervised metro; foreign principal HQ evidence does not resolve qualifying US HQ role and does not justify all-zero labels |
| GuideWell | Source broad sector is **Financials**, despite a detailed managed-care industry label. Alternative Health Care assignment is a sensitivity, not a source correction |
| Global Payments | Business Services in Fortune taxonomy while undertaking payments technology/software functions; zero broad Technology HQs does not imply absence of technology-related activity |

The GuideWell Financials-to-Financials initial proposal was a no-op caused by a mistaken assumption. It was corrected before the substantive Health Care alternative; archived no-op artifacts are explicitly non-results. A historical coverage paragraph also mislabels excluded Lululemon as Apparel; ranking/cohort correctly say Retailing. Do not propagate either error into new analysis. [Classification/evidence review](expanded_approach/sector_validation/CLASSIFICATION_REVIEW.md)

Four independently retuned supplied-split sensitivities—Block exclusion, later-2025 QVC, GuideWell alternative, joint—leave Atlanta at **15 observed versus about 10.72–10.96 expected**. They do not change the overall conclusion. Final base expectation is **10.962**, residual **+4.038**. Thirty ordinary refits range **9.27–12.51**; that is fit sensitivity, not a confidence interval. A positive residual is not evidence of exceptional policy performance.

### 6. Research an incentive-feasibility overlay before estimating weights

The user's proposed principle is that factors should earn policy priority through both predictive signal and how realistically incentives can move them. Employment/GDP should not dominate merely because they predict well. A less predictive but meaningfully adjustable condition might merit higher investigation priority.

Research/reporting in `incentive_weighting/` is complete: **27 primary-source references, 11 program pathways, all 42 raw-input assessments, eight evaluation dimensions, evidence grades, extraction templates and an implementation plan**. No numerical causal feasibility weights, combined weighted ranking, new grouped permutation run or PCA model has been produced. The preliminary 0–3 control/proximity assessments are explicit analyst judgments grounded in rules/mechanisms; they are not empirically estimated success probabilities. The extraction/weight templates contain headers only. [Three-part research report](incentive_weighting/REPORT.md)

The proposed unit is **program × exact measured factor × eligible business function/population × geography × budget × horizon**. Evaluate authority, metric fit, reach, additionality, delivery, cost/capacity, timing/persistence and evidence transferability. Missing effectiveness evidence is unknown, not zero. A specific ineligible case can receive a zero eligibility gate.

An attainable factor move can be expressed as `F = abs(transformed change) / reference standard deviation`, with original-unit effects and signed direction retained. A proposed **investigation heuristic** is `max(0, held-out importance) × F`. This is not a marginal HQ response: permutation degradation is not a causal derivative. Beneficial direction requires separate evidence. Do not invent a group weight by averaging incompatible movements or give a group signal to one convenient member. [Detailed framework](incentive_weighting/SCORING_FRAMEWORK.md)

The literature does not provide universal weights. Typical business-incentive additionality ranges differ from specialized program results; small-firm subsidy effects need not transfer to Fortune HQs; randomized training effects vary across providers and time. Atlanta/Austin/NYC administrative outputs or no-default measures do not identify causal success. Tulsa Remote concerns household moves under an observational, program-sponsored evaluation. Literature estimates have different denominators and should not be pooled into an Atlanta probability. [Evidence and city comparison](incentive_weighting/EVIDENCE_REVIEW.md)

Most R1 inputs are regional conditions or indirect proxies, not directly adjustable program doses. Training certificates are not bachelor's degrees; occupied-job intensity is not skilled-applicant availability; residential rent is not office occupancy cost; management occupations differ from management-company industry; project tax relief is not regional price parity. City tools may move a project while barely changing a metro denominator. Direct site/cost/skills measures may belong in a future project dataset rather than being forced into current macro factors.

Review all 42 inputs, but retain structural/company context and do not allocate 42 independent policy weights. The 38 source inputs have ten non-overlapping reporting domains; four interactions inherit their underlying pathway. **PCA is not required or adopted.** Begin with interpretable grouping and dependence-aware diagnostics. If predictive simplification is later tested, fit any selection/PCA only inside training folds and validate it as a new specification. Retain current R1 probabilities; raw multiplier weights can cancel under StandardScaler, coefficient multipliers change an unvalidated probability model, and sample/class weights do not represent factor manipulability.

The five-year/$1m-PV convention, three/ten-year sensitivity and illustrative discount-rate scenarios in the framework are **proposals**, not user-approved budgets, observed effects or statutory Georgia requirements. Two-reviewer scoring is a proposed quality process, not authorization to spawn agents, contact external parties or impose an approval gate. [Parameter assessments](incentive_weighting/PARAMETER_REVIEW.md), [implementation procedure](incentive_weighting/IMPLEMENTATION_PLAN.md)

## What is complete, what remains, and the next sensible sequence

Completed and retained:

1. Original refined R1 and the executed negative grouping comparison.
2. Size-adjusted reporting and original/expanded held-out permutation diagnostics.
3. Matched geographic expansion comparison, repeated validation, calibration and two removal tests.
4. Sector errors, gap/rank sensitivity, historical taxonomy audit and bounded HQ-role sensitivities.
5. Literature/program research and a standardized feasibility-assessment procedure with preliminary 42-input judgments.

Still to do on a future implementation instruction:

1. **Specify the decision object and planning scenario.** Pick whole-company HQ, a corporate function, project expansion, net jobs or resident welfare; separate attraction from retention. Identify City-only versus named state/regional delivery, budget, horizon and relevant addresses.
2. **Collect/extract program evidence.** Use the prepared templates. Record eligibility, offers/awards, mature and terminated cohorts, baseline/follow-up outcomes, paid/foregone-tax costs, delivery and persistence. Distinguish observed, announced, projected and causally additional results. The public sources reviewed do not supply an Atlanta-wide causal success rate.
3. **Estimate exact first-stage effects and translate scale.** Supply a defensible counterfactual, units and low/base/high ranges, numerator/denominator changes, displacement/leakage and price-year/cost treatment. Avoid discounting delivery/reach twice when an intention-to-treat estimate already includes them. Keep unresolved effects missing.
4. **Assess grouped predictive reliance.** Inspect regional correlation on unique metros and recompute planned non-overlapping source-group diagnostics using saved outer fits across six partitions, rebuilding interactions. This step is planned; the existing 43-factor diagnostics are already complete for their supplied-split design. Keep regional stress separate and avoid claiming independent confirmation from reused locations.
5. **Estimate and compare feasibility ranges.** Keep statistical signal, attainable movement, quality/alignment and public benefits visible separately. If data do not support scalar group/member scores, retain a qualitative domain lead or coherent scenarios.
6. **Evaluate ranking sensitivity.** Compare program scopes, budgets, horizons, reach, persistence and effect assumptions. Use bounds/scenario grids unless probability distributions are justified. Do not tune judgments to favor an Atlanta sector.
7. **Develop a longitudinal causal evaluation for policy claims.** Actual business/project decisions and an appropriate comparison design are necessary to estimate attraction, retention and incentive effects. A weighted cross-sectional benchmark cannot supply that identification.

PCA, a new wider model search, broader footprint labels and changing the benchmark for a more appealing policy story are not prerequisites. The latest instruction is documentation; no future item above should be described as already implemented or inferred to have been requested now.

## Documentation precedence and preservation

Use [root README](README.md) → this handoff → [expanded current handoff](expanded_approach/CURRENT_HANDOFF.md) and [incentive policy handoff](incentive_weighting/RESEARCH_HANDOFF.md). For exact numeric results, use the corresponding result tables/contracts; resolve discrepancies against those artifacts rather than conversation shorthand.

The original `expanded_approach/README.md` and `FINAL_RESULTS.md` describe the initial expansion. Calibration's recommendation to perform sector review has been completed. `expanded_approach/RESEARCH_STATUS.md` is a preserved **pre-incentive-research** status snapshot consumed by the weighting research. `study_1/CURRENT_STATUS.md` records November 10, and grouping's preparation README precedes its executed result. These do not supersede the later handoffs.

Some old Markdown files are fingerprinted source inputs or manifest outputs. They remain unchanged to preserve completed-run checks. Navigation updates go in current addenda and unfingerprinted entry documents. Do not silently rebaseline old snapshots to hide changed inputs. Result-report builders can rewrite their stage-specific status prose; regeneration does not promote their historical interpretation over this cross-study handoff.

Current recorded verification outcomes are: expansion **500** checks, expanded permutation **22**, calibration/repeated validation **1,470**, sector/role **251**, incentive research **15**. These checks validate the documented artifacts and provenance; they do not establish causal policy effectiveness.

## Practical continuation notes

- Workspace root: `/Users/shanelarkin/Downloads/aidatalab`. The actual folder names are `Artem`, `grouping study`, `study_1`, `expanded_approach`, and `incentive_weighting`. Quote paths containing spaces.
- Use existing saved results for inspection. The old 98-firm training entry point is retired. Rebuilding is unnecessary to read the current findings.
- The expanded launcher reuses the pinned local Python/runtime and sets single-thread numerical limits. Use documented launchers rather than system Python for model reloads; inherited imports require the recorded OpenMP/library environment.
- Research-data/result verification commands are documented per folder. The incentive preparation/check script regenerates curated assessment tables and headers-only templates; it is not an append-safe importer for future manually completed evidence records. Version/copy populated evidence before rerunning or change the workflow deliberately.
- Existing benchmark contracts, source/model snapshots and provided masks/folds should remain authoritative. Do not renormalize company probabilities across metros, turn unknown office/HQ roles into absence, or change a publisher category to improve a gap.
- No permission or external-contact action is pending. Research suggestions in the documentation do not authorize sending messages or create an obligation to run delegation. Continue the user's next concrete instruction within its stated scope.

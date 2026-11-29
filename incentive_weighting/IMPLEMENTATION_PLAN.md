# Procedure after the research phase

No steps below have refitted R1 or applied numerical weights. The current task creates the research specification, parameter assessments, program inventory and extraction templates.

**Continuation status, 28 November 2026:** the literature/program review and preliminary 42-input assessment are complete. The phases below remain proposed implementation, not work already performed or an instruction to execute during this documentation task. Read the [policy handoff](RESEARCH_HANDOFF.md) and [cross-study handoff](../RESEARCH_HANDOFF.md) before continuing. The five-year/$1m-PV scenarios and reviewer process are planning proposals, not empirically estimated weights or user-fixed budgets. The preparation script recreates blank templates, so preserve future populated extraction records before regeneration.

## Phase 1: freeze the decision and the evidence rules

1. Keep expanded R1 FULL_RAW as the frozen 498-company, 99-development-metro comparator. Preserve Atlanta's holdout role, the two firm exclusions, current calibration result and sector uncertainty findings.
2. Specify the policy outcome: whole-company selected HQ, a particular corporate function, a site expansion, net additional jobs or resident welfare. Attraction and retention need separate outcomes and cohorts. Do not add broader corporate-footprint labels to the present benchmark.
3. Use a five-year horizon and common public-cost budget as an initial planning convention; compare three/ten years and actual program-scale budgets. Separate City-only and named-partner scenarios. Resolve address eligibility before treating an MSA firm as a City prospect.
4. Freeze evidence grades, unit conversions, missing-evidence treatment, proposed mechanism groups and ranking sensitivity rules. Scores should not be adjusted to make a favored sector or program rank first.

Deliverable: a dated protocol and populated extraction records with sources and unresolved issues.

## Phase 2: extract evidence and estimate attainable changes

For each plausible pathway, populate `templates/evidence_extraction.csv`. Two reviewers check design, outcome alignment, public cost and historical/current rule dates. Obtain mature award cohorts with baseline and follow-up employment, wages, site/function, location, incentives offered/paid, cancellations, clawbacks and eligibility. Administrative totals without a valid counterfactual remain delivery evidence only.

Estimate effects first on the program's actual immediate outcome, then translate to the exact R1 factor using explicit numerator/denominator equations. Record all assumptions. For site/property cost or training outcomes with no credible translation to a current macro variable, retain a separate project-level pathway rather than inventing a macro effect.

Populate `templates/weight_estimation.csv` with program/parameter-specific attainable-change ranges and budget/horizon. Unknown values remain missing. A specific project's ineligibility can be zero; absence of evidence cannot.

Suggested first evidence collection priorities are:

- Project property/occupancy costs, usable sites and relocation support: close to several existing City financing tools, although currently missing as direct R1 measurements.
- Training, placements, skill shortages and persistence: connect City/State delivery to a precise project/worker measure. Avoid treating certificates as degrees or trained people as net additional regional occupied jobs.
- Establishment survival/creation and access to commercial space: establish eligible employer-business coverage and scale. Keep broad startup evidence separate from Fortune-HQ effects.

These priorities concern evaluability and mechanisms, not a final incentive allocation or a new model ranking.

## Phase 3: handle overlap before combining importance and feasibility

The parameter table assigns the 38 original source inputs to ten non-overlapping reporting blocks: nine regional domains plus company context. The four derived interactions inherit their source pathway and are not an eleventh independent policy priority.

1. Inspect correlations among the 34 regional inputs using one row per development metro. Company repetition does not increase the sample size for regional correlation or PCA.
2. Retain substantively distinct indicators even when correlated. For example, a pay level and an occupational employment share answer different mechanism questions. Statistical similarity alone does not make them interchangeable interventions.
3. Recompute grouped permutation diagnostics for a clearly defined non-overlapping source partition using saved outer models. Shuffle regional blocks at metro level; company traits at company level. Rebuild dependent interactions after each shuffle. Do not sum earlier individual and overlapping-group importances.
4. Assess group reliance across the six saved partitions, averaging losses within metro before uncertainty analysis. The currently joined factor importances come from the existing provided partition, not six independent importance replications. Keep the four-region test separate. These remain post-selection diagnostic comparisons; genuinely independent confirmation needs new locations/time or a new untouched sample.
5. A group's strong signal does not assign all its members equal causal importance or equal feasibility. Match the proposed intervention to the measurement(s) it can move. If only a group signal is reliable, report a domain research lead rather than fabricated precise member rankings.

No PCA is required for those steps. If dimensionality reduction is later a separate forecasting objective, compare a representative-per-cluster specification and optional within-domain PCA with FULL_RAW. Fit imputation, scaling, clustering/PCA and component selection only within training folds, and retune inside each outer training split. Choose components by held-out predictive performance and interpretability, not simply a high explained-variance percentage. Report MAE/RMSE, probability losses, calibration, repeated-partition stability and the regional stress test. The earlier NO_RATES result is a credible lean alternative; the poorer NO_MANAGEMENT result cautions against dropping a less actionable variable from a predictive model. [Earlier validation](../expanded_approach/calibration_analysis/FINAL_RESULTS.md)

## Phase 4: publish the overlay and test sensitivity

Publish one review table with: pathway/group, benchmark signal and interval, exact policy dose, attainable factor change and range, authority/reach, evidence grade/alignment, public cost/horizon, derived investigation index and ranking robustness. Provide the original-unit effect alongside any standardized number.

Use conservative/base/optimistic effect assumptions. Compare City-only versus partner scope, horizons, displacement and persistence. Use scenario grids when probabilities are not supported; use joint simulation only where distributions and dependencies are defensible. Include program eligibility and capacity constraints. Do not assume all uncertain effects are positive.

An illustrative interpretation would be: “This pathway combines a supported predictive signal with a measurable, affordable factor change, and stays among the leading research options under most specified scenarios.” It would not be “this incentive will attract a particular number of HQs.”

For model-based scenario displays, change only feasible inputs coherently, rebuild interactions and maintain realistic joint relationships. R1's scenario response is conditional prediction under an associational model, not an identified policy effect. Do not overwrite the observed benchmark with the scenario or claim original calibration validates new interventions.

Final public spending recommendations also need cost-benefit/distributional analysis and a credible attraction/retention evaluation. Feasibility ranks what can be influenced; it does not establish the social value or causal response to doing so.

## Operations to avoid

- Multiplying raw features by positive weights before the existing StandardScaler: the constant generally cancels during centering/scaling.
- Multiplying fitted coefficients by feasibility scores: changes probabilities without estimating or validating a new model.
- Using row/sample/class weights to represent factor actionability: these change which observations or classes drive training, not policy manipulability of a factor.
- Treating importance as direction, a causal elasticity or a dollar return.
- Giving all 42 inputs independent budget shares, especially both main effects and derived interactions.
- Raising a policy score because it creates a more attractive Atlanta gap.

If policy-informed regularization is ever explored, treat it as a new predictive specification with an explicit penalty/prior, nested tuning and full validation. It is unnecessary for the recommended separate overlay and cannot make R1 causal.

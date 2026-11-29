# Incentive-feasibility research handoff

Updated 28 November 2026. This captures the policy discussion and its decision status. Read the [cross-study handoff](../RESEARCH_HANDOFF.md) for the quantitative benchmark history, and [REPORT.md](REPORT.md) for the user's requested three-part research response.

## What the user wants and why

The user proposed weighting explanatory factors by how difficult it is for incentives to influence them. Strong prediction alone should not put employment/GDP at the top of the intervention agenda. An easier-to-influence factor might deserve more attention despite a weaker predictive signal; conversely, a sufficiently strong signal could offset a smaller feasible change.

The requested phase was **research and reporting only**, covering applicability, literature and Invest Atlanta/peer-city programs, a standardized evidence-backed assessment framework, and whether all parameters or dimension reduction should be used. Research documents and preliminary assessments have been created. **No final numerical weights, weighted ranking, weighted probabilities, new PCA model or new grouped permutation run has been estimated.**

## Current recommendation

Keep expanded R1 FULL_RAW and its calibration unchanged. Add an independently inspectable **investigation-priority overlay** rather than altering coefficients or fitting weights. Assess the intervention's ability to move the exact factor at the relevant budget, horizon and geographic scale. Do not infer the beneficial direction of a change from permutation importance.

Separate:

1. Predictive reliance: held-out model performance when information is perturbed.
2. Feasible factor change: program-to-measurement effects, costs, eligibility, reach, delivery and timing.
3. Incentive effectiveness: causal attraction/retention or resident-benefit effects under a credible counterfactual.

The suggested `positive importance × attainable standardized change` product is an explicitly declared research heuristic. It is not expected additional HQs, causal marginal effect, calibrated probability or public-spending formula. A whole-factor shuffle does not measure a marginal intervention response. If only a broad group signal is reliable, retain a domain lead rather than awarding its importance to one convenient member.

## Why the original Artem rubric was extended

Artem used a 50% control / 30% program-fit / 20% reach realism rubric outside its model. Those percentages are analyst choices, not empirically estimated success weights. The new framework preserves its useful separation from prediction while requiring exact-metric fit, additionality, delivery, cost/capacity, timing and evidence transferability. No universal replacement percentages were invented.

Most current R1 inputs are metro-wide conditions rather than direct levers. Examples that explain the cautious assessments:

- A training certificate is not a bachelor's degree, and a trained worker is not necessarily an additional occupied regional job.
- Firm property/office cost relief is not ACS residential median rent or BEA regional price parity.
- Establishments per thousand jobs requires both establishment and employment changes; consultations and licenses are different outputs.
- Management occupations and the NAICS management-company industry are distinct concepts.
- A move from elsewhere in the Atlanta MSA into the City may benefit the City without increasing the MSA total.
- Global company revenue/workforce, publisher sector and ownership categories are context/segmentation, not independent local incentive levers.

Broader corporate footprint remains explicitly deferred. Zero Technology/Health Care selected HQ counts are not verified shortages or evidence of absent related functions. Sector uncertainty and HQ-role qualifications must remain attached to any overlay. [Latest sector findings](../expanded_approach/sector_validation/FINAL_RESULTS.md)

## Evidence completed and limitations

The folder contains **27 primary-source references, 11 named program pathways and assessments of all 42 raw inputs**. The 0–3 control/proximity ratings and triage tiers are preliminary analyst judgments informed by program rules and mechanism research. They are not numerical causal feasibility weights. The final-weight column is empty and the extraction/estimation templates contain headers only.

Literature and program findings support heterogeneity, not universal weights. Business-incentive additionality estimates vary by intervention and recipient; small-firm manufacturing results cannot automatically transfer to Fortune HQs; randomized training findings differ by provider and follow-up. Atlanta's published supported-job/investment totals, Austin's performance-payment rules, and NYCIDA no-default good standing measure different things from causal success. Tulsa Remote evaluates household moves with observational comparisons and program sponsorship. Do not pool these estimates or label any one an Atlanta-wide success rate.

The source registry records two access limits: the linked Atlanta annual-report viewer exposed no report text, so official homepage totals were used; the auditor's direct TAD page/PDF returned 404, so the limited audit discussion uses an indexed primary summary and accessible agency response. The NYCIDA performance table and footnotes were visually inspected. No full Austin applicant/award cohort was reconstructed. [Evidence review](EVIDENCE_REVIEW.md), [source registry](sources/source_registry.csv)

## Framework status: adopted direction versus proposals

Established current direction:

- Preserve forecasting controls and raw R1 probabilities.
- Review all parameters; weight distinct intervention pathways rather than allocating 42 independent policy shares.
- Keep four interactions dependent on their underlying source pathway and rebuild them after coherent changes.
- Start with interpretable source grouping. PCA is not necessary and has not been run.
- Keep authority, fit, reach, additionality, delivery, cost, timing and transferability visible separately. Unknown evidence remains missing; a program's specific ineligibility can be zero.

Proposed implementation conventions, **not adopted numerical estimates or user-specified budgets**:

- Five-year and $1m-PV comparison, with three/ten-year and actual program-size scenarios.
- Illustrative discount-rate sensitivity rather than a claim about a Georgia statutory rate.
- Independent reviewers and evidence-grade anchors. This is a quality-process recommendation, not authorization for automatic agent delegation or external contact.
- Attainable standardized-change weight, ranking sensitivity, and optional conservative importance screen.
- Ten non-overlapping source reporting domains. The register defines them; new grouped importance has not yet been computed.

If a first-stage estimate already includes take-up/delivery or displacement, do not multiply those factors again. Preserve signed direction, original units and effect intervals. A program with a direct location/cost mechanism outside current macro factors should remain a separate research pathway rather than receiving an invented macro effect or automatic rejection.

## Remaining work in order

1. Specify the decision object, geography/addresses, program ownership, horizon and budget.
2. Populate the evidence-extraction template with comparable cohorts, counterfactual design, costs, delivery, persistence and uncertainty.
3. Translate program effects into exact factor units and MSA denominators; retain missing values where the translation is unsupported.
4. Inspect correlations on unique metros and assess proposed grouped reliance across saved partitions, with interactions rebuilt. Existing per-factor diagnostics are supplied-partition context, not six independent repeated importance results.
5. Estimate feasible-change ranges only where evidence supports them, then compare investigation rankings under scope/cost/horizon and causal-effect assumptions.
6. Develop longitudinal project/relocation data and a causal evaluation for actual attraction, retention and incentive-effect claims.

The [implementation plan](IMPLEMENTATION_PLAN.md) supplies operational detail. None of these future steps should be marked complete merely because a template or protocol exists.

## Files and regeneration

The [parameter register](PARAMETER_REVIEW.md) and [assessment CSV](tables/parameter_assessment.csv) document exact measurement, proposed program route, rationale and source IDs. They retain existing predictive importance separately from the unestimated feasibility field. The [framework](SCORING_FRAMEWORK.md) defines scoring and uncertainty.

`python3 incentive_weighting/scripts/prepare_and_check.py` regenerates the curated tables, parameter/source Markdown and headers-only templates, then checks source preservation and coverage. It is **not append-safe for a future populated evidence template**: copy/version completed extraction records before rerunning, or deliberately revise the script. It does not fit models, estimate weights or refresh changing program data. The recorded research checks pass **15/15**.

The input snapshot intentionally retains `expanded_approach/RESEARCH_STATUS.md` as the earlier pre-incentive status, not as today's complete handoff. Do not edit/rebaseline that historical dependency to make it look current. Current cross-study status is in the [root handoff](../RESEARCH_HANDOFF.md) and [expanded addendum](../expanded_approach/CURRENT_HANDOFF.md).

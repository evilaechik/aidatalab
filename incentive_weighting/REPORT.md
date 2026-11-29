# Incentive feasibility weighting: three-part report

28 November 2026. **The framework can be applied now as a transparent research-priority overlay. Keep the validated R1 predictions unchanged. Actual numerical weights require evidence about achievable changes in each measured factor, at a specified budget and geographic scale.** The current research supports a standardized assessment and provisional judgments, rather than a defensible set of universal causal weights.

## 1. Could this framework be applied now, and how?

Yes. Your underlying idea is sound: a highly predictive condition should not automatically become the preferred policy target when an agency has little ability to change it. A less predictive factor can merit more investigation if an affordable intervention can move it meaningfully.

Use three separate quantities:

| Quantity | Question | Evidence |
| --- | --- | --- |
| Predictive signal | Does the factor help R1 predict held-out HQ locations/counts? | Existing held-out permutation diagnostics, intervals and validation |
| Incentive feasibility | Can a named program change this exact measured factor, for the relevant firms and place, within the budget and time horizon? | Authority, eligibility, implementation records and causal evidence of factor changes |
| Incentive effectiveness | Does changing the program or factor improve attraction, retention or resident welfare? | Project/relocation histories and a credible counterfactual evaluation |

For research prioritization, combine positive predictive signal with an evidence-supported attainable change. A useful definition is `priority = positive held-out importance × attainable change in standard-deviation units`. Label this an investigation index. A whole-variable permutation is not a marginal causal effect, so the product cannot be interpreted as additional HQs or an incentive return. [Permutation-importance guidance](https://scikit-learn.org/stable/modules/permutation_importance.html)

Employment and GDP therefore stay in R1 as essential context, while their limited short-run manipulability can reduce their policy priority. Do not force easier variables to improve predictive accuracy by giving them favorable policy weights. Their predictive contribution still comes from held-out evidence; feasibility answers a different question.

There is an important qualification: **most current R1 variables are metro-wide conditions, not direct program levers.** Workforce training is more directly actionable than total GDP, but training does not necessarily change the metro's bachelor's-degree share or occupied computer-job share. Establishment grants may reach individual businesses without measurably changing establishments per thousand jobs. Firm tax relief is not a change in regional price parity or residential median rent. These distinctions can substantially lower apparently attractive weights.

Artem's earlier overlay used analyst-chosen shares of 50% city control, 30% program fit and 20% geographic reach. That is a useful preliminary organizing rubric. It is not an empirically estimated success model. The proposed framework adds exact-metric fit, causal additionality, budget/scale, delivery, timing and transferability, and avoids presenting those percentages as established by literature. See [the existing Artem approach](../Artem/EMPLOYMENT_NORMALIZED_CORPORATE_ANCHOR_MODEL.md).

The benchmark measures 2025 publisher-selected HQ stock across MSAs. The program inventory reflects publicly available policy as of November 2026. Use it for forward planning, not as evidence that these current tools explain earlier HQ locations. Earlier sector validation also found no Atlanta negative sector gap passing its uncertainty screen. Weighting should preserve that uncertainty. [Current benchmark findings](../expanded_approach/sector_validation/FINAL_RESULTS.md)

## 2. What does the evidence support, and what standardized framework should we use?

The evidence supports **program-specific, outcome-specific weights**, with explicit uncertainty. It does not support a fixed ordering such as “training always works” or “tax incentives always fail.”

- Bartik's 2018 review of 30 studies estimated that typical business incentives changed location/expansion/retention decisions for roughly **2–25%** of subsidized firms. This is a heterogeneous literature range, not an Atlanta success rate or a confidence interval. [Upjohn review](https://research.upjohn.org/up_workingpapers/289/)
- Slattery and Zidar find some direct employment gains around successful firm attraction, with limited evidence of broader economic growth. A funded project can matter without causing a substantial change in metro GDP, prices or population. [Journal of Economic Perspectives](https://www.aeaweb.org/articles?id=10.1257/jep.34.2.90)
- UK quasi-experimental investment-subsidy evidence finds employment effects concentrated in smaller firms. Those results cannot be assumed to apply to Fortune-company HQ decisions. [Criscuolo and colleagues](https://www.aeaweb.org/articles?id=10.1257/aer.20160034)
- Sector training has randomized evidence, but persistence varies. WorkAdvance's ten-year follow-up found a 32% earnings gain at one provider and no confirmatory year-ten effect at the other three. These are participant earnings findings, not estimates of metro occupational shares or HQ attraction. [MDRC, September 2025](https://www.mdrc.org/work/publications/effects-sector-focused-training-after-10-years)

City/program comparisons reinforce the need to separate measures:

| Place/program | Reach and reported result | What it supports for weighting |
| --- | --- | --- |
| Invest Atlanta | City/project tools for financing, property costs, relocation, training and district redevelopment. The agency reports 3,967 jobs created or retained and $1.7 billion capital investment in 2025. | Evidence of program activity and possible project mechanisms. Published totals do not supply the untreated comparison or application-cohort denominator needed for a causal success rate. |
| Austin | Business Expansion pays annually after compliance; separate place-based tools address commercial affordability. | Useful design and monitoring practices. Do not equate eligibility or performance-based payment with additional jobs caused by the program. |
| NYCIDA | FY2025 reports 99% of projects in good standing and field visits for 24%. Good standing means no Notice of Event of Default by fiscal-year end. | A concrete compliance measure with a narrow definition. It is not a 99% job-creation or causal success rate. |
| Tulsa Remote | A 2025 approved-versus-not-approved applicant analysis estimates 58–70% induced moves. | A more directly aligned population/mobility intervention, but observational and program-sponsored, concerning remote-worker households rather than corporate HQs. |

Sources: [Invest Atlanta totals](https://www.investatlanta.com/), [program tools](https://www.investatlanta.com/site-selectors/resources/bonds-loans-grants-incentives), [Austin program](https://www.austintexas.gov/economic-development/programs/business-expansion-program), [NYCIDA FY2025, PDF pages 68–69](https://edc.nyc/sites/default/files/2025-12/NYCIDA-September-29-2025-board-meeting-minutes-approved-at-november-meeting.pdf), [Tulsa evaluation](https://research.upjohn.org/up_technicalreports/50/).

The 2026 Atlanta TAD review recommends more measurable goals and better connections between project reporting and redevelopment outcomes. That supports improving the evidence base before assigning precise effectiveness probabilities. [Invest Atlanta's response](https://www.investatlanta.com/about-us/news-press/2026-tax-allocation-district-tad-audit-finds-significant-program-performance-progress-by-invest-atlanta-and-city-of-atlanta)

Evaluate every candidate program-to-factor link using the same eight questions:

1. **Authority:** Who can fund, authorize and deliver the intervention? Separate Invest Atlanta, City departments, state agencies and regional partners.
2. **Exact variable fit:** What changes first, and does that actually move the R1 measurement?
3. **Reach:** Which projects, firms, workers and geographic areas qualify, and how large are they relative to the model's denominator?
4. **Additionality:** How much would change beyond what would happen without support?
5. **Delivery:** Among mature eligible awards, what proportion is implemented, verified and sustained?
6. **Cost and capacity:** How much additional change is feasible per common public-cost budget?
7. **Timing:** When does the effect appear and persist relative to the planning horizon?
8. **Transferability and evidence quality:** Does the study concern comparable firms, functions, local conditions and outcomes? What design supports the estimate?

These are evidence fields, not eight interchangeable causal probabilities. The [scoring framework](SCORING_FRAMEWORK.md) gives consistent anchors, missing-evidence rules, formulas and extraction requirements. The [42-input assessment](PARAMETER_REVIEW.md) applies the framework now. None of the inputs receives a fabricated numerical causal weight.

## 3. Should all parameters be weighted, should dimension reduction come first, and what happens afterward?

**Review all 42 inputs; do not assign all 42 independent actionability weights.**

- Keep regional scale, broad prices, earnings and other structural conditions as predictive controls where appropriate. Low actionability does not justify removing them from the forecasting model.
- Treat company revenue, global workforce, industry and ownership as company context or targeting/eligibility information. Changing a category label or a global-company characteristic is not an independent local incentive lever.
- Give the four derived interactions the feasibility of their underlying policy pathway. Changing computer-job intensity must also rebuild its technology interaction. Do not count the same intervention twice.
- Treat occupation, industry-share and business-dynamics variables as conditional research candidates. Their metro-scale first-stage effects still need to be established.
- Add direct policy measurements to a future project dataset where necessary: effective subsidized occupancy cost, verified training/placement outcomes, suitable site availability, permitting time, and net incentive cost. These are closer to actual program mechanisms than many current macro proxies.

**PCA is not necessary before the overlay and is not the recommended first step.** It finds directions of statistical variance, which can mix scale, costs and skills without corresponding to an intervention. Feasibility is easier to defend in the original units. Existing regularization already addresses predictive complexity; there are only 99 independent development metros for regional conditions, not 49,302 independent regional observations. [PCA documentation](https://scikit-learn.org/stable/modules/decomposition.html#pca)

Start instead with non-overlapping, interpretable source-variable groups and grouped held-out permutation diagnostics. Keep structural controls distinct from proposed levers. Correlated factors can mask or share importance; do not sum existing overlapping group and individual importance values. If a simpler predictive model is later desired, test representative-variable or within-domain PCA alternatives inside the existing nested validation, preserving the current benchmark. [Correlated-feature guidance](https://scikit-learn.org/stable/modules/permutation_importance.html)

Once defensible weights exist, publish the original predictive importance, feasible-change range, evidence grade and combined research-priority range side by side. Examine rankings under conservative and optimistic assumptions. A difficult-to-change condition can still rank highly if its stronger signal outweighs a much smaller feasible change. If rankings depend heavily on unsupported assumptions, report an unresolved ranking rather than a precise order.

Keep R1 probabilities and calibration intact. Multiplying fitted coefficients by feasibility weights would create a different, unvalidated probability model. Multiplying raw inputs before the existing StandardScaler would usually cancel the intended weight for positive constants. Neither operation is the recommended overlay. [Standardization definition](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html)

The next practical phase is evidence extraction, independent scoring, metro-scale effect translation, grouped-signal assessment and ranking sensitivity, as detailed in [the implementation plan](IMPLEMENTATION_PLAN.md). Final incentive selection should additionally compare public benefits, costs, distribution and credible attraction/retention effects.

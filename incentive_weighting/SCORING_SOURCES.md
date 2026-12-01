# Scoring sources and judgments

Version 2 · reviewed 30 November 2026. This is the concise provenance file for the feasibility indices. The sources supply program facts; **none publishes our percentage scores**. Every 0–3 rating is a documented analyst judgment mapped through the common rubric. Local causal effect sizes remain unestimated.

## Standard source set

| IDs | Primary source set | Common use |
| --- | --- | --- |
| S1 | [Invest Atlanta consolidated toolkit](https://www.investatlanta.com/site-selectors/resources/bonds-loans-grants-incentives) | Shared authority, mechanism, eligible activities and conditions for EOF/bonds and links to workforce/state tools |
| S2–S3 | Invest Atlanta's [TAD](https://www.investatlanta.com/developers/opportunities-incentives/tax-allocation-district-financing) and [technology-waiver](https://www.investatlanta.com/businesses/startups-creatives/new-and-emerging-technology-business-tax-waiver) rules | Boundary and recipient exceptions that the main toolkit cannot resolve |
| S4–S5 | TCSG [employer training services](https://www.tcsg.edu/worksource/worksource-georgia-services/services-for-employers-trainers/) and [Quick Start](https://www.tcsg.edu/quick-start/) | State/workforce delivery, worker conditions, hiring/training and reimbursement mechanisms |
| S6–S7 | DCA [state-OZ rules](https://dca.georgia.gov/financing-tools/incentives/state-opportunity-zones/business-information) and DOR [legacy HQ-credit notice](https://dor.georgia.gov/headquarters-tax-credit) | State ownership, job/address tests, scheduled credit and specific unavailable-program gate |
| S8–S9 | Invest Atlanta's [2025 technical awards](https://www.investatlanta.com/impact-insights/grant-fund-incentivizes-middle-wage-job-creation) and [2026 workforce awards](https://www.investatlanta.com/impact-insights/investing-in-quality-careers) | Shared provider award/capacity evidence; commitments are not verified additional jobs |
| S10 | [Georgia DOAA/GSU job-credit evaluation](https://www.audits.ga.gov/ReportSearch/download/28855) | Historical JTC implementation (PDF p.4) and additionality cautions; no assumption imported as a causal rate |
| M1 | [HM Treasury options-appraisal guidance](https://www.gov.uk/government/publications/green-book-supplementary-guidance-multi-criteria-decision-analysis/use-of-multi-criteria-decision-analysis-in-options-appraisal-of-economic-cases) | Criteria, scoring transparency, trade-offs and sensitivity; not validation of our chosen weights |

This intentionally uses **ten program/evaluation records from three official institutional families**, plus one methodological reference. The two award pages add specificity within the same City source family, rather than unrelated studies chosen to support each score. Full URLs, locators and limitations are in [scoring_sources.json](sources/scoring_sources.json).

## How facts become scores

- Shared [program profiles](config/program_profiles.json) establish delivery ownership, timetable, cost-rule availability and evidence limits. Factor-specific control caps come from the preserved 42-input assessment. A legal grant route does not mean direct control over metro employment.
- Metric fit is 0 for a different measurement; 1 for an indirect proxy; 2 for an explicit intermediate-to-factor equation; 3 for an exact operational project measure. A 2 still needs net effects and denominator data before causal estimation.
- Metro reach is conservative: no substantiated full-MSA employment movement receives 0; narrow eligible reach with unverified metro coverage receives 1. Complementary project measures can have a 2 at their own project scale and never enter HQ share calculations.
- Additionality is generally 1: a plausible conditional mechanism with an unresolved counterfactual. That is a judgment about the pathway's evidentiary position, not proof of positive impact. Delivery is generally 1 for rules/awards; historical JTC-family activity supports 2, with dated/variant transfer disclosed. Published schedules can support cost/timing 2; case-specific or partial costs receive 1.
- Low/high ordinal bounds stress judgment uncertainty; they are not estimated effect intervals. Equal weights are the default analyst convention, with four alternatives. No independent expert review, stakeholder swing-weight elicitation or agency certification is claimed.

The auditable calculation is in [800 dimension records](tables/scoring_dimension_audit.csv), including source IDs, low/base/high scores and a reason for each. [The 100-pathway register](tables/pathway_feasibility_scores.csv) retains failed gates and all alternatives. The qualitative scores are not “accurate success rates”; their accuracy claim is limited to faithfully representing reviewed source facts and an explicit, reproducible scoring rule.

## Source cautions

The toolkit's Quick Start section overlaps retraining-credit terms, so TCSG governs training interpretation. DCA has older carryforward wording; the index does not price delayed credit utilization. The waiver page has old-looking application prose, retained as a delivery/eligibility condition. Program availability does not certify a project, open grant round or funding commitment. The preserved government PDF was inspected in the prior review; current online text was rechecked for implementation context. Award counts and general administrative activity do not earn causal-effect credit.

M1 explicitly distinguishes full MCDA from simple scoring and weighting. This project is a **transparent prioritization heuristic**, not a Green Book-compliant appraisal or validated preference utility. Some readiness criteria overlap; weight sensitivity is shown rather than assuming independence. No numerical score repairs weak predictive evidence or establishes an intervention's HQ response.

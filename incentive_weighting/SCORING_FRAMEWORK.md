# Standardized framework for evaluating feasibility weights

This is a proposed research protocol, not an existing validated scoring instrument. Its evidence requirements follow incentive-evaluation literature and public appraisal practice. The planning horizon, budget conventions, ordinal anchors and screening thresholds below are analyst choices that should be frozen before seeing a preferred ranking. Evidence does not uniquely determine those value judgments. [OECD/JRC composite-indicator guidance](https://www.oecd.org/en/publications/handbook-on-constructing-composite-indicators-methodology-and-user-guide_9789264043466-en.html)

## 1. Define what a weight refers to

The unit is **program × measured factor × business function/eligible population × geography × budget × horizon**. A variable does not have one universal feasibility weight. Property financing, workforce training and a relocation payment may reach different populations and affect different measures of the same broad concept.

Use two policy scopes:

- **Primary:** Invest Atlanta/City tools and an eligible project address within the relevant City/program boundary.
- **Partner scenario:** City plus explicitly named state or regional partners, with their eligibility, budget and delivery responsibilities recorded separately. Georgia Quick Start is a state training resource, not a City-controlled training effect. [TCSG](https://www.tcsg.edu/quick-start/)

Proposed comparison conventions are a five-year planning horizon and $1 million of present-value public cost in constant 2026 dollars, with three- and ten-year horizons and larger actual program budgets as sensitivity cases. A 3% real discount rate, varied to 0% and 5%, is an illustrative convention, not a Georgia requirement or a finding of this review. Record grants, tax expenditure, administration and relevant partner costs. Bond principal and private capital investment are not equivalent to public subsidy cost. Respect minimum project sizes and capacity constraints; do not linearly scale an indivisible project to fit $1 million.

The 2025 HQ benchmark is a historical comparator. Current program rules support forward planning. A retrospective incentive-effect study would need rules, offers and conditions as they existed before the historical company decision.

## 2. Apply mechanism and eligibility gates first

For each link, document:

1. A named authorized intervention and a funding/partner route.
2. A relevant eligible firm, worker or project and address, with the intended HQ/function definition.
3. A causal chain from intervention to an observable first-stage result and then to the exact model measurement.
4. A budget, feasible dose, delivery timetable and measurable counterfactual outcome.

An ineligible project receives an **eligibility-gate value of zero for that program**, not a claim that all public policy is ineffective. A variable without an identified mechanism remains a context variable or research question. Missing evidence is **unknown**, not zero effectiveness. A cohort outside the City may be eligible for state assistance while remaining outside a City-specific tool.

Distinguish `program → factor` from `factor → HQ outcome`. Strong evidence for the first arrow alone cannot make R1's associational second arrow causal. Also consider direct paths such as `tax relief → project location` that bypass most current R1 macro variables. A low macro-variable score must not automatically reject a useful program with another mechanism.

## 3. Extract eight dimensions consistently

| Dimension | 0 | 1 | 2 | 3 | Required record |
| --- | --- | --- | --- | --- | --- |
| Authority/control | No identified current delivery route to the factor | Indirect influence or uncommitted partner | Authorized route can affect a linked project-level input | Agency directly sets the measured factor or corresponding operational input | Statute/program rule, owner, budget source |
| Exact-metric proximity | Different outcome or no demonstrated link | Plausible multi-step proxy | Relevant measured intermediate with an explicit translation | Exact factor measured at required scale | Outcome definition, transformation, aggregation equation |
| Reach | Ineligible target | Narrow/unknown uptake and scale | Eligible pool measured, partial delivery reach | Verified coverage at relevant target scale | Eligible numerator/denominator, site boundaries, take-up |
| Delivery | Not deliverable in stated scenario | Description or immature/unverified cohort | Verified mature-cohort implementation with gaps | Independently checked implementation and persistence | All awarded/terminated projects, maturity dates, verification |
| Budget/capacity | Infeasible dose or no financing route | Cost/throughput unknown | Credible budget and capacity estimates | Observed comparable marginal cost and capacity | PV public cost, units, constraints, displacement |
| Time/persistence | Effect outside horizon | Uncertain timing or quick fade | Effect measured within horizon | Timing and persistence observed across relevant follow-ups | Start, implementation, 12/36/60-month outcomes |
| Additionality | Credible evidence of no additional change for this link | Gross outcomes, self-report or weak comparison | Credible controlled evidence with material assumptions | Strong causal design with successful diagnostics | Counterfactual, design, effect, interval, spillovers |
| Transferability | Material population/outcome mismatch | Major setting, size or function differences | Comparable population and mechanism with remaining gaps | Local/comparable replicated evidence | Firm size, sector, function, geography, study funding |

Use **U** for unknown rather than forcing a numerical 0. In particular, absence of a causal study is U, not a finding of no effect. These ordinal scores organize review and disagreements. Do not divide their average by three and call it a probability of success. A program description can establish authority; it cannot earn a strong additionality score. Forecasted impacts do not become verified delivery outcomes.

The 42-input preliminary assessment currently scores only authority/control of the factor and exact-metric proximity, where the reviewed evidence can support an explicit analyst judgment. Legal authority to offer a grant does not mean direct control over metro GDP. Other dimensions require a specified program/project cohort, so they remain unestimated. The assessment's low/conditional tiers are research triage, not final ranking weights.

## 4. Record evidence strength and alignment separately

| Design grade | Meaning |
| --- | --- |
| A | Credible experimental or quasi-experimental estimate, with identification and robustness checks evaluated |
| B | Controlled observational estimate with important residual assumptions |
| C | Verified or agency-reported descriptive outcomes/compliance, without an adequate counterfactual |
| D | Rules, program descriptions, forecasts, testimonials or mechanism arguments |
| U | No usable evidence found for this particular link |

Record an independent alignment assessment: exact local factor; exact factor in a comparable setting; measurable intermediate needing translation; or different outcome/population. For example, an A-grade participant earnings experiment can still have weak alignment with metro bachelor's-degree share or Fortune HQ presence. A small-firm manufacturing result cannot silently supply a large-company HQ effect. Document sponsorship and conflicts; sponsorship does not automatically invalidate a study, but its assumptions and independence need review.

The admission rule for a **numerical first-stage weight** is: a specified eligible intervention; a measurable effect with units and interval; a credible cost/dose estimate; a defensible aggregation to the model's geography; and transparent treatment of remaining assumptions. A numerical estimate based mainly on expert bounds is allowed only as an explicitly labeled scenario, not an empirically established base case. No current input is certified as satisfying all these requirements by this review alone.

## 5. Estimate the feasible change in the actual factor

For policy p, variable j and horizon h, estimate:

`Delta_x[j,p,h] = E[x_j at h under p] − E[x_j at h under the relevant counterfactual]`.

Translate the effect into the feature's exact units and then into standardized units:

`F[j,p,h] = abs(transform_j(x_j + Delta_x) − transform_j(x_j)) / reference_SD_j`.

For logged features, apply the log difference, not a raw-dollar or raw-job difference. Use a recorded development-metro reference distribution for regional variables, with one row per metro. For a future refitted pipeline, all fitted transforms/reference scales must use training data only. National-relative wages require a scenario for both numerator and national denominator. Shares and rates require numerator and denominator effects, not a fixed share multiplier.

`F` is the size of the attainable move over the specified budget/horizon, measured in standard deviations. It is **not inherently bounded by one**, a success probability or an HQ effect. Keep its low/base/high estimates and signed direction. A normalized 0–100 display is optional and should never hide the original units or uncertainty. Any normalization must be restricted to mutually comparable, non-overlapping units.

Permutation importance supplies no beneficial direction. Before recommending an intervention, separately establish whether its feasible direction is consistent with the intended outcome and public benefits. A large attainable move in an adverse direction does not qualify as a promising policy. Where direction is unidentified, the combined score can prioritize investigation of a mechanism only. It cannot prioritize the intervention itself.

If the effect is conditional on receiving/completing the program, aggregate using eligible reach, take-up, delivery and persistence. If it is an intention-to-treat population effect that already includes these stages, do not multiply those penalties again. Likewise, an estimated net causal effect may already include deadweight/displacement corrections. Record what is included to avoid double discounts. Public appraisal guidance distinguishes additionality, displacement, substitution and leakage. [Green Book 2026](https://www.gov.uk/government/publications/the-green-book--2/the-green-book-2026)

Examples of required translations:

- **Employment level/growth:** additional sustained private jobs in the whole MSA, accounting for within-MSA relocation and displacement. Moving a job from a suburb into Atlanta can benefit the City while leaving MSA employment unchanged.
- **Bachelor's share:** additional residents aged 25+ with a bachelor's degree divided by the appropriate changing population. A non-degree certificate is not a bachelor's degree. Migration affects the denominator too.
- **Occupational intensity:** additional occupied jobs in the occupation and total employment. Training completions alone do not establish net additional occupied jobs.
- **Establishments per thousand jobs:** `(E + Delta_E)/(J + Delta_J) × 1000 − E/J × 1000`. Count employer establishments consistently with the source, not businesses merely consulted or licensed.
- **Industry/management share:** additional employment in the relevant NAICS industry and its CBP employment denominator. Management-company employment is a different concept from the management occupation.
- **Housing/access:** additional accessible housing or transport improvements need an estimated effect on the ACS residential rent/commuting measure. Office rent relief is not that translation.

## 6. Combine with predictive signal for investigation only

Keep raw predictive diagnostics visible. A proposed research index is:

`S[j,p,h] = max(0, I_j) × F[j,p,h]`,

where `I_j` is comparable held-out permutation importance, using the same metric and validation population. An optional conservative screen substitutes `max(0, lower_interval_j)` for the central importance. An interval spanning zero means uncertain R1 support, not evidence that a policy has no value. Retain negative raw importance in the audit table even if the displayed research index floors it at zero.

**This product is a declared decision heuristic.** Permutation degradation is based on a substantial distributional shuffle, not a derivative per standard deviation; multiplying by F does not linearize it into an expected benefit. Large/small changes, interactions and correlations can make rankings differ from genuine intervention response. Use it to select mechanisms for further research. A policy-impact estimate requires separate identification of relevant causal responses.

Compare non-overlapping source groups where dependence is strong. Do not add group and member importances or derived interactions to the same priority total. A bundled program can move several related variables; it needs a joint coherent scenario, not a sum of repeated representations of its benefits. Do not assign a group's importance to one convenient member or average incompatible feasible changes into a group weight. Where only a group signal is reliable and member-level movement is unresolved, retain a qualitative domain lead or compare explicit joint scenarios; a scalar ranking is not yet supported.

Illustration only, with entirely hypothetical values:

| Candidate | Predictive importance | Attainable standardized move | Investigation index |
| --- | ---: | ---: | ---: |
| Structural scale | 0.80 | 0.01 | 0.008 |
| Occupational pathway | 0.30 | 0.10 | 0.030 |

The second pathway outranks the first despite weaker prediction. Structural scale would need importance above 3.00 at the same attainable move to exceed 0.030. These values are not R1 results, estimated feasibility weights or expected HQ gains.

## 7. Review, uncertainty and updates

Use two independent reviewers for evidence extraction and ordinal judgments, initially blinded to the desired final ranking. Record disagreements and written resolutions; no extra user approval workflow is imposed by this protocol. Freeze assessment rules before combining with model importance. Agency staff can verify authority, cost and eligibility; they cannot substitute program enthusiasm for an estimated counterfactual.

Show conservative/base/optimistic scenarios and alternative horizons, policy scopes and aggregation assumptions. Jointly vary related assumptions rather than treating all ranges as independent. If distributions are defensible, report the proportion of sensitivity draws in which a pathway ranks in the top three; call it **ranking robustness under assumptions**, not a frequentist confidence level. If only bounds are known, use scenario grids or interval dominance without inventing a probability distribution.

Maintain separate columns for predictive reliability, feasibility evidence, public-benefit distribution, fiscal cost and environmental/community effects. Preserve statutory eligibility and any chosen minimum standards as explicit constraints. A weighted predictive screen cannot by itself allocate a budget or measure the return to incentives.

# Quantitative scoring framework

Version 2 · 30 November 2026. This implements the approved quantitative qualitative-assessment approach. All scores are analyst indices informed by standardized official sources. Neither 50/100 nor 50% means a 50% success probability or a 50% change in the factor.

## Equations

For each of the 38 source factors j, I is the saved repeat-mean held-out count-MAE increase:

`P_j = 100 * max(I_j,0) / sum_k max(I_k,0)`

Raw negative values remain visible. Numerical dust <=1e-12 is treated as zero for positive shares. P sums to 100%, but is not additive variance explained or a causal contribution. Four interactions inherit their underlying source factors and receive no independent share. Domain diagnostics are context and are not mixed into this denominator.

For program p and factor j, s is a documented 0–3 criterion rating and a is a criterion weight summing to one:

`F_jp = 100 * G_jp * sum_d (a_d * s_jpd / 3)`

G is a specific availability, recipient, geography or exact-mechanism gate. The base has eight equal weights. The existing control/proximity register is retained as an input; program-specific overrides require an explicit measurement equation and reason. Full [anchors and weight scenarios](config/scoring_rubric.json) are part of the specification.

`F_j = max_p F_jp` over eligible fully assessed pathways in the declared scope.

`A_j = P_j * F_j / 100`

`W_j = 100 * A_j / sum_k A_k`

A and W are separate: A measures retained index points before normalization; W allocates relative priority within positive modeled products. Sum(A)=19.04/100 in the current base case even though W sums to 100%. Do not hide weak overall feasibility behind normalization. F itself need not sum to 100. If the denominator is zero, W and ranks are undefined. Unknown dimensions are not omitted; incomplete pathways cannot acquire a complete base index.

## Shared rubric

| Dimension | What the rating assesses |
| --- | --- |
| Authority | Control over the exact factor, rather than legal power to fund a project |
| Metric fit | Measurement mismatch (0), indirect proxy (1), translatable intermediate (2), exact operational measure (3) |
| Reach | Relevant recipient/project scale relative to the factor's denominator |
| Additionality | Strength of the program-to-factor mechanism and counterfactual support; 1 remains weak evidence |
| Delivery | Rules/awards versus mature program-specific implementation and verification |
| Cost/capacity | Partial case-specific costs versus a defined schedule and observed full marginal public cost |
| Timing/persistence | Plausible timetable, explicit schedule/maintenance and measured follow-up |
| Transferability | Relevance to the population, geography and exact measurement |

A gate can remove a mismatched pathway without declaring the whole program ineffective. Applicant address and agreement conditions remain visible. Existing award routes are not assumed to be open new grants. Cost is a common planning-readiness assessment, not a dollar-return calculation; bond principal and employer-free training are never treated as public cost.

## Evidence and score bounds

The [concise source file](SCORING_SOURCES.md) distinguishes source facts from analyst ratings. Shared profiles use the same official source family across programs. A local causal-effect estimate is not fabricated when a rule supports only a mechanism. Low/base/high criterion scores are judgment scenarios, not confidence intervals. Evidence confidence remains provisional and separate from percentages. Single-analyst scoring, equal criterion spacing and readiness-criterion overlap are limitations.

The highest-scoring route determines a factor's index; all tied programs remain listed. Reproducible program-ID tie-breaking selects only a display label. Program scores are never added. A program affecting several factors does not earn multiple independent budgets: W is a factor-direction index with correlated predictive information, not a program portfolio optimizer.

## Sensitivity and presentation

There are 240 declared cases: five criterion-weight vectors, three judgment bounds, eight predictive cases and two scopes. Report rank range, number of cases ranked, and fraction with unambiguous top-three status. These fractions are properties of the specified grid, not probabilities or statistical confidence. Factor effects and future location responses remain unidentified.

Deliverable 1 presents P with raw I and intervals. Deliverable 2 presents F, A, W, selected/tied pathways, source IDs, eligibility conditions, City-led alternative and rank stability. Two complementary project measures receive standalone feasibility scores but no predictive or combined share. These can be useful practical opportunities outside the HQ model.

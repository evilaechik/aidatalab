# Quantitative incentive direction framework

Version 2 · 30 November 2026. Start with [current results](DIRECTION_RECOMMENDATIONS.md), [equations and rubric](SCORING_FRAMEWORK.md), and [concise scoring sources](SCORING_SOURCES.md).

The HQ benchmark remains expanded R1 FULL_RAW. Version 2 converts its saved held-out factor importance into predictive shares and combines those shares with an evidence-informed qualitative feasibility index. Program sources supply facts; percentages are reproducible analyst judgments, not measured success rates, fractions of factors moved or causal effects.

Two current deliverables replace the former single recommendation table:

1. [What helps predict HQ presence](../findings/deliverables/deliverable_1_hq_predictive_strength.html) ([CSV](tables/factor_predictive_strength.csv)): 38 source factors with shares totaling 100%, plus four dependent-input inventory rows.
2. [Where practical incentive opportunities appear strongest](../findings/deliverables/deliverable_2_practical_incentive_priorities.html) ([CSV](tables/factor_practical_priorities.csv)): adjusted shares totaling 100%, program routes, feasibility bounds, evidence conditions, scope sensitivity and rank stability. Two complementary project measures have no borrowed predictive share.

The [100-pathway audit](tables/pathway_feasibility_scores.csv) and [800 dimension records](tables/scoring_dimension_audit.csv) document source IDs and reasons. Sources are standardized across Invest Atlanta, TCSG and state-credit agencies; [11 records](sources/scoring_sources.json) include one methodological reference. There are 240 declared sensitivity scenarios. All practical recommendations remain conditional.

Use `sh incentive_weighting/run.sh build` then `sh incentive_weighting/run.sh verify`. Saved diagnostics are reused; no new fitting or collection is needed. Detailed [file roles and commands](APPLICATION_README.md), [protocol](APPLICATION_PROTOCOL.md), [handoff](RESEARCH_HANDOFF.md) and [consolidated findings](../findings/results.md) describe the current approach.

The former empirical-effect-only implementation and previous findings are preserved in [the v1 archive](archive/2026-11-28_application_v1.zip), including a SHA-256 manifest. Older background research/registries remain evidence inputs, not current output counts. The historical research generator is retired to prevent overwriting current documentation. No old source hashes have been silently rebaselined.

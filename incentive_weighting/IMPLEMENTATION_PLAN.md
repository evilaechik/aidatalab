# Implemented version-2 workflow

30 November 2026. [Protocol](APPLICATION_PROTOCOL.md), [equations](SCORING_FRAMEWORK.md), [sources](SCORING_SOURCES.md), [results](DIRECTION_RECOMMENDATIONS.md).

1. Freeze the existing HQ benchmark and saved factor diagnostics; retain the full 42-input inventory.
2. Define the eight criterion scales, source families, program profiles, gates, eligible populations, five-year/$1m-PV convention and partner scenario before combining scores.
3. Build source-traceable scores for 100 candidate pathways. Publish 800 dimension records. Compute P, F, A and W, keeping four interactions dependent and two non-R1 project metrics outside the predictive denominator.
4. Evaluate the 240-case weight/judgment/predictive/scope grid; preserve ties, zero/negative signals, route coverage and the absolute combined-score total.
5. Export the two HTML/CSV deliverables, update findings/process.md and findings/results.md, and verify numerical identities, sources, links and preservation of analytical inputs.

Reproduce with `sh incentive_weighting/run.sh build` and `sh incentive_weighting/run.sh verify`. No diagnostic rerun, new model, coefficient weighting or PCA is required. The old research generator is retired. Future changes to score anchors, source judgments, gates or scopes must be versioned and followed by build/verify and narrative reconciliation.

Later work can add independent agency review, mature cohorts, actual costs, net additional effects and explicit budget optimization. Those are improvements to policy evidence, not claims that the current index estimates spending returns.

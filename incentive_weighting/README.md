# Evidence-based incentive feasibility weighting

Research completed 28 November 2026. This folder contains research and a proposed evaluation procedure. **No model was refitted, no benchmark probabilities or sector gaps were changed, and no final numerical feasibility weights were estimated.**

For continuation, read [RESEARCH_HANDOFF.md](RESEARCH_HANDOFF.md) and the [cross-study decision history](../RESEARCH_HANDOFF.md). They distinguish completed work, adopted direction, proposed assumptions and outstanding implementation. The older benchmark status consumed in this research is a frozen historical input, not the current project-wide handoff.

Start with the [three-part report](REPORT.md), which answers:

1. Can the framework be applied now, and how?
2. What do the literature, Invest Atlanta and other cities support, and how should each parameter be evaluated?
3. Should all parameters receive weights, is dimension reduction needed, and what would application look like?

The recommendation is to keep expanded R1 FULL_RAW intact and add a separate policy research screen. Predictive importance describes model reliance. Feasibility describes how much a specified program can plausibly change the **actual measured variable**, at a stated cost, horizon and geography. Neither alone estimates incentive effectiveness.

## Supporting files

| File | Contents |
| --- | --- |
| [RESEARCH_HANDOFF.md](RESEARCH_HANDOFF.md) | Chat context, reasons for decisions, evidence limitations and precise next-work status |
| [EVIDENCE_REVIEW.md](EVIDENCE_REVIEW.md) | Literature findings, city comparisons, reported success measures and their limits |
| [SCORING_FRAMEWORK.md](SCORING_FRAMEWORK.md) | Standardized evidence rubric, numerical-weight definition, uncertainty and worked example |
| [PARAMETER_REVIEW.md](PARAMETER_REVIEW.md) | Assessment of every one of R1's 42 raw inputs, including controls and derived interactions |
| [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) | Practical procedure after this research phase, including grouping and validation |
| [tables/parameter_assessment.csv](tables/parameter_assessment.csv) | Keyed 42-input assessment and evidence links, with numerical weights deliberately unestimated |
| [tables/program_inventory.csv](tables/program_inventory.csv) | Program authority, reach, eligibility, mechanisms and evidence limitations |
| [templates/evidence_extraction.csv](templates/evidence_extraction.csv) | Fields needed to extract comparable program effects |
| [templates/weight_estimation.csv](templates/weight_estimation.csv) | Fields needed to estimate program/parameter-specific numerical weights |
| [sources/source_registry.csv](sources/source_registry.csv) | Primary-source bibliography, findings, access limits and transfer cautions |
| [SOURCES.md](SOURCES.md) | Human-readable source index and review scope |
| [reports/research_checks.json](reports/research_checks.json) | Coverage, reference, source-preservation and research-only checks |

The lightweight preparation/check script uses only Python's standard library:

```sh
python3 incentive_weighting/scripts/prepare_and_check.py
```

It builds documentation tables from the curated assessments, joins existing held-out importance as context, and checks all 42 inputs against the frozen feature contract. It also recreates the headers-only templates; version/copy any future populated evidence before rerunning or revise the workflow deliberately. It does not download changing program data or estimate weights. Read the source-access notes before treating an annual report or program description as an evaluation.

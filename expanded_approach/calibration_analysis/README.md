# Calibration and validation follow-up

Completed November 28, 2026. Start with [FINAL_RESULTS.md](FINAL_RESULTS.md).
Preferred development reference remains **FULL_RAW**.

This folder contains the repeated validation, two feature removals and
training-only calibration comparisons requested after the expanded R1 run.
All upstream study data, models and reports remain unchanged.

| Location | Contents |
| --- | --- |
| [PROTOCOL.md](PROTOCOL.md) | Pre-fit populations, variants, calibration design and adoption rules |
| [METHODS.md](METHODS.md) | Reproduction, fitting and uncertainty details |
| [tables/](tables/) | Metro metadata, seven fixed partitions and final calibration-training OOF vectors |
| [config/](config/) | Feature definitions, code/input hashes and frozen recommendation |
| [reports/](reports/) | Wide compressed probabilities, losses, calibration diagnostics, comparisons and verification |
| [models/](models/) | Outer bundles and final full/ablated models with their trained calibrators |
| [scripts/](scripts/) | Small shared helpers, experiment runner, verifier and reporter |

No new public data collection, broader corporate footprint or incentive weighting
was performed. The outcome remains the fixed 498-company selected-HQ stock.

# Expanded R1 benchmarking

Completed November 28, 2026. Start with [FINAL_RESULTS.md](FINAL_RESULTS.md).
Expanded R1 reduces held-out count MAE from 3.564 to 2.879 on the same original
49 metros. Original Study 1 and Artem files remain unchanged.

## Contents

| Location | Purpose |
| --- | --- |
| [PROTOCOL.md](PROTOCOL.md) | Frozen pre-run scope and evaluation design |
| [PROCESS.md](PROCESS.md) | Data construction, fitting, diagnostics and reproduction |
| [SOURCES.md](SOURCES.md) | Official source routes, definitions and geography |
| [tables/](tables/) | 100 metro profiles, 498-company inputs, 49,800-row joined matrix, source slices, dictionary and 3,400-cell lineage |
| [reports/](reports/) | Original diagnostics, paired comparisons, predictions, rates, source audits and verification |
| [config/](config/) | Input/source hashes, diagnostic/training contracts and pre-Atlanta selection |
| [models/](models/) | Five original outer models; five expanded outer models and the expanded final model |
| [scripts/](scripts/) | Lean preparation, diagnostics, training, verification and reporting modules |
| raw_inputs/ | Cached official public downloads, ignored by Git; regenerate with preparation |

The corporate footprint and incentive-feasibility extensions are outside this run.
Company probabilities concern a fixed roster's reported HQ points; they are not
future relocation or incentive-acceptance probabilities.

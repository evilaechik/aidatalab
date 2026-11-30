"""Read-only benchmark access and local application I/O."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXPANDED = REPO/'expanded_approach'
CALIBRATION = EXPANDED/'calibration_analysis'
sys.path.insert(0, str(EXPANDED/'scripts'))
import common as benchmark
from diagnostics import losses_by_metro

read, sha = benchmark.read, benchmark.sha
ATL, FEATURES = benchmark.ATL, benchmark.SPEC['primary_predictors']
SEED = 20261128
REPEATS = ['provided', *[f'random_{i}' for i in range(1, 6)]]
PARTITIONS = [*REPEATS, 'region_block']


def save(name, rows, folder='reports'):
    path = ROOT/folder/(name+'.csv')
    path.parent.mkdir(parents=True, exist_ok=True)
    data = rows if isinstance(rows, pd.DataFrame) else pd.DataFrame(rows)
    data.to_csv(path, index=False)
    return data


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def interval(values):
    values = np.asarray(values, dtype=float)
    boot = values[np.random.default_rng(SEED).integers(len(values), size=(2000, len(values)))].mean(axis=1)
    return float(values.mean()), *np.quantile(boot, [.025, .975]).tolist()


def diagnostic_specs():
    register = read(ROOT/'tables/parameter_assessment.csv')
    sources = register[~register.feature.isin(benchmark.INTERACTIONS)]
    domains = []
    for i, (name, rows) in enumerate(sources.groupby('source_block', sort=True), 1):
        domains.append(dict(signal_id=f'G{i:02}', signal_type='domain', name=name,
                            entity='company' if name == 'Company context' else 'regional',
                            fields=rows.feature.tolist()))
    factors = [dict(signal_id=f, signal_type='factor', name=f,
                    entity='company' if f in benchmark.COMPANY else 'regional', fields=[f])
               for f in sources.feature]
    assert len(domains) == 10 and len(factors) == 38
    return domains+factors


def shuffle_seed(partition, fold, signal_index):
    return SEED + PARTITIONS.index(partition)*100000 + int(fold)*1000 + signal_index


def scenarios_comparable(frame):
    """Unknowns are not converted to zero or ranked below supported estimates."""
    keys = ['scope', 'comparison_budget', 'horizon_years', 'estimate_status']
    return frame.dropna(subset=['score_base']).groupby(keys, dropna=False)

"""Small shared helpers; the original studies are imported read-only."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
R1 = REPO / 'study_1/feature_refinement'
BASE = REPO / 'study_1/expanded_500'
sys.path.insert(0, str(REPO / 'study_1/scripts'))
import train_hq_2025 as core

ATL = '12060'
SEED = 20261128
SPEC = json.loads((R1 / 'config/company_hq_feature_spec.json').read_text())
PLAN = json.loads((R1 / 'config/training_plan.json').read_text())
REGIONAL = json.loads((R1 / 'config/feature_spec.json').read_text())['primary_predictors']
COMPANY = ['log_company_revenue', 'log_company_workforce', 'company_broad_industry', 'ownership_listing_type_2025']
INTERACTIONS = {
    'tech_x_computer_math_intensity': (['Technology'], 'soc_computer_math_jobs_per_1000'),
    'financials_x_finance_share': (['Financials'], 'cbp_finance_insurance_share_2023'),
    'health_care_x_health_share': (['Health Care'], 'cbp_health_social_share_2023'),
    'industrial_x_manufacturing_share': (['Aerospace & Defense', 'Chemicals', 'Industrials', 'Materials', 'Motor Vehicles & Parts'], 'cbp_manufacturing_share_2023'),
}


def read(path):
    return pd.read_csv(path, dtype={k: str for k in ['cbsa', 'company_id', 'msa', 'county_fips', 'area_fips', 'publisher_hq_cbsa']}, float_precision='round_trip', low_memory=False)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def save(name, data, folder='reports'):
    path = ROOT / folder / (name + '.csv')
    path.parent.mkdir(parents=True, exist_ok=True)
    frame = data if isinstance(data, pd.DataFrame) else pd.DataFrame(data)
    frame.to_csv(path, index=False)
    return frame


def interactions(frame):
    """Rebuild dependent fields after a join or permutation."""
    for name, (sectors, field) in INTERACTIONS.items():
        frame[name] = frame.company_broad_industry.isin(sectors).astype(int) * frame[field]
    return frame


def metrics(frame, probability):
    y = frame.reported_hq_presence.to_numpy()
    work = frame[['cbsa']].assign(observed=y, expected=probability)
    metro = work.groupby('cbsa', sort=True)[['observed', 'expected']].sum()
    jobs = frame.drop_duplicates('cbsa').set_index('cbsa').log_msa_private_employment.pipe(np.exp)
    errors = metro.observed - metro.expected
    result = core.count_metrics(metro.observed, metro.expected)
    result.update(rate_mae=float((errors.abs() / jobs.loc[metro.index] * 1e5).mean()),
                  **{k: float(v.mean()) for k, v in core.probability_losses(y, probability).items()})
    return result


def size_report(counts, macro):
    """The denominator is the original 2024 private-employment exposure."""
    jobs = macro.set_index('cbsa').log_msa_private_employment.pipe(np.exp)
    result = counts.copy()
    result['private_jobs_2024'] = result.cbsa.map(jobs)
    for field in ['observed', 'expected']:
        result[field + '_per_100k_jobs'] = result[field] / result.private_jobs_2024 * 1e5
    result['residual'] = result.observed - result.expected
    result['residual_per_100k_jobs'] = result.residual / result.private_jobs_2024 * 1e5
    result['size_band'] = pd.cut(result.private_jobs_2024, [0, 500000, 1500000, np.inf], labels=['under_500k', '500k_to_1_5m', 'over_1_5m']).astype(str)
    return result


def paired_interval(delta, seed=SEED):
    """Resample whole metros; retain fixed predictions, not row-level independence."""
    rng = np.random.default_rng(seed)
    values = np.asarray(delta, float)
    boot = values[rng.integers(len(values), size=(2000, len(values)))].mean(axis=1)
    return float(values.mean()), *np.quantile(boot, [.025, .975]).tolist()

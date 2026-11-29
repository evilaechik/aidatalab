"""Shared local paths and compact estimators; upstream helpers stay read-only."""
import copy
import hashlib
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import logit
from sklearn.base import clone
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
PARENT = ROOT.parent
REPO = PARENT.parent
sys.path.insert(0, str(PARENT/'scripts'))
import common as upstream

read, sha, core = upstream.read, upstream.sha, upstream.core
ATL, SEED, PLAN = upstream.ATL, 20261128, upstream.PLAN
FEATURES = copy.deepcopy(upstream.SPEC)
REMOVALS = {
    'FULL': [],
    'NO_RATES': ['bds_establishment_entry_rate_2023', 'bds_establishment_exit_rate_2023'],
    'NO_MANAGEMENT': ['cbp_management_employment_share_2023'],
}
REGIONS = {
    'Northeast': 'CT ME MA NH RI VT NJ NY PA'.split(),
    'Midwest': 'IN IL MI OH WI IA KS MN MO NE ND SD'.split(),
    'South': 'DE DC FL GA MD NC SC VA WV AL KY MS TN AR LA OK TX'.split(),
    'West': 'AZ CO ID MT NV NM UT WY AK CA HI OR WA'.split(),
}


def save(name, data, folder='reports'):
    path = ROOT/folder/(name+'.csv')
    path.parent.mkdir(parents=True, exist_ok=True)
    frame = data if isinstance(data, pd.DataFrame) else pd.DataFrame(data)
    frame.to_csv(path, index=False)
    return frame


def write_json(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def specification(family):
    spec = copy.deepcopy(FEATURES)
    spec['primary_predictors'] = [f for f in spec['primary_predictors'] if f not in REMOVALS[family]]
    return spec


def nested_fit(data, family, context, tuning, audits):
    """Cache fold-fitted matrices, retain selected inner OOF probabilities.

    Those predictions train the calibrators. No outer test row is present here.
    """
    data = data.reset_index(drop=True)
    spec = specification(family)
    fields, prep, candidates = core.model_parts('B_logistic', spec, PLAN)
    cache = []
    for fold in sorted(data.validation_fold.unique()):
        tr = np.flatnonzero(data.validation_fold.ne(fold))
        va = np.flatnonzero(data.validation_fold.eq(fold))
        transform = clone(prep)
        cache.append((tr, va, transform.fit_transform(data.iloc[tr][fields]), transform.transform(data.iloc[va][fields])))
        audits.append(dict(context=context, family=family, inner_fold=int(fold),
                           train_cbsa=';'.join(sorted(data.iloc[tr].cbsa.unique())),
                           validation_cbsa=';'.join(sorted(data.iloc[va].cbsa.unique()))))
    best = None
    for order, params in enumerate(candidates):
        p = np.empty(len(data))
        for tr, va, x_train, x_valid in cache:
            model = core.estimator('B_logistic', params, PLAN, data.iloc[tr].reported_hq_presence)
            model.fit(x_train, data.iloc[tr].reported_hq_presence)
            p[va] = model.predict_proba(x_valid)[:, 1]
        grouped = data[['cbsa', 'reported_hq_presence']].assign(p=p).groupby('cbsa')[['reported_hq_presence', 'p']].sum()
        scores = core.count_metrics(grouped.reported_hq_presence, grouped.p)
        tuning.append(dict(context=context, family=family, C=params['C'], candidate=order, **scores))
        key = (scores['mae'], scores['rmse'], order)
        if best is None or key < best[0]: best = (key, params, p.copy())
    fitted = Pipeline([('preprocess', clone(prep)), ('model', core.estimator('B_logistic', best[1], PLAN, data.reported_hq_presence))])
    fitted.fit(data[fields], data.reported_hq_presence)
    return dict(pipeline=fitted, features=fields, C=best[1]['C'], inner_probability=best[2],
                training_cbsa=sorted(data.cbsa.unique()), training_rows=len(data))


def calibration_x(probability, frame, mode):
    columns = [logit(np.clip(probability, 1e-12, 1-1e-12))]
    if mode == 'SIZE': columns.append(frame.log_msa_private_employment.to_numpy())
    return np.column_stack(columns)


def fit_calibrators(bundle, train):
    """Use natural prevalence and inner OOF scores from this outer training set."""
    calibrators = {}
    for mode in ['SIGMOID', 'SIZE']:
        model = make_pipeline(StandardScaler(), LogisticRegression(C=1e6, solver='lbfgs', max_iter=1500, tol=1e-8))
        model.fit(calibration_x(bundle['inner_probability'], train, mode), train.reported_hq_presence)
        calibrators[mode] = model
    return calibrators


def predictions(bundle, frame):
    raw = bundle['pipeline'].predict_proba(frame[bundle['features']])[:, 1]
    result = {'RAW': raw}
    for mode, model in bundle['calibrators'].items():
        result[mode] = model.predict_proba(calibration_x(raw, frame, mode))[:, 1]
    return result


def metro_losses(frame, probability):
    """Score first per metro; repeated company rows do not add economies."""
    y = frame.reported_hq_presence.to_numpy()
    work = frame[['cbsa']].assign(observed=y, expected=probability, **core.probability_losses(y, probability))
    out = work.groupby('cbsa').agg(observed=('observed', 'sum'), expected=('expected', 'sum'), log_loss=('log_loss', 'mean'), brier=('brier', 'mean'))
    meta = frame.drop_duplicates('cbsa').set_index('cbsa')
    out = out.join(meta[['cohort', 'region', 'size_band', 'log_msa_private_employment']])
    out['residual'] = out.observed-out.expected
    out['mae'] = out.residual.abs()
    out['squared_error'] = out.residual**2
    out['rate_mae'] = out.mae/np.exp(out.log_msa_private_employment)*1e5
    return out.reset_index()


def paired_interval(values):
    values = np.asarray(values, float)
    rng = np.random.default_rng(SEED)
    means = values[rng.integers(len(values), size=(2000, len(values)))].mean(axis=1)
    return float(values.mean()), *np.quantile(means, [.025, .975]).tolist()

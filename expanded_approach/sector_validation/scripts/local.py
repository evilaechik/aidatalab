"""Reuse the frozen modeling helpers; avoid shadowing upstream common.py."""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PARENT = ROOT.parent
CAL = PARENT/'calibration_analysis'
REPO = PARENT.parent
sys.path.insert(0, str(CAL/'scripts'))
import helpers as h

read, sha, ATL = h.read, h.sha, h.ATL
SECTOR = 'company_broad_industry'


def save(name, rows, folder='reports'):
    path = ROOT/folder/(name+'.csv')
    path.parent.mkdir(parents=True, exist_ok=True)
    frame = rows if isinstance(rows, pd.DataFrame) else pd.DataFrame(rows)
    frame.to_csv(path, index=False)
    return frame


def snapshot():
    """Hash every frozen input actually consumed, including upstream code."""
    paths = [PARENT/'tables/expanded_company_metro.csv',
             REPO/'study_1/expanded_500/tables/company_cohort_500.csv',
             REPO/'study_1/expanded_500/tables/company_identity_matches.csv',
             REPO/'study_1/expanded_500/tables/sec_source_checks.csv',
             REPO/'Artem/data/big_business_presence/raw_inputs/fortune_2025_ranking_page.html',
             CAL/'reports/oof_company_probabilities.csv.gz', CAL/'reports/outer_split_audit.csv',
             CAL/'tables/validation_metros.csv', CAL/'tables/fold_assignments.csv',
             CAL/'scripts/helpers.py', PARENT/'scripts/common.py',
             REPO/'study_1/scripts/train_hq_2025.py',
             REPO/'study_1/feature_refinement/config/company_hq_feature_spec.json',
             REPO/'study_1/feature_refinement/config/training_plan.json']
    paths += sorted((CAL/'models').glob('*.joblib'))
    result = pd.DataFrame([dict(path=str(p.relative_to(REPO)), sha256=sha(p)) for p in paths])
    target = ROOT/'config/source_snapshot.csv'
    if target.exists():
        old = read(target)
        assert result.equals(old), 'Frozen source changed since this study began'
    else:
        save('source_snapshot', result, 'config')
    return result

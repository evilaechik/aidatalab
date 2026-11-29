# Process, definitions and limits

## Inputs and preservation

The study reads the frozen 100-metro company matrix, the 500-company historical Fortune cohort, the calibration study's wide out-of-fold probabilities, 34 outer model bundles, final models and split audits. `config/source_snapshot.csv` hashes the inputs and inherited modeling code. The new root `RESEARCH_STATUS.md` is the current overview; earlier reports remain unchanged so their existing reproducibility checks remain valid.

The supervised roster has 498 firms. Lululemon and Autoliv remain excluded in every metro, rather than being interpreted as absent everywhere. Company IDs and five-digit CBSAs are text keys. Joins validate one-to-one or many-to-one cardinality. Sector identity comes from the retained 2025 ranking, joined by Fortune slug, not a contemporary company page or inferred industry name.

## Sector prediction errors

For each held-out metro, sector and partition, observed count is the sum of the binary selected-HQ labels and expected count is the sum of FULL_RAW company probabilities. Report count MAE, RMSE, probability log loss and Brier loss. The same company roster is available in every metro; all zero-count sectors are retained.

The sector employment baseline is:

`training HQ observations in sector / total private jobs in training metros × private jobs in test metro`.

Only that outer fold's training metros determine the numerator and denominator. The training-sector-mean baseline divides the same HQ observations by the number of training metros. A zero-count reference exposes how sparse sectors can achieve small MAE by always predicting absence; it is not a calibrated probability model. These simple sector baselines do not use firm characteristics.

The primary comparison uses the original 49 non-Atlanta metros. Additional 50-metro and all-99 tables are separate. The six fivefold partitions are reused exactly from calibration analysis. For each metro, average its loss across the six partitions, then resample the 49 whole metros 2,000 times using seed 20261128 for a paired MAE-difference interval. This does not turn six predictions of one metro into six independent economies. Predictions remain fixed during the bootstrap. Intervals are conditional diagnostics, do not capture all training or spatial dependence, and are unadjusted across 21 sectors. The four-region split is reported separately as a geographic stress test.

Sector MAEs do not add to aggregate MAE: positive and negative sector errors can cancel in the aggregate. R1 was selected for aggregate HQ count prediction, so its aggregate success does not establish uniform sector reliability.

## Atlanta gap and rank stability

Atlanta is a reserved assessment case. Final expected sector counts use the saved final FULL_RAW model. The 30 ordinary outer refits and four regional refits generate additional Atlanta expectations without Atlanta labels in training. The saved NO_RATES refits and final NO_RATES / NO_MANAGEMENT fits provide feature sensitivity. NO_MANAGEMENT is a stress case with worse validation accuracy, not an equally preferred model.

Residual is `observed − expected`. Report its negative-sign fraction and the range of expected counts. Rank sectors by residual within each refit and report the minimum/maximum rank and top-one/top-three frequency. Rankings and signs describe model sensitivity; they do not establish that a shortfall is economically unusual. A zero observed count automatically yields a negative residual whenever expected count is positive.

For an empirical error radius, take each original metro's largest absolute sector count error across the six partitions, then take the 95th percentile of those 49 maxima (NumPy/pandas default linear quantile). The Atlanta envelope is `max(0, final expected − radius)` through `final expected + radius`. This deliberately uses adverse repeat errors but has no guaranteed coverage. It is not a confidence interval, conformal interval, distribution of Atlanta's true expected count, or familywise significance test. Its applicability still depends on Atlanta resembling the validation metros.

The protocol's exploratory negative-gap gate requires sector support of at least ten HQ observations in five original metros, an upper paired MAE-difference interval below zero versus the employment baseline, negative residual in at least 90% of ordinary refits, and observed count below the lower error envelope. Regional signs are shown separately. No sector passes the last gate, so the no-shortfall-screen conclusion does not depend on choosing between the other thresholds. Positive Transportation specialization is descriptive, without an adopted positive-gap significance rule.

## HQ and classification review

All 500 broad sectors and detailed industries are checked against the archived ranking payload. The review population additionally identifies all 15 Atlanta observed firms, the ten highest expected Atlanta firm contributions, and special role/taxonomy cases. `tables/review_population.csv` distinguishes a source-taxonomy check from an independent dated HQ-role review. We reviewed 2025 SEC filings for all 15 Atlanta firms plus Block, QVC's parent, Kraft Heinz, Lululemon and Autoliv. This is a bounded review of 20 firms, not a complete re-verification of every physical HQ in the cohort or a formal influence-statistic audit of all 498 training cases.

The evidence ledger records historical role, filing date, URL, locator, paraphrased finding and treatment. SEC current-name/address JSON supplied candidate filing routes; the underlying 2025 documents establish historical identity and role. The QVC operating-subsidiary route illustrates why current-name matches alone are insufficient. Company-wide Fortune sectors remain separate from policy functions such as payments software, logistics or life-science tools.

## Isolated scenario refits

Each of four scenarios uses FULL's 42 raw inputs, the original provided outer folds, train-only preprocessing and the same inner three-candidate C grid. Retune inside each of the five outer training sets, then fit a final model on all 99 non-Atlanta metros. Twenty outer and four final fits are retained. No calibrators are added.

- Exclude Block's entire 100-metro candidate panel, giving 497 firms. Deleting only its positive label would incorrectly convert unknown physical HQ status into absence.
- Change QVC's one selected point from Denver CBSA 19740 to Philadelphia CBSA 37980, representing the office change effective 29 May 2025. This is a time-definition alternative, not a proven error in the publisher's earlier snapshot.
- Change GuideWell's broad sector from the ranking's Financials to Health Care as a functional-classification alternative. Rebuild the finance and health interactions after changing the category. The primary ranking assignment remains correct under its own taxonomy.
- Combine all three changes.

These supplied-split results assess sensitivity, not a new six-partition model-selection contest. Truth and candidate denominators change in the role scenarios, so small MAE changes are not pure algorithm improvements. Original models, merged data and classifications remain intact. The protocol amendment and archived GuideWell no-op record the correction of an initial mistaken source assumption before the substantive classification refit.

## Research interpretation

This cross-sectional outcome measures publisher-selected HQ locations in 2025. It does not identify actual attraction, retention, absence of broader business activity or response to incentives. An incentive-feasibility overlay can add evidence about practical influence over factors or projects, but does not repair a weak sector prediction or create a causal estimate. Keep benchmark predictions, uncertainty, policy-function mapping and feasibility evidence separately inspectable.

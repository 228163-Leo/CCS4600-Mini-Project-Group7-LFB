## 4.1 Data Diagnostics: Controlled Leakage Check and Anomaly Retention

All baseline runs and diagnostic checks used only the frozen 32,000-row training split and its five stratified folds (`cv_folds`). The 8,000-row hold-out test set stayed locked so final results remain unbiased.

Before fitting Chapter 6 models, we ran a controlled leakage check comparing Logistic Regression on clean Dispatch-Time features against a version adding `leak_demo_pump_minutes` (`PumpMinutesRounded`). Both scored essentially the same in five-fold CV: ROC-AUC was 0.8077 ± 0.0032 without leakage versus 0.8077 ± 0.0032 with it (Δ ROC-AUC = −0.00002; PR-AUC 0.6535 vs 0.6535). That flat gap arises because `PumpMinutesRounded` is floored at 60 minutes for 86.4% of incidents (34,559 of 40,000 rows) and records on-scene time rather than travel delay (r = 0.0059 with `SLA_Breach`). Because post-arrival fields are still unavailable at 999 dispatch, all remain excluded.

Anomaly checks confirmed that extreme delays reflect real incidents, not bad entries. For `attendance_time_sec` (median 310 s, Q1 = 242 s, Q3 = 394 s, IQR = 152 s), 1,132 training rows (3.54%) exceeded the 622 s Tukey fence, and all 1,132 breached 360 s. An `IsolationForest` (`contamination=0.01`, `random_state=0`) over rounded coordinates, hour, and station distance flagged 320 rows. Compared with the 31,680 inliers (mean 1.24 km, 328.3 s, 32.9% breach, 48.0% Outer London), flagged calls averaged 3.97 km and 466.1 s, with an 80.6% breach rate and 99.4% in Outer London. Keeping them preserves genuine peripheral delays.

## 4.2 Chapter 6 Models, Imbalance Handling, and Decision Rules

Table 4.1 compares the majority dummy baseline against four Chapter 6 models (`m1_ch6_metrics.csv`), with all imputation and cross-fitted `TargetEncoder` encoding inside scikit-learn pipelines. Because 33.4% of training calls breach 360 s, we report `MCC` (all four confusion-matrix cells) and Brier score (probability calibration for live risk alerts) alongside ROC-AUC, PR-AUC, F1, and Recall.

On Dispatch-Time features (20 columns), depth-6 Decision Tree (`ROC-AUC` 0.8093 ± 0.0022, `PR-AUC` 0.6556, `F1` 0.6573, `Recall` 0.7698, `MCC` 0.4585, `Brier` 0.1781) and balanced Logistic Regression (`ROC-AUC` 0.8077 ± 0.0032, `PR-AUC` 0.6535, `F1` 0.6537, `Recall` 0.7220, `MCC` 0.4592, `Brier` 0.1794) led the pack. Both outperformed `kNN` (`k=15`, `ROC-AUC` 0.7794, `Recall` 0.4804, `Brier` 0.1747), `GaussianNB` (`ROC-AUC` 0.7186, `Recall` 0.3883, `Brier` 0.2611), and the Dummy baseline (`ROC-AUC` 0.5000, `Recall` 0.0000, `Brier` 0.3341).

Dual reporting shows how much dispatch context matters. Dropping `is_cross_station` (Call-Time, 19 columns) cut `ROC-AUC` on every model: Decision Tree 0.8093 → 0.7009 (−0.1084), Logistic Regression 0.8077 → 0.7138 (−0.0939), `kNN` 0.7794 → 0.6603 (−0.1191), and `GaussianNB` 0.7186 → 0.6617 (−0.0569).

For class imbalance (`m1_leakage_smote.csv`), default Logistic Regression gave the best Brier score (0.1664) and precision (0.6639) but missed half of slow calls (`Recall` 0.4930, `F1` 0.5658, `MCC` 0.4017). Balanced class weights lifted Recall to 0.7220, F1 to 0.6537, and MCC to 0.4592 (`Brier` 0.1794, 1.68 s). `SMOTE` strictly inside `imblearn.pipeline.Pipeline` (fold-0 training balanced from 17,048/8,552 to 17,048/17,048; validation untouched) matched those gains (`Recall` 0.7225, `F1` 0.6531, `MCC` 0.4580, `ROC-AUC` 0.8071) at higher runtime (2.08 s).

A depth-3 tree on unscaled physical features (`m1_dt_rules.txt`; 5-fold CV `ROC-AUC` 0.7911, `Recall` 0.8225) yields three practical rules:

- **Outer London cross-station calls:** breach rates reach **80.8%** within 0.95 km of the busy home station (n = 850) and **71.9%** beyond 0.95 km (n = 3,246).
- **Long local runs:** even with `is_cross_station = 0`, distance over 2.13 km yields a **59.5%** breach rate (n = 2,365).
- **Close local runs:** home-station dispatches within 0.98 km breach only **8.2%** of the time (n = 9,539).

These baselines (`E0` Dummy and `E1` Logistic Regression / Decision Tree) pass directly to Section 4.3 for Chapter 7 tuning, feature selection, ensembles, and TreeSHAP on the same five folds.

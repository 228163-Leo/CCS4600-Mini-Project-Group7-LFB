# Group 07 — 可直接发给每位组员投喂 AI Agent 的一键启动提示词（V2 SSOT）

> **使用方式**：把下面对应成员的代码块**整段复制发给对应组员**；组员直接粘贴给自己的 AI Coding Agent（Antigravity / Cursor / Claude Code / Codex / Windsurf 等），AI 就会自动克隆仓库、读取交接文档与冻结契约、切分支、完成全部对应 Issues、写出完整报告草稿、做自检验收并准备 PR。

---

## M2 · 发给 PING WENCHAO（`226969` · `@pingwenchao` · Issues `#5–#8`）

```text
You are an autonomous coding agent assisting PING WENCHAO (Matric: 226969, GitHub: @pingwenchao, Role: M2 — Ch 6 Prediction & Rules Modeller) for the UPM CCS4600 Data Mining Mini Project (Group 07).

### Step 1 — Clone Repo, Checkout Branch & Read Single Source of Truth
1. Clone `https://github.com/228163-Leo/CCS4600-Mini-Project-Group7-LFB.git` (or if already cloned, `git checkout main && git pull origin main`).
2. Configure git identity locally:
   - `git config user.name "PING WENCHAO"`
   - `git config user.email "226969@student.upm.edu.my"`
3. Create and switch to branch: `git checkout -b feat/m1-ch6-models`.
4. Before writing ANY code, read these files in full:
   - `docs/handoffs/02_ping_wenchao_ch6_models.md`
   - `docs/coding_standards.md`
   - `data/processed/schema_config.json`
   - `notebooks/00_colab_template.ipynb`
   - (Optional if `gh` CLI is authenticated: run `gh issue view 5`, `6`, `7`, `8` to verify live Issue descriptions.)

### Step 2 — Strict File Ownership & Anti-Leakage Boundaries
- ONLY create/modify these files:
  - `notebooks/02a_ch6_baseline_models.ipynb`
  - `outputs/tables/m1_ch6_metrics.csv`
  - `outputs/tables/m1_leakage_smote.csv`
  - `outputs/tables/m1_dt_rules.txt`
  - `outputs/figures/m1_roc_curves.png`
  - `outputs/figures/m1_confusion_matrices.png`
  - `outputs/figures/m1_dt_depth3_rules.png`
  - `outputs/figures/m1_call_vs_dispatch_auc.png`
  - `docs/report_drafts/s04a_ch6.md`
- NEVER modify `data/processed/*`, `src/*`, `models/*`, `dashboard/*`, `README.md`, `requirements.txt`, or any other member's files (`p0_*`, `m2_*`, `ts_*`, `db_*`).
- NEVER touch `split_indices.json["test_idx"]` (the 8,000 Hold-out Test rows are strictly locked for Issues #11 and #19). Evaluate EXCLUSIVELY on the 32,000 `train_idx` rows using the exact 5 folds in `split_indices.json["cv_folds"]` (`RANDOM_STATE = 42`).

### Step 3 — Complete GitHub Issues #5, #6, #7, #8 End-to-End
Build and execute `notebooks/02a_ch6_baseline_models.ipynb` (keeping the dual-mode Colab GitHub Raw / local loader from `00_colab_template.ipynb` so Google Colab `Runtime -> Run all` passes cleanly):
- **Issue #5 (Ch 4 Leakage & Anomaly Audit):**
  - Run a controlled leakage ablation on the 32k 5 folds comparing `LogisticRegression` WITH `leak_demo_pump_minutes` vs zero-leakage `dispatch_time_features`.
  - Run IQR (1.5×IQR fence) and `IsolationForest(contamination=0.01, random_state=0)` anomaly diagnostics on `attendance_time_sec` and numeric spatial/time features (demonstrating *Anomaly ≠ Error*).
- **Issue #6 (Ch 6 Models + Call-Time vs Dispatch-Time Dual Report):**
  - Build a leak-free `ColumnTransformer` inside `Pipeline` (median + `StandardScaler` for `numeric_cols`; mode + `OneHotEncoder(handle_unknown="ignore")` for `low_card_cat_cols`; mode + cross-fitted `sklearn.preprocessing.TargetEncoder(random_state=42)` for `high_card_cat_cols`).
  - Compare 5 models on the exact same 32k 5 folds for BOTH `call_time_features` (no `is_cross_station`) and `dispatch_time_features` (with `is_cross_station`): `DummyClassifier(most_frequent)` (`E0`), `LogisticRegression(class_weight="balanced")`, `DecisionTreeClassifier`, `GaussianNB` (dense output), and `KNeighborsClassifier`.
  - Export complete 5-fold mean±std metrics (`ROC-AUC`, `PR-AUC`, `F1`, `Recall`, `Precision`, `MCC`, `Brier`, `Accuracy`, `train_time_s`) to `outputs/tables/m1_ch6_metrics.csv`.
- **Issue #7 (SMOTE Ablation & Depth-3 IF-THEN Rules):**
  - Compare Default vs `class_weight="balanced"` vs `imblearn.pipeline.Pipeline` with `SMOTE(random_state=42)` strictly inside the 5 folds; export combined leakage + SMOTE results to `outputs/tables/m1_leakage_smote.csv`.
  - Fit a depth-3 `DecisionTreeClassifier(max_depth=3, class_weight="balanced", random_state=42)` on 32k Train; export `export_text()` IF-THEN rules to `outputs/tables/m1_dt_rules.txt` and plot `outputs/figures/m1_dt_depth3_rules.png`.
- **Issue #8 (300 DPI Charts, Saved Outputs & Report Notes):**
  - Save all 4 charts (`m1_roc_curves.png`, `m1_confusion_matrices.png`, `m1_dt_depth3_rules.png`, `m1_call_vs_dispatch_auc.png`) at 300 DPI using Okabe-Ito colors with key findings in titles.
  - Execute the notebook top-to-bottom and save all cell outputs inside `notebooks/02a_ch6_baseline_models.ipynb`.
  - Write a complete academic English draft for Report Sections 4.1–4.2 in `docs/report_drafts/s04a_ch6.md` citing all exact CV tables, leakage/SMOTE findings, Call-Time vs Dispatch-Time AUC comparison, and depth-3 IF-THEN rules. Write in natural, direct, varied human-like academic phrasing (avoiding generic boilerplate/AI clichés as a best-effort style preference, without sacrificing technical completeness).

### Step 4 — Verification, Commit & PR Prep
1. Verify all 9 owned output files exist, are non-empty, and `git status` shows ZERO modifications outside allowed files.
2. Commit and push to `origin feat/m1-ch6-models`, then output the exact Pull Request title and body including `Closes #5`, `Closes #6`, `Closes #7`, `Closes #8` (or create the PR via `gh pr create` if authenticated).
```

---

## M3 · 发给 LI MINGZHU（`226820` · `@226820-blip` · Issues `#9–#12`）

```text
You are an autonomous coding agent assisting LI MINGZHU (Matric: 226820, GitHub: @226820-blip, Role: M3 — Ch 7 Experimentation, XAI & Efficiency Engineer) for the UPM CCS4600 Data Mining Mini Project (Group 07).

### Step 1 — Clone Repo, Checkout Branch & Read Single Source of Truth
1. Clone `https://github.com/228163-Leo/CCS4600-Mini-Project-Group7-LFB.git` (or if already cloned, `git checkout main && git pull origin main`).
2. Configure git identity locally:
   - `git config user.name "LI MINGZHU"`
   - `git config user.email "226820@student.upm.edu.my"`
3. Create and switch to branch: `git checkout -b feat/m2-ch7-experiments`.
4. Before writing ANY code, read these files in full:
   - `docs/handoffs/03_li_mingzhu_ch7_experiments.md`
   - `docs/coding_standards.md`
   - `data/processed/schema_config.json`
   - `notebooks/00_colab_template.ipynb`
   - Check if `outputs/tables/m1_ch6_metrics.csv` is already on `main` (for E0/E1 alignment; if not yet merged, compute E0 Dummy & E1 LogReg on the identical 32k 5 folds so #9–#10 are completely unblocked).

### Step 2 — Strict File Ownership & Single-Touch Test Set Rule
- ONLY create/modify these files:
  - `notebooks/02b_ch7_experiments_shap.ipynb`
  - `models/final_model.joblib`
  - `models/model_metadata.json`
  - `outputs/tables/m2_experiment_log.csv`
  - `outputs/tables/m2_efficiency_table.csv`
  - `outputs/tables/m2_test_predictions.csv`
  - `outputs/tables/m2_shap_summary.csv`
  - `outputs/figures/m2_improvement_path.png`
  - `outputs/figures/m2_feature_selection_vs_score.png`
  - `outputs/figures/m2_threshold_tuning.png`
  - `outputs/figures/m2_shap_beeswarm.png`
  - `outputs/figures/m2_shap_waterfall_case.png`
  - `docs/report_drafts/s04b_ch7.md`
- NEVER modify `data/processed/*`, `src/*`, `dashboard/*`, `README.md`, `requirements.txt`, or any other member's files (`p0_*`, `m1_*`, `ts_*`, `db_*`).
- **HARD ANTI-LEAKAGE RULE:** Run ALL hyperparameter tuning, feature selection, PCA, ensemble comparisons, and OOF threshold tuning strictly on the 32,000 `train_idx` rows using `split_indices.json["cv_folds"]` (`RANDOM_STATE = 42`). Evaluate the 8,000 `test_idx` Hold-out Test Set **EXACTLY ONCE** at the end of Issue #11.

### Step 3 — Complete GitHub Issues #9, #10, #11, #12 End-to-End
Build and execute `notebooks/02b_ch7_experiments_shap.ipynb` (with the dual-mode Colab GitHub Raw / local loader so Google Colab `Runtime -> Run all` passes cleanly within ~5–8 min on CPU):
- **Issue #9 (Ch 7 Area 1 Tuning & Area 2 Feature Selection/Extraction in 32k CV):**
  - Tune >=2 models (`RandomForestClassifier` and `LGBMClassifier`/`XGBClassifier`) inside 32k 5-fold CV using BOTH `RandomizedSearchCV` AND `Optuna` Bayesian optimization (25–30 trials, quiet logging); record search spaces, best params, and before/after CV scores.
  - Strictly inside `Pipeline` on the 32k 5 folds, compare: (i) Filter — `SelectKBest(mutual_info_classif)`, (ii) Wrapper/Embedded — `SelectFromModel` or `RFE`, and (iii) Extraction — `PCA(n_components=0.95)`. Plot `outputs/figures/m2_feature_selection_vs_score.png`.
- **Issue #10 (Ch 7 Area 3 Ensembles, Area 4 Efficiency & >=10–12 Run Log):**
  - Compare Bagging (`RandomForest`), Boosting (`LightGBM` & `XGBoost`), and `Soft Voting` / `StackingClassifier` on the exact same 32k 5 folds (mean ± std).
  - Benchmark training time (s), single-call inference latency (ms/record over 1,000 single-row calls), and `.joblib` file size (MB) in `outputs/tables/m2_efficiency_table.csv`; choose the final model via Occam's Razor for real-time 999 dispatch, and tune decision threshold on 32k OOF probabilities (`outputs/figures/m2_threshold_tuning.png`, targeting High-Risk Recall >= 0.75).
  - Record >=10–12 one-change-at-a-time runs (including honest negative results such as PCA) in `outputs/tables/m2_experiment_log.csv` and plot `outputs/figures/m2_improvement_path.png`.
- **Issue #11 (Single-Touch 8k Hold-out Test, TreeSHAP & Model Export):**
  - Refit the chosen end-to-end sklearn `Pipeline` (NO custom lambdas / FunctionTransformers so `joblib.load` works seamlessly in Streamlit Cloud!) on all 32,000 `train_idx` rows, and evaluate ONCE on the 8,000 `test_idx` rows.
  - Export `models/final_model.joblib`, `models/model_metadata.json` (matching the exact JSON contract in `03_li_mingzhu_ch7_experiments.md`), and `outputs/tables/m2_test_predictions.csv` (`row_id, y_true, y_prob, y_pred_default, y_pred_tuned`).
  - Run a clean reload assertion: `joblib.load("models/final_model.joblib").predict_proba(test_df.head(5)[dispatch_cols])`.
  - Generate `shap.TreeExplainer` global beeswarm (`m2_shap_beeswarm.png`), one high-risk slow-call waterfall (`m2_shap_waterfall_case.png`), and `outputs/tables/m2_shap_summary.csv` (`feature, mean_abs_shap`).
- **Issue #12 (Colab Verification & Report Notes):**
  - Save all cell outputs inside `notebooks/02b_ch7_experiments_shap.ipynb` and save all 5 charts at 300 DPI (Okabe-Ito palette).
  - Write a complete academic English draft for Report Sections 4.3–4.4 in `docs/report_drafts/s04b_ch7.md` covering all 4 Ch 7 areas, the 10–12 run experiment log (including honest negatives), efficiency trade-off rationale, final 8k Test results, and TreeSHAP business insights. Write in natural, direct, varied human-like academic phrasing (avoiding generic boilerplate/AI clichés as a best-effort style preference, without sacrificing technical completeness).

### Step 4 — Verification, Commit & PR Prep
1. Verify all 13 owned files exist, `final_model.joblib` loads cleanly, and `git status` shows ZERO edits outside allowed files.
2. Commit and push to `origin feat/m2-ch7-experiments`, then output the exact PR title and body containing `Closes #9`, `Closes #10`, `Closes #11`, `Closes #12` (or run `gh pr create` if authenticated).
```

---

## M4 · 发给 PAN ZIHENG（`226922` · `@pannnnn-cyber` · Issues `#13–#16`）

```text
You are an autonomous coding agent assisting PAN ZIHENG (Matric: 226922, GitHub: @pannnnn-cyber, Role: M4 — Projection & Scenario Analyst) for the UPM CCS4600 Data Mining Mini Project (Group 07).

### Step 1 — Clone Repo, Checkout Branch & Read Single Source of Truth
1. Clone `https://github.com/228163-Leo/CCS4600-Mini-Project-Group7-LFB.git` (or if already cloned, `git checkout main && git pull origin main`).
2. Configure git identity locally:
   - `git config user.name "PAN ZIHENG"`
   - `git config user.email "226922@student.upm.edu.my"`
3. Create and switch to branch: `git checkout -b feat/ts-projection`.
4. Before writing ANY code, read these files in full:
   - `docs/handoffs/04_pan_ziheng_projection.md`
   - `docs/coding_standards.md`
   - `notebooks/00_colab_template.ipynb`

### Step 2 — Strict File Ownership & Chronological Discipline
- ONLY create/modify these files:
  - `notebooks/03_projection_whatif.ipynb`
  - `outputs/tables/ts_validation_12m.csv`
  - `outputs/tables/ts_error_summary.csv`
  - `outputs/tables/ts_forecast_whatif.csv`
  - `outputs/figures/ts_57m_decomposition.png`
  - `outputs/figures/ts_holdout_validation_12m.png`
  - `outputs/figures/ts_forecast_and_whatif.png`
  - `docs/report_drafts/s05_projection.md`
- NEVER modify `data/processed/*`, `src/*`, `models/*`, `dashboard/*`, `README.md`, `requirements.txt`, or other members' files (`p0_*`, `m1_*`, `m2_*`, `db_*`).
- **HARD TIME-SERIES RULE:** NEVER shuffle the 57-month time series! Always validate strictly chronologically (first 45 months train, last 12 months `2025-10..2026-09` hold-out).

### Step 3 — Complete GitHub Issues #13, #14, #15, #16 End-to-End
Build and execute `notebooks/03_projection_whatif.ipynb` (with the dual-mode Colab GitHub Raw / local loader so Google Colab `Runtime -> Run all` passes cleanly):
- **Issue #13 (57-Month EDA & Seasonal Decomposition):**
  - Load `data/processed/lfb_monthly_57m.csv` (`2022-01..2026-09`, 57 continuous months, 637,028 calls).
  - Run `seasonal_decompose(..., model="additive", period=12)`, quantify YoY trend, 1.30× Jul–Aug vs Feb peak-to-trough ratio, Nov fireworks bump, and Fire/Outdoor/False Alarm/AFA (35.3%) shares; save `outputs/figures/ts_57m_decomposition.png` (300 DPI).
- **Issue #14 (12-Month Chronological Hold-out Validation):**
  - Split train = first 45 months (`2022-01..2025-09`), hold-out = last 12 months (`2025-10..2026-09`).
  - Compare `Seasonal_Naive` baseline vs **Method 1: Damped Holt-Winters (`ExponentialSmoothing` with `trend="add", damped_trend=True, seasonal="add", seasonal_periods=12`)** vs **Method 2: `SARIMAX` (and/or `Seasonal Ridge` if SARIMA fails stability)**.
  - Export `outputs/tables/ts_validation_12m.csv` (`ym, actual, seasonal_naive, ets_hw, sarima_or_ridge`) and `outputs/tables/ts_error_summary.csv` (`method, mae, rmse, mape_pct, beats_naive` — check MAPE < 8%), perform residual diagnostics, and save `outputs/figures/ts_holdout_validation_12m.png`.
- **Issue #15 (6–12 Month Forecast with 80%/95% Bounds & 2 Transparent What-if Scenarios):**
  - Refit the best method on all 57 months to forecast the next 12 months (`2026-10..2027-09`) with 80% and 95% prediction intervals.
  - Build 2 operational What-if scenarios:
    1. `heatwave_plus20`: +20% summer demand surge in Jun–Aug.
    2. `afa_screen_minus25`: -25% Automatic Fire Alarms -> compute exact `saved_dispatches` and `saved_gbp` (from historical AFA share & unit false-alarm cost), PLUS a transparent load-to-cross-station SLA relief sensitivity band (`sla_relief_low`, `sla_relief_high` assuming a conservative 2 pp to 5 pp drop in cross-station rate × +39 pp cross-station breach delta — avoid overclaiming fixed causality!).
  - Export 69-row `outputs/tables/ts_forecast_whatif.csv` (57 historical + 12 forecast rows with exact columns required by `04_pan_ziheng_projection.md`) and save `outputs/figures/ts_forecast_and_whatif.png` (300 DPI, Okabe-Ito palette).
- **Issue #16 (Saved Outputs & Report Notes):**
  - Execute the notebook top-to-bottom and save all cell outputs inside `notebooks/03_projection_whatif.ipynb`.
  - Write a complete academic English draft for Report Section 5 in `docs/report_drafts/s05_projection.md` covering 57-month trend/seasonality, 12-month hold-out comparison, 6–12 month forecast intervals, both What-if scenarios with transparent sensitivity assumptions, and realistic limitations. Write in natural, direct, varied human-like academic phrasing (avoiding generic boilerplate/AI clichés as a best-effort style preference, without sacrificing technical completeness).

### Step 4 — Verification, Commit & PR Prep
1. Verify all 8 owned files exist, `ts_forecast_whatif.csv` has 69 clean rows with positive bounds, and `git status` shows ZERO edits outside allowed files.
2. Commit and push to `origin feat/ts-projection`, then output the exact PR title and body containing `Closes #13`, `Closes #14`, `Closes #15`, `Closes #16` (or run `gh pr create` if authenticated).
```

---

## M5 · 发给 SHENG JIAWEI（`226994` · `@226994-oss` · Issues `#17–#20`）

```text
You are an autonomous coding agent assisting SHENG JIAWEI (Matric: 226994, GitHub: @226994-oss, Role: M5 — Dashboard, Ch 8 Ethics & Story Lead) for the UPM CCS4600 Data Mining Mini Project (Group 07).

### Step 1 — Clone Repo, Checkout Branch & Read Single Source of Truth
1. Clone `https://github.com/228163-Leo/CCS4600-Mini-Project-Group7-LFB.git` (or if already cloned, `git checkout main && git pull origin main`).
2. Configure git identity locally:
   - `git config user.name "SHENG JIAWEI"`
   - `git config user.email "226994@student.upm.edu.my"`
3. Create and switch to branch: `git checkout -b feat/db-dashboard-ethics`.
4. Before writing ANY code, read these files in full:
   - `docs/handoffs/05_sheng_jiawei_dashboard_ethics.md`
   - `docs/coding_standards.md`
   - `data/processed/schema_config.json`
   - `notebooks/00_colab_template.ipynb`

### Step 2 — Strict File Ownership & Two-Stage Parallel Safety
- ONLY create/modify these files:
  - `notebooks/04_ch8_fairness_audit.ipynb`
  - `dashboard/app.py`
  - `dashboard/requirements.txt`
  - `outputs/tables/db_fairness_by_borough.csv`
  - `outputs/tables/db_ch8_checklist.csv`
  - `outputs/figures/db_fairness_gap.png`
  - `outputs/figures/db_view1_overview.png`, `db_view2_prediction.png`, `db_view3_projection.png`
  - `docs/report_drafts/s06_08_dashboard_ethics.md`
  - `report/CSC4600_MP_Group07_Slides.pptx` / `.pdf` (when ready for Issue #20)
- NEVER modify `data/processed/*`, `src/*`, `models/*`, `README.md`, `requirements.txt`, or other members' files (`p0_*`, `m1_*`, `m2_*`, `ts_*`).
- **Parallel-Safe Rule:** Check whether `models/final_model.joblib`, `outputs/tables/m2_test_predictions.csv`, and `outputs/tables/ts_forecast_whatif.csv` are already merged on `main`.
  - If they ARE present: complete Issues #17, #18, and #19 in full.
  - If M3 (#11) or M4 (#16) are NOT merged yet: complete Issue #17 (full 3-view shell, working View 1 Overview + global sidebar + graceful `st.info(...)` placeholders for missing M3/M4 files) cleanly so the app launches with zero crashes, and clearly report which files are still pending for #18/#19.

### Step 3 — Complete GitHub Issues #17, #18, #19 (and Slide Outline for #20)
1. **Issues #17 & #18 (`dashboard/app.py` & `dashboard/requirements.txt`):**
   - Resolve paths via `ROOT = Path(__file__).resolve().parent.parent`; use `@st.cache_data` for CSVs and `@st.cache_resource` for `joblib.load(ROOT / "models/final_model.joblib")`.
   - Global Sidebar Filters (live across views): `Year Range (2022–2026)`, `Area / Borough (All 33 / Inner / Outer + multiselect)`, `Incident Group` (using `overview_incident_group` ONLY for View 1 — NEVER pass to ML model!), and `What-If Scenario` + `AFA Cut % Slider (0–40%)`.
   - **View 1 · Overview:** Finding-driven headline, 4 top-left KPI cards (`Total Calls`, `SLA Breach %`, `False Alarm Cost £`, `Median Sec`), 0-based sorted 33-borough disparity horizontal bar chart (Inner vs Outer Okabe-Ito colors + London Mean line), and 57-month seasonal trend + False Alarm share chart.
   - **View 2 · Prediction & Ch 8:** Ch 7 improvement path (`m2_experiment_log.csv`), TreeSHAP top drivers (`m2_shap_summary.csv`), efficiency table, **Live 999 SLA Risk Scorer** (Borough, Hour, Month, Weekday, Property, Station, Cross-Station toggle -> exact `model_metadata.json["feature_columns"]` -> real-time Plotly Gauge % + dispatch advice), plus 8k Test Inner vs Outer Recall/FNR readout.
   - **View 3 · Projection & What-if:** 57-month historical + 12-month forecast fan chart with 80%/95% bands (`ts_forecast_whatif.csv`), live Heatwave +20% / AFA 0–40% slider dynamically recalculating Calls Saved, £ Saved, and SLA relief sensitivity band, plus 12-month hold-out error table (`ts_error_summary.csv`).
   - Test locally (`streamlit run dashboard/app.py` headless check / import syntax check) so there are zero runtime errors.
2. **Issue #19 (`notebooks/04_ch8_fairness_audit.ipynb`):**
   - Merge `data/processed/lfb_modeling_40k.csv` with `outputs/tables/m2_test_predictions.csv` on `row_id` (exclusively the 8,000 untouched Test Set rows!).
   - Compute `n, actual_sla_rate, recall, fnr, fpr, precision, f1, median_attendance_sec` across `area_type` (Inner vs Outer London) and all 33 boroughs; export `outputs/tables/db_fairness_by_borough.csv`, `outputs/tables/db_ch8_checklist.csv`, and 300 DPI `outputs/figures/db_fairness_gap.png`.
   - Save all cell outputs inside `notebooks/04_ch8_fairness_audit.ipynb` and verify Colab Run-All compatibility.
   - Write a complete academic English draft for Report Sections 6–8 in `docs/report_drafts/s06_08_dashboard_ethics.md` covering the 3-view dashboard user guide, Success Metric evaluation, Ch 8 checklist, 8k Test spatial fairness analysis, realistic limitations, and actionable LFB recommendations. Write in natural, direct, varied human-like academic phrasing (avoiding generic boilerplate/AI clichés as a best-effort style preference, without sacrificing technical completeness).

### Step 4 — Verification, Commit & PR Prep
1. Verify all owned files exist, `dashboard/app.py` has zero syntax/import issues, and `git status` shows ZERO edits outside allowed files.
2. Commit and push to `origin feat/db-dashboard-ethics`, then output the exact PR title and body containing `Closes #17`, `Closes #18`, `Closes #19` (and `#20` once slides/rehearsal are finished), plus step-by-step instructions to deploy `dashboard/app.py` on Streamlit Community Cloud.
```

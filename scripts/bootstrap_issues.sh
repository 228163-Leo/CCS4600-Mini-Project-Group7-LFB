#!/usr/bin/env bash
# CCS4600 Mini Project (Group 07) — One-Click GitHub Labels, Milestones & 20 Issues Bootstrap
# Owner: M1 CHEN SHUAIPENG (228163, @228163-Leo)
# Usage:
#   1. Ensure `gh auth login` is completed and `main` is pushed to GitHub.
#   2. Run: bash scripts/bootstrap_issues.sh

set -euo pipefail

REPO="228163-Leo/CCS4600-Mini-Project-Group7-LFB"

echo "=== 1. Creating Labels on ${REPO} ==="
declare -a LABELS=(
  "setup:0E8A16:Repository setup and templates"
  "docs:0075CA:Documentation and Data Card"
  "data:1D76DB:Data engineering and contracts"
  "pipeline:5319E7:Zero-leakage preprocessing pipeline"
  "ch4:0052CC:Chapter 4 preparation and quality audit"
  "audit:FBCA04:Leakage and anomaly audit"
  "ch6:006B75:Chapter 6 classification models and rules"
  "modelling:008672:Predictive modelling"
  "rules:2E7D32:Decision tree IF-THEN rules"
  "ch7:D93F0B:Chapter 7 model improvement experiments"
  "tuning:E99695:Hyperparameter tuning (Random + Optuna)"
  "ensemble:B60205:Ensemble combinations and efficiency"
  "shap:C5DEF5:Model explainability (TreeSHAP)"
  "projection:006B75:Time-series projection and holdout validation"
  "eda:BFDADC:Exploratory data analysis"
  "what-if:1D6FA5:What-if scenario simulation"
  "dashboard:5319E7:Streamlit + Plotly 3-view dashboard"
  "ui:D4C5F9:Dashboard UI and filters"
  "deploy:0E8A16:Cloud deployment (Streamlit Cloud)"
  "ch8:7057FF:Chapter 8 responsible data mining"
  "fairness:C2E0C6:Per-group spatial equity audit"
  "report:0052CC:Final report drafting and assembly"
  "slides:F9D0C4:Presentation slides"
  "demo:FEF2C0:Live demo and rehearsal"
  "submit:B60205:Turnitin and PutraBLAST 6-file submission"
)

for entry in "${LABELS[@]}"; do
  IFS=":" read -r name color desc <<< "$entry"
  gh label create "$name" --repo "$REPO" --color "$color" --description "$desc" --force >/dev/null
done
echo "Labels synced."

echo "=== 2. Creating Milestones (No Hardcoded Dates) ==="
create_milestone() {
  local title="$1"
  local desc="$2"
  gh api "repos/${REPO}/milestones" -f title="$title" -f description="$desc" >/dev/null 2>&1 || true
}
create_milestone "M1: Proposal & Freeze" "Repo scaffold, official Data Card, zero-leakage preprocessing and frozen 80/20 contracts."
create_milestone "M2: Modelling & Projection" "Parallel Ch 6 models, Ch 7 experiments, 57-month projection and dashboard shell."
create_milestone "M3: Dashboard, Report & Final" "Final 8k test & SHAP, Cloud dashboard deploy, Ch 8 fairness, report, Turnitin and PutraBLAST zip."
echo "Milestones ready."

echo "=== 3. Creating 20 Strictly Ordered Issues (#1–#20) ==="

# --- M1: CHEN SHUAIPENG (@228163-Leo) — #1 to #4 ---
gh issue create --repo "$REPO" \
  --title "[#1] Init repo, .gitignore, coding standards & 00_colab_template.ipynb" \
  --assignee "228163-Leo" --milestone "M1: Proposal & Freeze" --label "setup,docs" \
  --body "Owner: CHEN SHUAIPENG (228163) · Handoff: docs/handoffs/01_chen_shuaipeng_lead_data.md
Deps: None
DoD:
- Standard V2 directory tree and file prefixes (p0_/m1_/m2_/ts_/db_) established.
- .gitignore blocks raw LFB CSV/XLSX (>150 MB), secrets, and large zips.
- 00_colab_template.ipynb supports GitHub Raw URL + local dual-mode loading."

gh issue create --repo "$REPO" \
  --title "[#2] Build Official Data Card, GDPR redaction & UPRN placeholder audit" \
  --assignee "228163-Leo" --milestone "M1: Proposal & Freeze" --label "data,ch4" \
  --body "Owner: CHEN SHUAIPENG (228163) · Handoff: docs/handoffs/01_chen_shuaipeng_lead_data.md
Deps: #1
DoD:
- Document all 39 official LFB fields and forbidden post-event leakage list in docs/data_card.md.
- Verify Dwelling 100% GDPR redaction and audit UPRN placeholder counts.
- Sync Group 07 Proposal V2 with lecturer-approved 5-member roster."

gh issue create --repo "$REPO" \
  --title "[#3] Implement zero-leakage src/preprocess.py & freeze 80/20 contracts" \
  --assignee "228163-Leo" --milestone "M1: Proposal & Freeze" --label "data,pipeline,ch4" \
  --body "Owner: CHEN SHUAIPENG (228163) · Handoff: docs/handoffs/01_chen_shuaipeng_lead_data.md
Deps: #2
DoD:
- src/preprocess.py and 01_eda_and_preprocessing.ipynb run top-to-bottom cleanly (Colab Run-All verified).
- Export data/processed/: lfb_modeling_40k.csv (<10 MB), lfb_monthly_57m.csv (2022-01..2026-09), split_indices.json (32k Train w/ 5-fold fold_id + 8k Test), schema_config.json.
- Include isolated leak_demo_pump_minutes (for #5 ONLY) and overview_incident_group (for #17 ONLY), both marked in forbidden_cols."

gh issue create --repo "$REPO" \
  --title "[#4] Integrate report (S1–3, APA, 5 photos), Colab QA, Turnitin & PutraBLAST 6-file zip" \
  --assignee "228163-Leo" --milestone "M3: Dashboard, Report & Final" --label "report,submit" \
  --body "Owner: CHEN SHUAIPENG (228163) · Handoff: docs/handoffs/01_chen_shuaipeng_lead_data.md
Deps: #8, #12, #16, #20
DoD:
- Final report <=12 pages (excl. appendices) with 5 passport-size photos on cover, APA references, meeting notes, task list and AI statement.
- Verify all notebooks (01, 02a, 02b, 03, 04) pass Google Colab Run-All cleanly.
- Turnitin Similarity <20% & AI writing <20%; PutraBLAST 6-file package named CCS4600_MP_Group07.*."

# --- M2: PING WENCHAO (@pingwenchao) — #5 to #8 ---
gh issue create --repo "$REPO" \
  --title "[#5] Run controlled leakage check & IQR/IsolationForest anomaly diagnostic" \
  --assignee "pingwenchao" --milestone "M2: Modelling & Projection" --label "ch4,audit" \
  --body "Owner: PING WENCHAO (226969) · Handoff: docs/handoffs/02_ping_wenchao_ch6_models.md
Deps: #3
DoD:
- Run controlled leaky (using isolated leak_demo_pump_minutes) vs zero-leakage comparison on 32k 5-fold CV.
- Run IQR & IsolationForest anomaly audit on attendance_time_sec / spatial coords (Anomaly != Error)."

gh issue create --repo "$REPO" \
  --title "[#6] Train Dummy + 4 Ch 6 models on 32k 5-fold CV (Call vs Dispatch)" \
  --assignee "pingwenchao" --milestone "M2: Modelling & Projection" --label "ch6,modelling" \
  --body "Owner: PING WENCHAO (226969) · Handoff: docs/handoffs/02_ping_wenchao_ch6_models.md
Deps: #3
DoD:
- Build leak-free ColumnTransformer (StandardScaler, OneHotEncoder, cross-fitted TargetEncoder inside Pipeline).
- Compare DummyClassifier + LogisticRegression, DecisionTree, GaussianNB, kNN on frozen 32k 5 folds (NEVER touch 8k test_idx).
- Transparently report Call-Time (no is_cross_station) vs Dispatch-Time (with is_cross_station) full metrics."

gh issue create --repo "$REPO" \
  --title "[#7] Compare Default vs class_weight vs Pipeline-inside SMOTE + depth-3 IF-THEN rules" \
  --assignee "pingwenchao" --milestone "M2: Modelling & Projection" --label "ch6,rules" \
  --body "Owner: PING WENCHAO (226969) · Handoff: docs/handoffs/02_ping_wenchao_ch6_models.md
Deps: #6
DoD:
- Compare Default vs class_weight='balanced' vs imblearn.pipeline.Pipeline SMOTE strictly inside 32k 5 folds.
- Export depth-3 DecisionTree export_text() IF-THEN rules (outputs/tables/m1_dt_rules.txt) and plot.
- Report complete metrics including ROC-AUC, PR-AUC, F1, Recall, Precision, MCC and Brier Score."

gh issue create --repo "$REPO" \
  --title "[#8] Export m1_ artifacts, verify Colab Run-All & draft Report Sections 4.1–4.2" \
  --assignee "pingwenchao" --milestone "M3: Dashboard, Report & Final" --label "report,ch6" \
  --body "Owner: PING WENCHAO (226969) · Handoff: docs/handoffs/02_ping_wenchao_ch6_models.md
Deps: #5, #7
DoD:
- Export outputs/tables/m1_ch6_metrics.csv, m1_leakage_smote.csv, m1_dt_rules.txt and 300 DPI figures m1_*.png.
- Verify notebooks/02a_ch6_baseline_models.ipynb passes Google Colab Run-All cleanly with outputs visible.
- Write original human-authored English draft docs/report_drafts/s04a_ch6.md (Turnitin <20%)."

# --- M3: LI MINGZHU (@226820-blip) — #9 to #12 ---
gh issue create --repo "$REPO" \
  --title "[#9] Ch 7 Tuning (Random + Optuna Bayesian) & Feature Selection/PCA in 32k CV" \
  --assignee "226820-blip" --milestone "M2: Modelling & Projection" --label "ch7,tuning" \
  --body "Owner: LI MINGZHU (226820) · Handoff: docs/handoffs/03_li_mingzhu_ch7_experiments.md
Deps: #3 (decoupled from #6 for parallel execution!)
DoD:
- Tune >=2 models per search method on frozen 32k 5 folds: RandomizedSearchCV (RandomForest + LightGBM) AND Optuna Bayesian search (LightGBM + XGBoost) (NEVER touch 8k test_idx).
- Inside Pipeline compare Filter (mutual_info_classif), Wrapper/Embedded (RFE/SelectFromModel) and Extraction (PCA); plot feature count vs CV score."

gh issue create --repo "$REPO" \
  --title "[#10] Ch 7 Ensembles (RF/LGBM/XGB/Stacking), Efficiency & >=10-run Exp Log" \
  --assignee "226820-blip" --milestone "M2: Modelling & Projection" --label "ch7,ensemble" \
  --body "Owner: LI MINGZHU (226820) · Handoff: docs/handoffs/03_li_mingzhu_ch7_experiments.md
Deps: #6, #9
DoD:
- Compare Bagging (RF), Boosting (LightGBM & XGBoost) and Soft Voting/Stacking on identical 32k 5 folds.
- Benchmark train time (s), single-call latency (ms/record) and .joblib size (MB); apply Occam's Razor + OOF threshold tuning.
- Export >=10–12 run m2_experiment_log.csv (aligned to #6 E0/E1 baseline, including honest negatives like PCA) & improvement path chart."

gh issue create --repo "$REPO" \
  --title "[#11] Final 8k Hold-out Test (once!), TreeSHAP XAI & export final_model.joblib" \
  --assignee "226820-blip" --milestone "M3: Dashboard, Report & Final" --label "ch7,shap" \
  --body "Owner: LI MINGZHU (226820) · Handoff: docs/handoffs/03_li_mingzhu_ch7_experiments.md
Deps: #10
DoD:
- Retrain selected end-to-end Pipeline on full 32k Train and evaluate ONCE on frozen 8k Test Set.
- Export models/final_model.joblib (no custom lambdas), models/model_metadata.json, outputs/tables/m2_test_predictions.csv & m2_shap_summary.csv.
- Generate global TreeSHAP beeswarm and single slow-call waterfall plot (300 DPI)."

gh issue create --repo "$REPO" \
  --title "[#12] Verify Colab Run-All reproducibility & draft Report Sections 4.3–4.4" \
  --assignee "226820-blip" --milestone "M3: Dashboard, Report & Final" --label "report,ch7" \
  --body "Owner: LI MINGZHU (226820) · Handoff: docs/handoffs/03_li_mingzhu_ch7_experiments.md
Deps: #11
DoD:
- Verify notebooks/02b_ch7_experiments_shap.ipynb passes Google Colab Run-All cleanly with all outputs visible.
- Write original human-authored English draft docs/report_drafts/s04b_ch7.md (Turnitin <20%)."

# --- M4: PAN ZIHENG (@pannnnn-cyber) — #13 to #16 ---
gh issue create --repo "$REPO" \
  --title "[#13] 57-month time-series EDA: trend, 1.30x seasonality & incident breakdown" \
  --assignee "pannnnn-cyber" --milestone "M2: Modelling & Projection" --label "projection,eda" \
  --body "Owner: PAN ZIHENG (226922) · Handoff: docs/handoffs/04_pan_ziheng_projection.md
Deps: #3
DoD:
- Load frozen data/processed/lfb_monthly_57m.csv (2022-01..2026-09, 637,028 calls).
- Perform additive seasonal decomposition (period=12), verify Jul-Aug 1.30x peak, Nov bump, Feb trough and Fire/FA/AFA subseries."

gh issue create --repo "$REPO" \
  --title "[#14] Compare Damped Holt-Winters vs SARIMA/Ridge on 12-mo hold-out" \
  --assignee "pannnnn-cyber" --milestone "M2: Modelling & Projection" --label "projection" \
  --body "Owner: PAN ZIHENG (226922) · Handoff: docs/handoffs/04_pan_ziheng_projection.md
Deps: #13
DoD:
- Strict chronological split: first 45 months train, last 12 months (2025-10..2026-09) hold-out (NEVER shuffle).
- Compare Seasonal Naive vs Damped Holt-Winters (ETS) vs SARIMA/Seasonal Ridge (MAE, RMSE, MAPE <8%) + residual diagnostics."

gh issue create --repo "$REPO" \
  --title "[#15] 6–12 mo forecast (80%/95% bounds) & 2 What-if scenarios w/ sensitivity" \
  --assignee "pannnnn-cyber" --milestone "M2: Modelling & Projection" --label "projection,what-if" \
  --body "Owner: PAN ZIHENG (226922) · Handoff: docs/handoffs/04_pan_ziheng_projection.md
Deps: #14
DoD:
- Refit on all 57 months to project next 6–12 months with 80% and 95% uncertainty bounds.
- Model 2 operational scenarios: (1) Summer Heatwave (+20% Jul-Aug surge); (2) AFA Screening (-25% AFA calls -> freed dispatches, £ saved + transparent load-to-cross-station SLA relief sensitivity band)."

gh issue create --repo "$REPO" \
  --title "[#16] Export ts_ CSVs, verify Colab Run-All & draft Report Section 5" \
  --assignee "pannnnn-cyber" --milestone "M3: Dashboard, Report & Final" --label "report,projection" \
  --body "Owner: PAN ZIHENG (226922) · Handoff: docs/handoffs/04_pan_ziheng_projection.md
Deps: #15
DoD:
- Export outputs/tables/ts_validation_12m.csv, ts_forecast_whatif.csv and 300 DPI figures ts_*.png.
- Verify notebooks/03_projection_whatif.ipynb passes Google Colab Run-All cleanly with outputs visible.
- Write original human-authored English draft docs/report_drafts/s05_projection.md (Turnitin <20%)."

# --- M5: SHENG JIAWEI (@226994-oss) — #17 to #20 ---
gh issue create --repo "$REPO" \
  --title "[#17] Build 3-view Streamlit + Plotly dashboard shell w/ sidebar & @st.cache_resource" \
  --assignee "226994-oss" --milestone "M2: Modelling & Projection" --label "dashboard,ui" \
  --body "Owner: SHENG JIAWEI (226994) · Handoff: docs/handoffs/05_sheng_jiawei_dashboard_ethics.md
Deps: #3
DoD:
- Build 3-view dashboard/app.py using global sidebar filters (Year, Inner/Outer/Borough, overview_incident_group, What-if/AFA slider).
- Complete View 1 Overview (33-borough 0-based SLA disparity, £87M false alarm KPI, 57-mo seasonal trend) with @st.cache_data & @st.cache_resource."

gh issue create --repo "$REPO" \
  --title "[#18] Integrate live 999 SLA Risk Gauge, Ch 7/SHAP & What-if slider; deploy Cloud" \
  --assignee "226994-oss" --milestone "M3: Dashboard, Report & Final" --label "dashboard,deploy" \
  --body "Owner: SHENG JIAWEI (226994) · Handoff: docs/handoffs/05_sheng_jiawei_dashboard_ethics.md
Deps: #11, #16, #17
DoD:
- Wire models/final_model.joblib into View 2 Live 999 SLA Risk Gauge + Improvement Path + TreeSHAP + Ch 8 fairness readout.
- Wire ts_forecast_whatif.csv into View 3 Fan Chart + Heatwave/AFA 0–40% slider + Impact Cards.
- Deploy to Streamlit Community Cloud, verify live URL, and capture 3 view screenshots (db_view1..3.png)."

gh issue create --repo "$REPO" \
  --title "[#19] Run Ch 8 Responsible Data Mining checklist & 8k Test 33-borough equity audit" \
  --assignee "226994-oss" --milestone "M3: Dashboard, Report & Final" --label "ch8,fairness" \
  --body "Owner: SHENG JIAWEI (226994) · Handoff: docs/handoffs/05_sheng_jiawei_dashboard_ethics.md
Deps: #11
DoD:
- Run notebooks/04_ch8_fairness_audit.ipynb on untouched 8k Test Set (m2_test_predictions.csv): Inner vs Outer & 33-borough Recall, FNR, FPR, Precision, F1.
- Export outputs/tables/db_fairness_by_borough.csv, db_ch8_checklist.csv & db_fairness_gap.png; verify Colab Run-All.
- Write original human-authored English draft docs/report_drafts/s06_08_dashboard_ethics.md (Turnitin <20%)."

gh issue create --repo "$REPO" \
  --title "[#20] Build 10–12 final slides & lead 5-member 10-min rehearsal + Q&A prep" \
  --assignee "226994-oss" --milestone "M3: Dashboard, Report & Final" --label "slides,demo" \
  --body "Owner: SHENG JIAWEI (226994) · Handoff: docs/handoffs/05_sheng_jiawei_dashboard_ethics.md
Deps: #18, #19
DoD:
- Complete report/CCS4600_MP_Group07_Slides.pptx/.pdf (10–12 slides) with coherent stakeholder data story.
- Run >=1 timed 10-min full-team rehearsal (2.0 min/member) with backup dashboard screenshots & Q&A prep."

echo "=== Done! All 20 Issues (#1–#20) created on ${REPO}. ==="

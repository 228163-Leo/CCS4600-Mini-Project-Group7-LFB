#!/usr/bin/env python3
"""
CCS4600 Mini Project (Group 07) — Zero-Dependency Python GitHub Issues Bootstrapper
Owner: M1 CHEN SHUAIPENG (228163, @228163-Leo)

Requires ONLY Python 3 standard library (no Homebrew, no `gh` CLI, no pip packages).
Automatically reuses your existing macOS GitHub git credentials if available,
or prompts once for a GitHub Personal Access Token (PAT with `repo` scope).

Usage:
    python3 scripts/bootstrap_issues.py
"""

from __future__ import annotations

import getpass
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

REPO = "228163-Leo/CCS4600-Mini-Project-Group7-LFB"
API_BASE = f"https://api.github.com/repos/{REPO}"

LABELS = [
    ("setup", "0E8A16", "Repository setup and templates"),
    ("docs", "0075CA", "Documentation and Data Card"),
    ("data", "1D76DB", "Data engineering and contracts"),
    ("pipeline", "5319E7", "Zero-leakage preprocessing pipeline"),
    ("ch4", "0052CC", "Chapter 4 preparation and quality audit"),
    ("audit", "FBCA04", "Leakage and anomaly audit"),
    ("ch6", "006B75", "Chapter 6 classification models and rules"),
    ("modelling", "008672", "Predictive modelling"),
    ("rules", "2E7D32", "Decision tree IF-THEN rules"),
    ("ch7", "D93F0B", "Chapter 7 model improvement experiments"),
    ("tuning", "E99695", "Hyperparameter tuning (Random + Optuna)"),
    ("ensemble", "B60205", "Ensemble combinations and efficiency"),
    ("shap", "C5DEF5", "Model explainability (TreeSHAP)"),
    ("projection", "006B75", "Time-series projection and holdout validation"),
    ("eda", "BFDADC", "Exploratory data analysis"),
    ("what-if", "1D6FA5", "What-if scenario simulation"),
    ("dashboard", "5319E7", "Streamlit + Plotly 3-view dashboard"),
    ("ui", "D4C5F9", "Dashboard UI and filters"),
    ("deploy", "0E8A16", "Cloud deployment (Streamlit Cloud)"),
    ("ch8", "7057FF", "Chapter 8 responsible data mining"),
    ("fairness", "C2E0C6", "Per-group spatial equity audit"),
    ("report", "0052CC", "Final report drafting and assembly"),
    ("slides", "F9D0C4", "Presentation slides"),
    ("demo", "FEF2C0", "Live demo and rehearsal"),
    ("submit", "B60205", "Turnitin and PutraBLAST 6-file submission"),
]

MILESTONES = [
    ("M1: Proposal & Freeze", "Repo scaffold, official Data Card, zero-leakage preprocessing and frozen 80/20 contracts."),
    ("M2: Modelling & Projection", "Parallel Ch 6 models, Ch 7 experiments, 57-month projection and dashboard shell."),
    ("M3: Dashboard, Report & Final", "Final 8k test & SHAP, Cloud dashboard deploy, Ch 8 fairness, report, Turnitin and PutraBLAST zip."),
]

ISSUES = [
    # --- M1: CHEN SHUAIPENG (@228163-Leo) #1–#4 ---
    {
        "title": "[#1] Init repo, .gitignore, coding standards & 00_colab_template.ipynb",
        "assignee": "228163-Leo",
        "milestone": "M1: Proposal & Freeze",
        "labels": ["setup", "docs"],
        "body": "Owner: CHEN SHUAIPENG (228163) · Handoff: docs/handoffs/01_chen_shuaipeng_lead_data.md\nDeps: None\nDoD:\n- Standard V2 directory tree and file prefixes (p0_/m1_/m2_/ts_/db_) established.\n- .gitignore blocks raw LFB CSV/XLSX (>150 MB), secrets, and large zips.\n- 00_colab_template.ipynb supports GitHub Raw URL + local dual-mode loading.",
    },
    {
        "title": "[#2] Build Official Data Card, GDPR redaction & UPRN placeholder audit",
        "assignee": "228163-Leo",
        "milestone": "M1: Proposal & Freeze",
        "labels": ["data", "ch4"],
        "body": "Owner: CHEN SHUAIPENG (228163) · Handoff: docs/handoffs/01_chen_shuaipeng_lead_data.md\nDeps: #1\nDoD:\n- Document all 39 official LFB fields and forbidden post-event leakage list in docs/data_card.md.\n- Verify Dwelling 100% GDPR redaction and audit UPRN placeholder counts.\n- Sync Group 07 Proposal V2 with lecturer-approved 5-member roster.",
    },
    {
        "title": "[#3] Implement zero-leakage src/preprocess.py & freeze 80/20 contracts",
        "assignee": "228163-Leo",
        "milestone": "M1: Proposal & Freeze",
        "labels": ["data", "pipeline", "ch4"],
        "body": "Owner: CHEN SHUAIPENG (228163) · Handoff: docs/handoffs/01_chen_shuaipeng_lead_data.md\nDeps: #2\nDoD:\n- src/preprocess.py and 01_eda_and_preprocessing.ipynb run top-to-bottom cleanly (Colab Run-All verified).\n- Export data/processed/: lfb_modeling_40k.csv (<10 MB), lfb_monthly_57m.csv (2022-01..2026-09), split_indices.json (32k Train w/ 5-fold fold_id + 8k Test), schema_config.json.\n- Include isolated leak_demo_pump_minutes (for #5 ONLY) and overview_incident_group (for #17 ONLY), both marked in forbidden_cols.",
    },
    {
        "title": "[#4] Integrate report (S1–3, APA, 5 photos), Colab QA, Turnitin & PutraBLAST 6-file zip",
        "assignee": "228163-Leo",
        "milestone": "M3: Dashboard, Report & Final",
        "labels": ["report", "submit"],
        "body": "Owner: CHEN SHUAIPENG (228163) · Handoff: docs/handoffs/01_chen_shuaipeng_lead_data.md\nDeps: #8, #12, #16, #20\nDoD:\n- Final report <=12 pages (excl. appendices) with 5 passport-size photos on cover, APA references, meeting notes, task list and AI statement.\n- Verify all notebooks (01, 02a, 02b, 03, 04) pass Google Colab Run-All cleanly.\n- PutraBLAST 6-file package named CCS4600_MP_Group07.*.",
    },
    # --- M2: PING WENCHAO (@pingwenchao) #5–#8 ---
    {
        "title": "[#5] Run controlled leakage check & IQR/IsolationForest anomaly diagnostic",
        "assignee": "pingwenchao",
        "milestone": "M2: Modelling & Projection",
        "labels": ["ch4", "audit"],
        "body": "Owner: PING WENCHAO (226969) · Handoff: docs/handoffs/02_ping_wenchao_ch6_models.md\nDeps: #3\nDoD:\n- Run controlled leaky (using isolated leak_demo_pump_minutes) vs zero-leakage comparison on 32k 5-fold CV.\n- Run IQR & IsolationForest anomaly audit on attendance_time_sec / spatial coords (Anomaly != Error).",
    },
    {
        "title": "[#6] Train Dummy + 4 Ch 6 models on 32k 5-fold CV (Call vs Dispatch)",
        "assignee": "pingwenchao",
        "milestone": "M2: Modelling & Projection",
        "labels": ["ch6", "modelling"],
        "body": "Owner: PING WENCHAO (226969) · Handoff: docs/handoffs/02_ping_wenchao_ch6_models.md\nDeps: #3\nDoD:\n- Build leak-free ColumnTransformer (StandardScaler, OneHotEncoder, cross-fitted TargetEncoder inside Pipeline).\n- Compare DummyClassifier + LogisticRegression, DecisionTree, GaussianNB, kNN on frozen 32k 5 folds (NEVER touch 8k test_idx).\n- Transparently report Call-Time (no is_cross_station) vs Dispatch-Time (with is_cross_station) full metrics.",
    },
    {
        "title": "[#7] Compare Default vs class_weight vs Pipeline-inside SMOTE + depth-3 IF-THEN rules",
        "assignee": "pingwenchao",
        "milestone": "M2: Modelling & Projection",
        "labels": ["ch6", "rules"],
        "body": "Owner: PING WENCHAO (226969) · Handoff: docs/handoffs/02_ping_wenchao_ch6_models.md\nDeps: #6\nDoD:\n- Compare Default vs class_weight='balanced' vs imblearn.pipeline.Pipeline SMOTE strictly inside 32k 5 folds.\n- Export depth-3 DecisionTree export_text() IF-THEN rules (outputs/tables/m1_dt_rules.txt) and plot.\n- Report complete metrics including ROC-AUC, PR-AUC, F1, Recall, Precision, MCC and Brier Score.",
    },
    {
        "title": "[#8] Export m1_ artifacts, verify Colab Run-All & draft Report Sections 4.1–4.2",
        "assignee": "pingwenchao",
        "milestone": "M3: Dashboard, Report & Final",
        "labels": ["report", "ch6"],
        "body": "Owner: PING WENCHAO (226969) · Handoff: docs/handoffs/02_ping_wenchao_ch6_models.md\nDeps: #5, #7\nDoD:\n- Export outputs/tables/m1_ch6_metrics.csv, m1_leakage_smote.csv, m1_dt_rules.txt and 300 DPI figures m1_*.png.\n- Verify notebooks/02a_ch6_baseline_models.ipynb passes Google Colab Run-All cleanly with outputs visible.\n- Write complete English draft docs/report_drafts/s04a_ch6.md.",
    },
    # --- M3: LI MINGZHU (@226820-blip) #9–#12 ---
    {
        "title": "[#9] Ch 7 Tuning (Random + Optuna Bayesian) & Feature Selection/PCA in 32k CV",
        "assignee": "226820-blip",
        "milestone": "M2: Modelling & Projection",
        "labels": ["ch7", "tuning"],
        "body": "Owner: LI MINGZHU (226820) · Handoff: docs/handoffs/03_li_mingzhu_ch7_experiments.md\nDeps: #3 (decoupled from #6 for parallel execution!)\nDoD:\n- Tune >=2 models per search method on frozen 32k 5 folds: RandomizedSearchCV (RandomForest + LightGBM) AND Optuna Bayesian search (LightGBM + XGBoost) (NEVER touch 8k test_idx).\n- Inside Pipeline compare Filter (mutual_info_classif), Wrapper/Embedded (RFE/SelectFromModel) and Extraction (PCA); plot feature count vs CV score.",
    },
    {
        "title": "[#10] Ch 7 Ensembles (RF/LGBM/XGB/Stacking), Efficiency & >=10-run Exp Log",
        "assignee": "226820-blip",
        "milestone": "M2: Modelling & Projection",
        "labels": ["ch7", "ensemble"],
        "body": "Owner: LI MINGZHU (226820) · Handoff: docs/handoffs/03_li_mingzhu_ch7_experiments.md\nDeps: #6, #9\nDoD:\n- Compare Bagging (RF), Boosting (LightGBM & XGBoost) and Soft Voting/Stacking on identical 32k 5 folds.\n- Benchmark train time (s), single-call latency (ms/record) and .joblib size (MB); apply Occam's Razor + OOF threshold tuning.\n- Export >=10–12 run m2_experiment_log.csv (aligned to #6 E0/E1 baseline, including honest negatives like PCA) & improvement path chart.",
    },
    {
        "title": "[#11] Final 8k Hold-out Test (once!), TreeSHAP XAI & export final_model.joblib",
        "assignee": "226820-blip",
        "milestone": "M3: Dashboard, Report & Final",
        "labels": ["ch7", "shap"],
        "body": "Owner: LI MINGZHU (226820) · Handoff: docs/handoffs/03_li_mingzhu_ch7_experiments.md\nDeps: #10\nDoD:\n- Retrain selected end-to-end Pipeline on full 32k Train and evaluate ONCE on frozen 8k Test Set.\n- Export models/final_model.joblib (no custom lambdas), models/model_metadata.json, outputs/tables/m2_test_predictions.csv & m2_shap_summary.csv.\n- Generate global TreeSHAP beeswarm and single slow-call waterfall plot (300 DPI).",
    },
    {
        "title": "[#12] Verify Colab Run-All reproducibility & draft Report Sections 4.3–4.4",
        "assignee": "226820-blip",
        "milestone": "M3: Dashboard, Report & Final",
        "labels": ["report", "ch7"],
        "body": "Owner: LI MINGZHU (226820) · Handoff: docs/handoffs/03_li_mingzhu_ch7_experiments.md\nDeps: #11\nDoD:\n- Verify notebooks/02b_ch7_experiments_shap.ipynb passes Google Colab Run-All cleanly with all outputs visible.\n- Write complete English draft docs/report_drafts/s04b_ch7.md.",
    },
    # --- M4: PAN ZIHENG (@pannnnn-cyber) #13–#16 ---
    {
        "title": "[#13] 57-month time-series EDA: trend, 1.30x seasonality & incident breakdown",
        "assignee": "pannnnn-cyber",
        "milestone": "M2: Modelling & Projection",
        "labels": ["projection", "eda"],
        "body": "Owner: PAN ZIHENG (226922) · Handoff: docs/handoffs/04_pan_ziheng_projection.md\nDeps: #3\nDoD:\n- Load frozen data/processed/lfb_monthly_57m.csv (2022-01..2026-09, 637,028 calls).\n- Perform additive seasonal decomposition (period=12), verify Jul-Aug 1.30x peak, Nov bump, Feb trough and Fire/FA/AFA subseries.",
    },
    {
        "title": "[#14] Compare Damped Holt-Winters vs SARIMA/Ridge on 12-mo hold-out",
        "assignee": "pannnnn-cyber",
        "milestone": "M2: Modelling & Projection",
        "labels": ["projection"],
        "body": "Owner: PAN ZIHENG (226922) · Handoff: docs/handoffs/04_pan_ziheng_projection.md\nDeps: #13\nDoD:\n- Strict chronological split: first 45 months train, last 12 months (2025-10..2026-09) hold-out (NEVER shuffle).\n- Compare Seasonal Naive vs Damped Holt-Winters (ETS) vs SARIMA/Seasonal Ridge (MAE, RMSE, MAPE <8%) + residual diagnostics.",
    },
    {
        "title": "[#15] 6–12 mo forecast (80%/95% bounds) & 2 What-if scenarios w/ sensitivity",
        "assignee": "pannnnn-cyber",
        "milestone": "M2: Modelling & Projection",
        "labels": ["projection", "what-if"],
        "body": "Owner: PAN ZIHENG (226922) · Handoff: docs/handoffs/04_pan_ziheng_projection.md\nDeps: #14\nDoD:\n- Refit on all 57 months to project next 6–12 months with 80% and 95% uncertainty bounds.\n- Model 2 operational scenarios: (1) Summer Heatwave (+20% Jul-Aug surge); (2) AFA Screening (-25% AFA calls -> freed dispatches, £ saved + transparent load-to-cross-station SLA relief sensitivity band).",
    },
    {
        "title": "[#16] Export ts_ CSVs, verify Colab Run-All & draft Report Section 5",
        "assignee": "pannnnn-cyber",
        "milestone": "M3: Dashboard, Report & Final",
        "labels": ["report", "projection"],
        "body": "Owner: PAN ZIHENG (226922) · Handoff: docs/handoffs/04_pan_ziheng_projection.md\nDeps: #15\nDoD:\n- Export outputs/tables/ts_validation_12m.csv, ts_forecast_whatif.csv and 300 DPI figures ts_*.png.\n- Verify notebooks/03_projection_whatif.ipynb passes Google Colab Run-All cleanly with outputs visible.\n- Write complete English draft docs/report_drafts/s05_projection.md.",
    },
    # --- M5: SHENG JIAWEI (@226994-oss) #17–#20 ---
    {
        "title": "[#17] Build 3-view Streamlit + Plotly dashboard shell w/ sidebar & @st.cache_resource",
        "assignee": "226994-oss",
        "milestone": "M2: Modelling & Projection",
        "labels": ["dashboard", "ui"],
        "body": "Owner: SHENG JIAWEI (226994) · Handoff: docs/handoffs/05_sheng_jiawei_dashboard_ethics.md\nDeps: #3\nDoD:\n- Build 3-view dashboard/app.py using global sidebar filters (Year, Inner/Outer/Borough, overview_incident_group, What-if/AFA slider).\n- Complete View 1 Overview (33-borough 0-based SLA disparity, £87M false alarm KPI, 57-mo seasonal trend) with @st.cache_data & @st.cache_resource.",
    },
    {
        "title": "[#18] Integrate live 999 SLA Risk Gauge, Ch 7/SHAP & What-if slider; deploy Cloud",
        "assignee": "226994-oss",
        "milestone": "M3: Dashboard, Report & Final",
        "labels": ["dashboard", "deploy"],
        "body": "Owner: SHENG JIAWEI (226994) · Handoff: docs/handoffs/05_sheng_jiawei_dashboard_ethics.md\nDeps: #11, #16, #17\nDoD:\n- Wire models/final_model.joblib into View 2 Live 999 SLA Risk Gauge + Improvement Path + TreeSHAP + Ch 8 fairness readout.\n- Wire ts_forecast_whatif.csv into View 3 Fan Chart + Heatwave/AFA 0–40% slider + Impact Cards.\n- Deploy to Streamlit Community Cloud, verify live URL, and capture 3 view screenshots (db_view1..3.png).",
    },
    {
        "title": "[#19] Run Ch 8 Responsible Data Mining checklist & 8k Test 33-borough equity audit",
        "assignee": "226994-oss",
        "milestone": "M3: Dashboard, Report & Final",
        "labels": ["ch8", "fairness"],
        "body": "Owner: SHENG JIAWEI (226994) · Handoff: docs/handoffs/05_sheng_jiawei_dashboard_ethics.md\nDeps: #11\nDoD:\n- Run notebooks/04_ch8_fairness_audit.ipynb on untouched 8k Test Set (m2_test_predictions.csv): Inner vs Outer & 33-borough Recall, FNR, FPR, Precision, F1.\n- Export outputs/tables/db_fairness_by_borough.csv, db_ch8_checklist.csv & db_fairness_gap.png; verify Colab Run-All.\n- Write complete English draft docs/report_drafts/s06_08_dashboard_ethics.md.",
    },
    {
        "title": "[#20] Build 10–12 final slides & lead 5-member 10-min rehearsal + Q&A prep",
        "assignee": "226994-oss",
        "milestone": "M3: Dashboard, Report & Final",
        "labels": ["slides", "demo"],
        "body": "Owner: SHENG JIAWEI (226994) · Handoff: docs/handoffs/05_sheng_jiawei_dashboard_ethics.md\nDeps: #18, #19\nDoD:\n- Complete report/CCS4600_MP_Group07_Slides.pptx/.pdf (10–12 slides) with coherent stakeholder data story.\n- Run >=1 timed 10-min full-team rehearsal (2.0 min/member) with backup dashboard screenshots & Q&A prep.",
    },
]


def get_token() -> str:
    env_tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if env_tok:
        return env_tok.strip()
    # Try reusing macOS Keychain git credential already saved from `git push`
    try:
        proc = subprocess.run(
            ["git", "credential", "fill"],
            input="protocol=https\nhost=github.com\n\n",
            capture_output=True,
            text=True,
            timeout=5,
        )
        for line in proc.stdout.splitlines():
            if line.startswith("password="):
                tok = line.split("=", 1)[1].strip()
                if tok:
                    print("Detected existing GitHub credential from git keychain.")
                    return tok
    except Exception:
        pass
    print("No cached GITHUB_TOKEN found. Enter a GitHub Personal Access Token (repo scope):")
    tok = getpass.getpass("GitHub Token: ").strip()
    if not tok:
        sys.exit("Aborted: empty GitHub token.")
    return tok


def api_req(method: str, url: str, token: str, payload: dict | None = None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "CCS4600-Group07-Bootstrapper",
        },
    )
    try:
        with urllib.request.urlopen(req) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try:
            err = json.loads(raw)
        except Exception:
            err = {"message": raw}
        return e.code, err


def main():
    token = get_token()

    print(f"=== 1. Syncing {len(LABELS)} Labels on {REPO} ===")
    for name, color, desc in LABELS:
        code, _ = api_req("POST", f"{API_BASE}/labels", token, {"name": name, "color": color, "description": desc})
        if code == 422:
            api_req("PATCH", f"{API_BASE}/labels/{urllib.request.quote(name)}", token, {"color": color, "description": desc})
    print("Labels synced.")

    print(f"=== 2. Syncing {len(MILESTONES)} Milestones ===")
    _, existing_ms = api_req("GET", f"{API_BASE}/milestones?state=all&per_page=100", token)
    ms_map = {m["title"]: m["number"] for m in existing_ms} if isinstance(existing_ms, list) else {}
    for title, desc in MILESTONES:
        if title not in ms_map:
            code, res = api_req("POST", f"{API_BASE}/milestones", token, {"title": title, "description": desc})
            if code in (200, 201):
                ms_map[title] = res["number"]
            else:
                print(f"  WARN milestone '{title}': HTTP {code} {res}")
    print("Milestones map:", ms_map)

    print(f"=== 3. Checking Existing Issues & Creating Missing Issues (#1–#20) ===")
    _, existing_issues = api_req("GET", f"{API_BASE}/issues?state=all&per_page=100", token)
    existing_titles = {it["title"] for it in existing_issues} if isinstance(existing_issues, list) else set()

    unassigned_notes = []
    for item in ISSUES:
        if item["title"] in existing_titles:
            print(f"  Skip existing: {item['title']}")
            continue
        payload = {
            "title": item["title"],
            "body": item["body"],
            "labels": item["labels"],
            "assignees": [item["assignee"]],
        }
        if item["milestone"] in ms_map:
            payload["milestone"] = ms_map[item["milestone"]]

        code, res = api_req("POST", f"{API_BASE}/issues", token, payload)
        if code == 422 and "assignees" in str(res).lower():
            # Fallback if teammate has not accepted collaborator invite yet
            payload.pop("assignees", None)
            code, res = api_req("POST", f"{API_BASE}/issues", token, payload)
            unassigned_notes.append((res.get("number"), item["assignee"]))
        if code in (200, 201):
            print(f"  Created #{res['number']}: {item['title']}")
        else:
            print(f"  ERROR creating '{item['title']}': HTTP {code} {res}")

    print("\n=== Done! ===")
    if unassigned_notes:
        print("Note: The following teammates had not accepted their collaborator invite yet, so their issues were created unassigned (assign them once they accept):")
        for num, user in unassigned_notes:
            print(f"  Issue #{num} -> @{user}")


if __name__ == "__main__":
    main()

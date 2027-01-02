# CCS4600 Mini Project (Group 07) — Report Sections 6–8 Draft

> **Author:** SHENG JIAWEI (`226994`, `@226994-oss`) · **Role:** M5 — Dashboard, Ch 8 Ethics & Story Lead (`Issues #17–#19`)  
> **Upstream Evidence Read-Only:** `lfb_modeling_40k.csv`, `lfb_monthly_57m.csv`, `models/model_metadata.json`, `m2_experiment_log.csv`, `m2_efficiency_table.csv`, `m2_shap_summary.csv`, `m2_test_predictions.csv`, `ts_error_summary.csv`, `ts_forecast_whatif.csv`  
> **Owned Artifacts:** `dashboard/app.py`, `dashboard/requirements.txt`, `notebooks/04_ch8_fairness_audit.ipynb`, `outputs/tables/db_fairness_by_borough.csv`, `outputs/tables/db_ch8_checklist.csv`, `outputs/figures/db_fairness_gap.png`, `outputs/figures/db_view1_overview.png`, `outputs/figures/db_view2_prediction.png`, `outputs/figures/db_view3_projection.png`

---

## 6. Interactive Dashboard Guide

To turn our classification and forecasting outputs into a practical tool for the London Fire Brigade (LFB) Operations and Resource Planning Commander, we built a three-view interactive web application (`dashboard/app.py`) using Streamlit and Plotly. The application follows the CCS4600 visual design rules: headline findings appear at the top of each tab, key performance indicators sit in the top-left row, every bar chart starts at zero and is sorted by value, and all charts use the Okabe-Ito colour-blind safe palette (`#0072B2` for Inner London, `#D55E00` for Outer London, `#009E73` for reference targets).

### 6.1 Architecture, Caching, and Anti-Leakage Controls

All file paths resolve dynamically from the repository root (`Path(__file__).resolve().parent.parent`), so the same script runs locally and on Streamlit Community Cloud without path edits. Frozen CSV tables load once through `@st.cache_data`, and the trained pipeline (`models/final_model.joblib`, 0.993 MB) stays in memory via `@st.cache_resource`. Because scikit-learn pipelines depend on exact library versions during unpickling, `dashboard/requirements.txt` pins `scikit-learn==1.6.1` and `lightgbm==4.6.0` to match the environment used in Section 4.4. Local smoke tests reproduced M3's saved test probabilities to within `5.55e-17`.

A single global sidebar controls filters across the dashboard:

- **Year Range (`2022–2026`):** adjusts the monthly trend window in View 1 and filters the 2024–2026 incident records used in borough summaries.
- **Area & Borough Selector (`All 33`, `Inner London`, `Outer London`, plus borough multiselect):** highlights or subsets borough performance in View 1 and filters the fairness breakdown in View 2.
- **Incident Group (`Fire`, `False Alarm`, `Special Service`):** reads from `overview_incident_group` strictly for historical exploration in View 1. Following `schema_config.json`, this post-arrival column is never passed to `final_model.joblib` in View 2.
- **What-If Scenario & AFA Reduction Slider (`0%–40%`):** switches between Baseline, Summer Heatwave (`+20%` in June–August 2027), and Automatic Fire Alarm (AFA) call screening, recalculating freed dispatches, notional savings, and SLA sensitivity live in View 3.

### 6.2 Three-View Workflow

1. **View 1 · Operational Overview (`db_view1_overview.png`):** Opens with the headline *"Outer London Breaches 6-Min SLA: 40.6% vs 25.7% Inner"*. Four top-left KPI cards report filtered call volume, 6-minute SLA breach rate, notional false-alarm cost (explicitly labelled as cumulative 2024–2026 all-false-alarm cost of £87.0M across full LFB records, distinct from annual AFA-only screening savings in View 3), and median attendance time in seconds. Below the KPI strip, a zero-based horizontal bar chart ranks all 33 boroughs against the London mean line, paired with a 57-month volume and false-alarm share chart illustrating the 1.30x summer surge and the 45.7% false-alarm load driving cross-station cover moves.
2. **View 2 · Prediction & Chapter 8 Fairness (`db_view2_prediction.png`):** Summarises the modelling journey from Section 4 (`E0 -> E1 -> E2 -> E3 -> E8-LGBM -> E9-LGBM`, plus `E10-Vote` and `E10-Stack`), the global TreeSHAP feature bar chart (with `num__`, `high__`, and `low__` prefixes cleaned for readability), and the efficiency table showing why Tuned LightGBM (`0.99 MB`, `8.09 ms/call`) was chosen over Soft Voting (`80.17 MB`, `28.20 ms/call`). The centrepiece is the **Live 999 SLA-Breach Risk Scorer**: a commander enters Borough, Station Ground, Hour, Month, Weekday, Property Category, and Cross-Station status (`0` or `1`). The app fills cyclical `sin/cos` encodings, station-ground median coordinates, and `dist_to_station_km`, builds the exact 20-column `feature_columns` DataFrame required by `models/model_metadata.json`, runs `predict_proba`, and applies the strict decision rule `prob > 0.495` to render a Plotly risk gauge alongside a human-in-the-loop dispatch advisory. Directly underneath, a compact Ch 8 equity readout shows Inner vs Outer London Recall and FNR on the locked 8,000-row test set.
3. **View 3 · Demand Projection & What-If Simulator (`db_view3_projection.png`):** Plots the 57 historical months (`2022-01` to `2026-09`) together with the 12-month `SARIMA(1,0,0)(0,1,0,12)+c` forecast (`2026-10` to `2027-09`), shaded 80% and 95% prediction intervals, and the active What-If curve. Moving the sidebar AFA reduction slider (`0%–40%`, default `25%`) updates annual calls freed (`13,625/yr` at 25%), annual notional cost saved (`£6.50M/yr` at `£476.90` per false alarm, based on the 35.23% 2024–2026 AFA share), and the transparent 2 pp–5 pp cross-station SLA relief sensitivity band (`1,053–2,632` avoided breaches/year at 25%). A bottom table displays the 12-month chronological hold-out error comparison (`ts_error_summary.csv`).

---

## 7. Evaluation Against Success Metrics, Responsible Data Mining, and Limitations

### 7.1 Verification Against Proposal Success Metrics

Every quantitative target defined in the Group 07 Proposal was checked on locked hold-out data that never entered model training, feature selection, hyperparameter tuning, or threshold search. Table 7.1 confirms that all targets were met.

**Table 7.1 — Quantitative Evaluation Against Proposal Success Metrics**

| Project Objective | Proposal Target | Measured Result | Verdict |
| :--- | :--- | :--- | :---: |
| Classification Discrimination (`ROC-AUC`) | 5-fold CV `ROC-AUC >= 0.82` | 5-fold CV `0.8337 ± 0.0035`; 8k Test **`0.8405`** (`PR-AUC 0.7234`) | **Met** |
| Life-Safety Recall (`SLA_Breach = 1`) | `Recall >= 75.0%` | 32k OOF `75.62%` (`p > 0.495`); 8k Test **`76.58%`** (`F1 0.6898`, `MCC 0.5161`, `Brier 0.1597`) | **Met** |
| Demand Projection Accuracy (`MAPE`) | 12-month hold-out `MAPE < 8.0%` & beats Seasonal Naïve | `SARIMA(1,0,0)(0,1,0,12)+c`: **`5.56%`** (`MAE 726.1`, `RMSE 909.3`) vs ETS `6.34%` and Naïve `7.88%` | **Met** |
| Deployment Footprint & Speed | Lightweight, low-latency interactive scorer | **`0.993 MB`** `.joblib`, **`8.09 ms/call`** single-record latency | **Met** |

On the untouched 8,000-row test set (`2,673` actual breaches, `5,327` timely responses), the locked LightGBM pipeline caught `2,047` breaches (TP), missed `626` (FN), issued `1,215` false alerts (FP), and cleared `4,112` timely calls (TN). The test score (`0.8405` ROC-AUC) stayed slightly above the 5-fold CV mean (`0.8337`), giving no sign of overfitting.

### 7.2 Chapter 8 Responsible Data Mining Audit

Because 999 emergency response directly affects public safety and geographic fairness, we completed a six-point Chapter 8 governance audit (`notebooks/04_ch8_fairness_audit.ipynb`, exported to `outputs/tables/db_ch8_checklist.csv`). Table 7.2 summarises each audit dimension, its empirical backing, and the control embedded in our workflow.

**Table 7.2 — Chapter 8 Responsible Data Mining Checklist (`db_ch8_checklist.csv`)**

| Ch 8 Dimension | Audit Status | Empirical Evidence & Control |
| :--- | :---: | :--- |
| **1. Privacy & Legal Compliance (PDPA 2010/2024 & UK GDPR)** | Compliant | Public UK OGL v2.0/v3.0 dataset with `0` personal identifiers. Residential dwellings (`61.3%`) have `100%` redacted exact postcodes and coordinates; only 50 m rounded OS grid values are retained. Reverse-geocoding to street addresses is banned in the dashboard. |
| **2. Spatial Fairness & Subgroup Equity** | Monitored (Gap Found) | Audited exclusively on the locked 8,000-row Test Set across Inner vs Outer London and all 33 boroughs (`db_fairness_by_borough.csv`, Fig. 7.1). Reported Recall, FNR, FPR, Precision, and ROC-AUC transparently rather than hiding subgroup gaps behind a single citywide average. |
| **3. Asymmetric Life-Safety Error Cost (`FN > FP`)** | Compliant | Missing a slow call risks life and property, whereas a false alert triggers a quick vehicle availability check. The OOF cutoff `p > 0.495` enforced `Recall >= 75%` while maximising MCC; UI splits alerts into Elevated Review (`0.495–0.70`) and High Risk (`> 0.70`) to limit alert fatigue. |
| **4. Explainability & Model Economy** | Compliant | Selected single Tuned LightGBM (`0.99 MB`, `8.09 ms/call`) over Soft Voting (`80.17 MB`, `28.20 ms/call`, `+0.0016` CV AUC) for maintainability and exact TreeSHAP attribution. Both Call-Time (`0.7289` CV AUC) and Dispatch-Time (`0.8337` CV AUC) horizons are reported side by side. |
| **5. Human-in-the-Loop Dispatch Governance** | Enforced | The model serves strictly as an advisory cue for Duty Commanders. It never automates mobilisation, never denies station cover, and carries an explicit warning that live road closures, protests, or weather shocks are absent from historical records. |
| **6. Anti-Leakage, Proxy Caveat & Concept Drift** | Mitigated (Pilot Needed) | Sixteen post-arrival columns were stripped before modelling; all encoders and scalers fit inside CV pipelines. Because historical `is_cross_station` reflects the first-arriving appliance and summer 2026 heatwaves shifted monthly volume, a silent shadow-mode CAD pilot and quarterly retraining are required before live use. |

### 7.3 Spatial Fairness Analysis on the 8,000-Row Test Set

Auditing subgroup errors on training folds can hide real gaps through overfitting, so we merged `lfb_modeling_40k.csv` with `outputs/tables/m2_test_predictions.csv` on `row_id` strictly for the 8,000 hold-out test records (`notebooks/04_ch8_fairness_audit.ipynb`). Table 7.3 and Figure 7.1 (`outputs/figures/db_fairness_gap.png`) show a clear operational contrast between Inner and Outer London.

**Table 7.3 — Inner vs Outer London Equity Profile on the Locked 8,000-Row Test Set (`p > 0.495`)**

| Group | Test Calls (`n`) | Actual SLA Breach % | Alert Rate % | Recall % | FNR % (Missed) | FPR % (False Alert) | Precision % | F1 | ROC-AUC | Median Sec |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **All London (8k Test)** | 8,000 | 33.41% | 40.78% | 76.58% | 23.42% | 22.81% | 62.75% | 0.6898 | 0.8405 | 310.0 |
| **Inner London** | 4,048 | 26.31% | 32.09% | 70.05% | 29.95% | 18.54% | 57.43% | 0.6311 | 0.8288 | 289.0 |
| **Outer London** | 3,952 | 40.69% | 49.67% | 80.91% | 19.09% | 28.24% | 66.28% | 0.7286 | 0.8386 | 333.0 |
| **Outer − Inner Gap** | −96 | **+14.38 pp** | +17.58 pp | **+10.86 pp** | **−10.86 pp** | **+9.70 pp** | +8.85 pp | +0.0975 | +0.0098 | +44.0 s |

Two findings stand out:

1. **Ranking quality is balanced, but a single cutoff creates an error-type split.** Discriminative ability (`ROC-AUC`) is nearly identical across Outer (`0.8386`) and Inner London (`0.8288`, a `+0.0098` difference). However, because Outer London has a much higher base breach rate (`40.69%` vs `26.31%`, median attendance `333 s` vs `289 s`), the single citywide threshold (`p > 0.495`) raises alerts on `49.67%` of Outer calls versus `32.09%` of Inner calls. That gives Outer London strong breach protection (`80.91%` Recall, `19.09%` FNR) at the cost of a higher false-alert rate (`28.24%` FPR). Conversely, Inner London receives fewer false alerts (`18.54%` FPR) but misses `29.95%` of its breaches (`70.05%` Recall)—below the 75% citywide target. Many missed Inner-London breaches happen on short home-station journeys delayed by dense urban congestion that static spatial features cannot see.
2. **Borough-level extremes reflect both station spacing and sample size.** Across all 33 boroughs (`outputs/tables/db_fairness_by_borough.csv`), Outer peripheral boroughs with the highest breach burden achieve the lowest missed-delay rates: Hillingdon (`54.3%` breach rate, `95.0%` Recall, `5.0%` FNR, `n=256`), Bromley (`52.0%` breach, `93.1%` Recall, `6.9%` FNR, `n=252`), and Harrow (`92.0%` Recall, `8.0%` FNR, `n=133`), though Hillingdon's FPR reaches `49.6%`. At the other extreme, missed-delay rates are highest in Inner boroughs such as Wandsworth (`40.8%` FNR, `71` breaches), Lambeth (`40.0%` FNR, `70` breaches), and Hammersmith & Fulham (`40.0%` FNR, `55` breaches), plus Outer Croydon (`36.8%` FNR, `114` breaches). City of London shows the highest raw FNR (`46.7%`), but it has only `56` test calls and `15` actual breaches, so that rate has wide sampling variance and should not drive standalone rules.

![Spatial fairness audit across all 33 London boroughs and Inner vs Outer London on the locked 8,000-row test set.](../../outputs/figures/db_fairness_gap.png)

A threshold sensitivity test in `04_ch8_fairness_audit.ipynb` illustrates the classic Equal Opportunity trade-off: lowering the review threshold inside Inner London from `0.495` to `0.420` raises Inner Recall from `70.05%` to `76.34%` (clearing the 75% target and shrinking the Recall gap to `4.57 pp`) while adding `234` review alerts (`FPR 24.14%`, `Precision 53.03%`). Lowering it further to `0.370` nearly eliminates the Recall gap (`80.38%` vs `80.91%`, `0.53 pp`) and equalises FPR (`27.69%` vs `28.24%`), though Inner Precision drops to `50.89%`. Commanders should therefore treat area-specific calibration as a deliberate operational policy choice rather than an automatic software switch.

### 7.4 Limitations

1. **First-arriving proxy in `is_cross_station`:** In public LFB records, `is_cross_station` compares the incident's home station ground against the station that dispatched the *first arriving* pump. At real 999 mobilisation time, control room staff know the *planned* appliance assignment, which occasionally differs if a closer vehicle becomes free en route. Dropping `is_cross_station` reduces 5-fold CV ROC-AUC from `0.8337` to `0.7289`, so real-time deployment must first be validated against live Computer-Aided Dispatch (CAD) planned-dispatch flags.
2. **Straight-line distance vs live road travel time:** `dist_to_station_km` is Euclidean distance from the 50 m rounded incident grid to the training-set median coordinate of the station ground. It ignores river crossings (Thames bridges), one-way corridors, roadworks, and rush-hour traffic, which partly explains the `29.95%` Inner-London FNR. In addition, station-ground centroids were computed across the 32,000-row training split rather than per fold; future production pipelines should compute them strictly inside each fold or replace them with real routing estimates.
3. **Univariate time-series and aggregate scope:** `SARIMA(1,0,0)(0,1,0,12)+c` uses monthly incident totals alone without temperature, rainfall, or public-event covariates. When May–August 2026 brought unusually hot weather (peaking at `14,570` calls in July 2026), the 12-month hold-out model under-predicted by `+703` calls/month on average. Citywide totals also mask station-level overload in outer boroughs.
4. **Non-causal What-If and SHAP estimates:** TreeSHAP attributions measure statistical association, not causal proof. Likewise, the AFA screening SLA impact (`1,053–2,632` avoided breaches/year at 25% AFA reduction) is framed as a transparent `2–5 pp` cross-station relief sensitivity band rather than a fixed causal forecast.

---

## 8. Conclusion and Operational Recommendations

This project combined leak-free classification, validated seasonal forecasting, interactive visual analytics, and subgroup fairness auditing on `637,028` LFB incident records (`2022–2026`). Three operational findings anchor the work: Outer London experiences a `14.4 pp` higher 6-minute breach rate than Inner London (`40.7%` vs `26.3%` in the 8k test set), cross-station dispatch (`28.6%` of calls) is the dominant delay predictor (`+39.4 pp` breach jump and `#1` TreeSHAP weight at `0.857` mean |SHAP|), and false alarms consume `45.7%` of 2024–2026 attendances (`£87.0M` cumulative notional cost) while summer demand runs `1.30x` above winter lows.

We recommend a three-stage rollout for the LFB Operations and Resource Planning Commander:

1. **Immediate (Months 0–3) — Run a Silent Shadow-Mode CAD Pilot:** Deploy the lightweight `0.99 MB` LightGBM scorer (`8.09 ms/call`) in passive shadow mode inside the control room using live planned-dispatch flags from CAD rather than retrospective first-arriving logs. Log every alert (`p > 0.495`, split into Elevated `0.495–0.70` and High Risk `> 0.70`) alongside commander overrides without altering dispatch until live planned-dispatch AUC and calibration are confirmed.
2. **Medium-Term (Months 3–6) — Pair AFA Call-Screening with Seasonal Standby Rosters:** Expand targeted call-challenge screening on commercial Automatic Fire Alarms (`35.2%` of recent calls). Achieving a 25% AFA reduction frees an estimated `13,625` pump dispatches and `£6.50M` in notional cost per year, directly reducing the cross-station cover moves that drive SLA breaches. For summer planning, align baseline rosters to the SARIMA point forecast (peaking at `15,066` calls in July 2027), trigger standby cover near the 80% upper bound (`16,059`), and stress-test outer-borough grass-fire resilience against the `+20%` heatwave scenario (`18,079`).
3. **Ongoing Governance (Quarterly) — Institutionalise Spatial Equity & Drift Audits:** Refit LightGBM and SARIMA every quarter to absorb climate shifts and policy changes, replace Euclidean station distance with live road-network travel times as CAD feeds allow, and re-run the 33-borough FNR/FPR audit (`04_ch8_fairness_audit.ipynb`) after every update. If Inner-London missed delays (`29.95%` FNR) remain above operational tolerance during shadow trials, evaluate a modest Inner-London advisory threshold adjustment (`~0.42`, lifting Inner Recall above `76%`) under Duty Commander oversight.

---

**Appendix — AI Tools Statement (SHENG JIAWEI, M5)**

I used an AI coding assistant (Antigravity / Gemini) to help structure and debug the Streamlit dashboard (`dashboard/app.py`), generate and execute the Chapter 8 fairness audit notebook (`notebooks/04_ch8_fairness_audit.ipynb`), verify exact `scikit-learn==1.6.1` / `lightgbm==4.6.0` model loading, and review numerical consistency across the upstream M1–M4 tables. I verified all outputs directly against the frozen CSV/JSON contracts and wrote the operational interpretations, governance mitigations, and recommendations in Sections 6–8.

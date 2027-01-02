# CCS4600 Mini Project (Group 07) — 10-Minute Rehearsal Script & Q&A Prep Guide

> **Owner:** SHENG JIAWEI (`226994`, `@226994-oss`) · **Role:** M5 — Dashboard, Ch 8 Ethics & Story Lead (`Issue #20`)  
> **Slides:** `report/CCS4600_MP_Group07_Slides.pptx` & `report/CCS4600_MP_Group07_Slides.pdf` (12 slides · 10 min talk + 5 min Q&A)  
> **Live Streamlit App:** https://ccs4600-mini-project-group7-lfb-diu9huzewyv7jsmxlzbj3b.streamlit.app/  
> **GitHub Repo:** https://github.com/228163-Leo/CCS4600-Mini-Project-Group7-LFB

---

## 1. Pre-Slot Technical Checklist (Run 5–10 Minutes Before Presenting)

1. **Wake up Streamlit Community Cloud (5 min early):** Open `https://ccs4600-mini-project-group7-lfb-diu9huzewyv7jsmxlzbj3b.streamlit.app/` in a clean full-screen browser tab, click through **View 1 → View 2 → View 3** once so `@st.cache_resource` (`final_model.joblib`) and `@st.cache_data` tables are warm in RAM.
2. **Pre-position View 2 for the live toggle:** In View 2, leave **Borough = Hillingdon**, **Station = Hillingdon**, **Hour = 18**, **Month = 07 — Jul**, **Dispatch Assignment = `0 — Home-Station Pump Available`** so during the talk SHENG only clicks `0 → 1` once to trigger the dramatic live gauge jump past `49.5%`.
3. **Local backup ready:** Keep a terminal ready with `streamlit run dashboard/app.py` (in the `scikit-learn==1.6.1` + `lightgbm==4.6.0` env) AND keep **Slide 8** (`db_view1_overview.png` + `db_view2_prediction.png`) and **Slide 10** (`ts_forecast_and_whatif.png`) open as instant zero-lag Wi-Fi fallbacks.
4. **Timer & pace rule:** Assign one member (M1 CHEN or M5 SHENG) to show silent hand signals at **1:30** ("wrap up") and **1:55** ("handover now") for each 2-minute block so the group finishes cleanly at **9:45–10:00**.

---

## 2. Exact 10-Minute Run-of-Show Table (5 Members × ~2.0 Min Each)

| Time | Duration | Slides | Speaker (Matric) | Core Message | Exact Handover Cue |
| :---: | :---: | :---: | :--- | :--- | :--- |
| **0:00–0:25** | 25 s | Slide 1 | **M1 · CHEN SHUAIPENG** (`228163`) | Title, Group 07 roster, LFB project scope | *"Let's start with who we built this for and what we promised."* |
| **0:25–1:05** | 40 s | Slide 2 | **M1 · CHEN SHUAIPENG** (`228163`) | LFB Commander stakeholder, dual questions, all targets exceeded | *"To keep those numbers honest, we locked a leak-free data contract first."* |
| **1:05–2:00** | 55 s | Slide 3 | **M1 · CHEN SHUAIPENG** (`228163`) | 649k → 57m & 40k freeze, 0 PII PDPA, 16 banned cols, Outer 40.6% vs Inner 25.7% | *"Over to Ping Wenchao for our Chapter 4 diagnostics and Chapter 6 baselines."* |
| **2:00–3:05** | 65 s | Slide 4 | **M2 · PING WENCHAO** (`226969`) | Leakage ablation, IsolationForest (`Anomaly ≠ Error`), Ch 6 5-fold CV & Call vs Dispatch lift | *"Next, how we handled the 33% class imbalance and turned trees into readable dispatch rules."* |
| **3:05–4:00** | 55 s | Slide 5 | **M2 · PING WENCHAO** (`226969`) | `class_weight="balanced"` vs Pipeline SMOTE (+22.9 pp Recall), 3 depth-3 IF-THEN rules | *"With a 0.8093 baseline set, Li Mingzhu will show how Chapter 7 pushed past 0.82."* |
| **4:00–5:00** | 60 s | Slide 6 | **M3 · LI MINGZHU** (`226820`) | 25-row log across all 4 Ch 7 areas, honest PCA negative, LightGBM (`0.99 MB`) vs Voting (`80.2 MB`) | *"Now let's look at the single-touch 8,000-row test score and what actually drives predictions."* |
| **5:00–6:00** | 60 s | Slide 7 | **M3 · LI MINGZHU** (`226820`) | Locked `p > 0.495`, 8k Test `0.8405` AUC & `76.58%` Recall, TreeSHAP (`is_cross_station` #1) | *"Sheng Jiawei will now demo this exact 0.99 MB model live on Streamlit Cloud."* |
| **6:00–7:15** | 75 s | Slide 8 + **Live App** | **M5 · SHENG JIAWEI** (`226994`) | Live View 1 Overview + View 2 999 Risk Gauge (`0 → 1` cross-station jump) | *"For the third view—future demand and our AFA slider—I'll hand over to Pan Ziheng."* |
| **7:15–8:05** | 50 s | Slide 9 | **M4 · PAN ZIHENG** (`226922`) | 57m seasonality (`1.30x`), 45m/12m hold-out, `SARIMA 5.56%` MAPE vs Naïve `7.88%` | *"Refitting that validated SARIMA on all 57 months gives our 12-month scenarios."* |
| **8:05–9:00** | 55 s | Slide 10 (+ Live View 3) | **M4 · PAN ZIHENG** (`226922`) | Jul '27 `15.1k`, Heatwave `18.1k`, AFA `−25%` (`13,625/yr`, `£6.50M/yr`, `1,053–2,632` SLA band) | *"Finally, Sheng Jiawei will close with Chapter 8 fairness, limitations, and our rollout plan."* |
| **9:00–9:35** | 35 s | Slide 11 | **M5 · SHENG JIAWEI** (`226994`) | Ch 8 checklist + 8k Test Inner (`70.0%` Recall / `30.0%` FNR) vs Outer (`80.9%` Recall) | *"Let's finish with four honest limitations and our three-stage roadmap."* |
| **9:35–10:00** | 25 s | Slide 12 | **M5 · SHENG JIAWEI** (`226994`) | 4 limitations, 3-stage LFB rollout (Shadow CAD → AFA/Standby → Quarterly Audit), Q&A invite | *"Thank you—we're happy to take your questions or test any scenario live."* |

*Time budget check:* CHEN `2:00` · PING `2:00` · LI `2:00` · PAN `1:45` · SHENG `2:15` (includes live browser switch) = **10:00 exact**.

---

## 3. Member Speaking Cues (Natural Spoken English — Bullet Prompts, Not Scripts)

### M1 · CHEN SHUAIPENG (`0:00–2:00`, Slides 1–3)
- **Slide 1 (25 s):** Introduce Group 07 and the dual LFB goal—predicting 6-minute SLA breaches at 999 dispatch and projecting monthly call demand—backed by a live Streamlit Cloud app.
- **Slide 2 (40 s):** Name the stakeholder (LFB Operations & Resource Planning Commander) and contrast the two targets (`CV AUC >= 0.82 & Recall >= 75%`; `12m MAPE < 8%`). Point to the bottom KPI row: **every single target was beaten on untouched hold-out data** (`0.8405` Test AUC, `76.58%` Recall, `5.56%` MAPE).
- **Slide 3 (55 s):** Explain the clean data contract: `649,409` raw rows trimmed of partial Oct 2026 → `57` complete months (`637,028` calls) + `40k` stratified ML table frozen into `32k` 5-fold CV and `8k` locked test. Stress **0 PII** (dwellings 100% redacted by LFB, 50 m rounded grid only) and **16 banned post-arrival columns**. Highlight the operational punchline: false alarms eat `45.7%` of 2024–2026 calls (`£87.0M` cumulative cost), driving cross-station cover moves (`+39.4 pp` breach jump) and the Outer `40.6%` vs Inner `25.7%` gap.

### M2 · PING WENCHAO (`2:00–4:00`, Slides 4–5)
- **Slide 4 (65 s):** Summarize the two Chapter 4 checks on the 32k training split: (1) adding `leak_demo_pump_minutes` barely moved AUC (`-0.00002`) because 86.4% of rows are floored at 60 min, yet it stays excluded on principle; (2) `IsolationForest` flagged 320 extreme delays (`3.97 km`, `466 s`, `80.6%` breach, `99.4%` Outer) — true peripheral delays, so we kept them. Walk through the 5-fold CV table (`DT d=6: 0.8093`, `LogReg: 0.8077`) and point to the right chart: dispatch-time `is_cross_station` lifts every baseline by `+0.094` to `+0.119` AUC.
- **Slide 5 (55 s):** Show why `class_weight="balanced"` won: it lifted Recall from `49.3%` to `72.2%` and MCC from `0.402` to `0.459`, matching pipeline-inside `SMOTE` (`72.25%`) faster and without synthetic noise. Read the 3 plain-English rules from the unscaled depth-3 tree: Outer cross-station breaches up to `80.8%`, local > `2.13 km` breaches `59.5%`, while close local ≤ `0.98 km` breaches just `8.2%`.

### M3 · LI MINGZHU (`4:00–6:00`, Slides 6–7)
- **Slide 6 (60 s):** Cover all 4 Chapter 7 areas from the 25-row log: (1) Random Search & 20-trial Optuna TPE pushed LightGBM to `0.8337` CV AUC; (2) honest negative on feature selection & PCA (PCA 16 comps dropped AUC to `0.8091` because rotated axes hurt tree splits, so we kept all 20 inputs); (3) Soft Voting reached `0.8353` (`+0.0016` over LightGBM) but weighs `80.17 MB` and takes `28.2 ms/call`. By Occam's Razor, we deployed single Tuned LightGBM (`0.99 MB`, `8.09 ms/call`).
- **Slide 7 (60 s):** Explain OOF threshold tuning (`max MCC` subject to `Recall >= 75%` → locked strict `p > 0.495`). Report the single-touch 8k test metrics (`ROC-AUC 0.8405`, `PR-AUC 0.7234`, `Recall 76.58%`, `F1 0.6898`, `MCC 0.5161`, `Brier 0.1597` — `2,047` caught, `626` missed, `1,215` false alerts). Point to TreeSHAP: `is_cross_station` (`0.857`) is nearly 2× `dist_to_station_km` (`0.488`), shown concretely on Call `#36873` (`98.43%` risk).

### M5 · SHENG JIAWEI — Live Demo (`6:00–7:15`, Slide 8 + Live Browser)
- **Exact 75-second click-path:**
  1. **(0:00–0:20) View 1 · Overview:** Point to the top-left 4 KPI cards (`637,028` calls, `33.4%` breach, **`£87.0M` cumulative 2024–2026 all-FA**, `310 s` median) and the sorted 33-borough bar chart (Hillingdon at top vs Kensington & Chelsea at bottom). Mention that `Incident Group` uses `overview_incident_group` strictly for View 1 and never touches the model.
  2. **(0:20–1:00) View 2 · Live 999 Risk Scorer:** Click **View 2**. Keep **Hillingdon / Hillingdon / 18:00 / July**, show **`0 — Home-Station Pump Available`** first, then click **`1 — Cross-Station Cover Move`**. Let the audience see the Plotly Gauge jump past `49.5%` to **`89.8% HIGH RISK ALERT`** in ~8 ms with human-in-the-loop guidance. Briefly scroll past the TreeSHAP bar chart and `0.99 MB` efficiency table.
  3. **(1:00–1:15) Transition to View 3:** Click **View 3** tab so the SARIMA fan chart is live on screen as PAN begins. *(If venue Wi-Fi stalls >3 seconds, stay on Slide 8's HD crops immediately — zero awkward waiting.)*

### M4 · PAN ZIHENG (`7:15–9:00`, Slides 9–10 + Optional View 3 Slider)
- **Slide 9 (50 s):** Summarize the 57-month decomposition (`+17.7%` trend, `1.30×` Jul–Aug vs Feb peak, `2.62×` outdoor fire jump). Emphasize strict chronological validation (first 45m train, last 12m untouched): **`SARIMA(1,0,0)(0,1,0,12)+c` hit `5.56%` MAPE** vs `6.34%` ETS and `7.88%` Seasonal Naïve, clearing `< 8%` with white-noise residuals (`Ljung-Box lag-12 p = 0.894`). Note the `+703/mo` bias came from the unusually hot summer 2026 (`14,570` peak).
- **Slide 10 (55 s):** Walk through the 12-month forecast (`154,710` calls/yr, Jul '27 peak `15,066`, staff base to point, standby to 80%, overtime cap to 95%). Contrast the two What-If scenarios: Heatwave `+20%` pushes Jul '27 to `18,079` (`+1,494` above the 95% bound), while **AFA `−25%`** frees **`13,625` dispatches/yr** and saves **`£6.50M/yr`** (explicitly separate from View 1's cumulative 2024–2026 `£87.0M` all-FA total) with a non-causal `2–5 pp` SLA sensitivity band of **`1,053–2,632` avoided breaches/yr**. *(Optional 10 s live touch: drag sidebar AFA slider from `25%` to `35%` in View 3.)*

### M5 · SHENG JIAWEI — Ethics & Close (`9:00–10:00`, Slides 11–12)
- **Slide 11 (35 s):** Walk through the Chapter 8 audit on the locked 8k test set: 0 PII, asymmetric `FN > FP` cutoff (`p > 0.495`), human-in-the-loop only. Spotlight the spatial fairness finding: AUC is almost identical (`0.8386` Outer vs `0.8288` Inner), yet a single cutoff gives Outer `80.9%` Recall (`19.1%` FNR) while Inner drops to `70.0%` Recall (**`30.0%` FNR**) due to unmodeled inner-city traffic. Note that an advisory Inner threshold near `0.42` raises Inner Recall to `76.3%` (`FPR 24.1%`), and flag City of London's small sample (`n=56`).
- **Slide 12 (25 s):** Name the 4 honest limitations (first-arriving `is_cross_station` proxy, Euclidean distance vs live traffic, univariate SARIMA weather shock, non-causal SHAP/What-If) and close with the 3-stage LFB rollout: **0–3m Shadow CAD Pilot → 3–6m AFA Screening + Summer Standby → Quarterly Retrain & 33-Borough Equity Audit**. Invite Q&A.

---

## 4. 15 High-Probability Lecturer Q&A Cards (Plain-English Answers)

### Q1. How did you prevent `TargetEncoder` from leaking target labels during cross-validation? *(M1 / M2 / M3)*
**Answer:** We never ran `TargetEncoder` on the full dataset before splitting. First, `split_indices.json` locked the 8,000-row test set completely out of reach. Second, inside the 32,000-row training set, `sklearn.preprocessing.TargetEncoder(random_state=42)` sits inside `ColumnTransformer` inside a `Pipeline`, so for each of the 5 CV folds it fits only on that fold's 4 training partitions (using internal cross-fitting) and transforms the held-out validation fold purely out-of-sample.

### Q2. Soft Voting scored higher CV ROC-AUC (`0.8353`) than Tuned LightGBM (`0.8337`). Why didn't you deploy Soft Voting? *(M3)*
**Answer:** By Occam's Razor and operational efficiency. Soft Voting gained just `+0.0016` ROC-AUC — smaller than one fold standard deviation (`±0.0029`) — while inflating the model artifact **80×** (`80.17 MB` vs `0.99 MB`), slowing single-call inference **3.5×** (`28.20 ms` vs `8.09 ms`), requiring maintenance of three separate tree families (RF + LGBM + XGB), and losing fast exact TreeSHAP explanations.

### Q3. Isn't `is_cross_station` a leakage risk or proxy problem in live 999 dispatch? *(M1 / M3 / M5)*
**Answer:** We treat this transparently as our #1 limitation. In LFB's public historical logs, `is_cross_station` compares the incident's home station against the *first pump arriving*, which can differ from the *initially planned* CAD dispatch if a closer engine frees up en route (especially in multi-pump incidents). Omitting it drops CV AUC from `0.8337` to `0.7289`, which is why we reported both Call-Time and Dispatch-Time horizons and why Stage 1 of our rollout is a **3-month silent shadow-mode pilot** using live CAD planned-dispatch flags before any operational reliance.

### Q4. What does `Ljung-Box lag-12 p = 0.894` mean in plain English for your SARIMA forecast? *(M4)*
**Answer:** The Ljung-Box test checks whether our model's past prediction errors still contain leftover repeating patterns or seasonal correlation across lags 1 to 12. A high p-value (`0.894`, well above `0.05`) means we fail to reject white noise — in plain terms, `SARIMA(1,0,0)(0,1,0,12)+c` has already extracted the regular annual seasonal cycle cleanly, so what remains in training errors is random noise rather than missed seasonality.

### Q5. Why does Inner London have a `30.0%` False Negative Rate (`70.0%` Recall) while Outer London has `19.1%` FNR (`80.9%` Recall)? *(M5)*
**Answer:** Not because the model ranks Inner London poorly — ROC-AUC is nearly identical (`0.8288` Inner vs `0.8386` Outer). Instead, Outer London has a much higher base breach rate (`40.7%` vs `26.3%`), so predicted probabilities sit higher overall and a single citywide cutoff (`0.495`) triggers alerts on `49.7%` of Outer calls versus `32.1%` of Inner calls. Inner-London breaches often happen on short home-station journeys delayed by dense urban traffic that static Euclidean distance cannot see. Lowering an Inner-London advisory cutoff to `~0.42` raises Inner Recall to `76.3%` at `24.1%` FPR.

### Q6. Wait — View 1 says False Alarms cost `£87.0M`, while View 3 says AFA screening saves `£6.50M/yr`. Are those numbers contradictory? *(M4 / M5)*
**Answer:** Not at all — they measure two different scopes and time horizons, which we label explicitly in both the dashboard and slides: **`£87.0M`** is the **cumulative 2024–2026** notional cost across **all** False Alarms (`45.7%` of attendances over nearly 3 years). **`£6.50M/yr`** is the **annualized** notional savings from cutting **only Automatic Fire Alarms (AFA, `35.23%` of calls)** by `25%` (`13,625 dispatches/yr × £476.90/FA`).

### Q7. Why didn't `overview_incident_group` in your dashboard sidebar cause target leakage? *(M1 / M5)*
**Answer:** In `schema_config.json`, `overview_incident_group` is strictly listed under `overview_only_cols` and `forbidden_cols` because fire vs false alarm is only confirmed after crews arrive. In `dashboard/app.py`, the sidebar Incident Group selector filters only View 1's historical charts, and View 2 asserts `overview_incident_group not in feature_columns` before calling `final_model.joblib.predict_proba` on the exact 20 dispatch-time columns.

### Q8. Why did you keep the 320 `IsolationForest` outliers and 1,132 upper-IQR rows instead of removing them? *(M2)*
**Answer:** Because in emergency response, **Anomaly ≠ Error**. Our audit on the 32k training split showed zero invalid `<= 0 s` attendance records, and the 320 rows flagged by `IsolationForest` averaged `3.97 km` distance, `466 s` attendance, `80.6%` SLA breach, and `99.4%` Outer London. Deleting them would erase the exact severe peripheral delays the LFB Commander most needs to predict.

### Q9. Why did you choose `class_weight="balanced"` instead of `SMOTE`? *(M2)*
**Answer:** When we tested `SMOTE` strictly inside `imblearn.pipeline.Pipeline` (balancing only training folds, never validation folds), it achieved virtually identical performance to `class_weight="balanced"` (`Recall 72.25%` vs `72.20%`, `MCC 0.4580` vs `0.4592`, `ROC-AUC 0.8071` vs `0.8077`) while taking longer (`2.08 s` vs `1.68 s`) and synthesizing artificial points in mixed categorical/spatial space. `class_weight="balanced"` is simpler, faster, and cleaner.

### Q10. Why did PCA drop LightGBM's CV ROC-AUC from `0.8316` down to `0.8091`? *(M3)*
**Answer:** PCA keeps directions of maximum feature *variance*, which does not guarantee preserving the sharpest *target-separation* signal. Worse, PCA linearly rotates all 42 encoded inputs into dense orthogonal combinations, destroying the clean axis-aligned threshold splits that decision trees rely on (such as `is_cross_station == 1` or `dist_to_station_km > 2.13`). Recording that honest negative result justified keeping all 20 original dispatch inputs.

### Q11. How did you choose the exact cutoff `p > 0.495` instead of default `0.500`, and why strict `>`? *(M3 / M5)*
**Answer:** Missing a 6-minute breach carries a higher life-safety cost than running a quick vehicle check (`FN > FP`). We swept 201 thresholds in `0.005` steps on pooled 32k out-of-fold probabilities to maximize MCC while enforcing `Recall >= 75%`. Strict `p > 0.495` maximized OOF MCC (`0.4949`) at `75.62%` OOF Recall and was locked before ever touching the 8k test set (`76.58%` Test Recall). Enforcing the identical strict `>` operator in both `04_ch8_fairness_audit.ipynb` and `dashboard/app.py` guarantees 100% decision consistency.

### Q12. Why did you report `1,053–2,632` avoided SLA breaches/year as a sensitivity band instead of a single predicted number? *(M4)*
**Answer:** Because cutting false alarms frees appliances, but translating fewer false alarms into exact cross-station dispatch reductions depends on real-time queueing and station geography that a citywide monthly time series cannot prove causally. Pairing the observed `+39.37 pp` cross-station breach penalty with a conservative `2 pp` to optimistic `5 pp` reduction in cross-station share gives commanders an honest, transparent planning range rather than an overconfident point claim.

### Q13. How does your project comply with Malaysian PDPA 2010/2024 and UK GDPR? *(M1 / M5)*
**Answer:** The dataset is a public UK Open Government Licence v2.0/v3.0 release containing **zero personal identifiers** (no names, phone numbers, or caller metadata). LFB officially redacts `100%` of exact residential postcodes and coordinates (`61.3%` of records) before publication, retaining only 50 m rounded OS grid values. Our Chapter 8 governance rules further prohibit reverse-geocoding to street addresses in the dashboard.

### Q14. Why do you insist on Human-in-the-Loop instead of letting the LightGBM model automatically dispatch a second fire pump? *(M5)*
**Answer:** Our model produces `1,215` false alerts per `8,000` calls (`~15.2%` of volume) and cannot see real-time roadworks, protests, burst mains, or major simultaneous incidents. Auto-dispatching extra pumps on false alerts would actually *drain* home-station readiness and worsen cross-station delays elsewhere. Using two-tier advisory alerts (`0.495–0.70` Elevated check, `> 0.70` High-Risk standby review) keeps final life-safety authority with the Duty Commander.

### Q15. What happens if Streamlit Cloud updates libraries or Wi-Fi drops during a live operational check or presentation? *(M5)*
**Answer:** First, `dashboard/requirements.txt` pins the exact serialization versions **`scikit-learn==1.6.1`** and **`lightgbm==4.6.0`**, preventing `joblib.load` unpickling mismatches (verified to `5.55e-17` against `m2_test_predictions.csv`). Second, `@st.cache_resource` keeps the `0.99 MB` pipeline resident in memory for ~8 ms inference, and all paths resolve dynamically via `Path(__file__).resolve().parent.parent`, allowing instant local fallback (`streamlit run dashboard/app.py`) plus our pre-captured HD static screenshots on Slide 8.

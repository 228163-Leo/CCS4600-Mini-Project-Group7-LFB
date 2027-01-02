# CCS4600 Mini Project (Group 07) — Report Sections 1–3 Draft

> **Author:** CHEN SHUAIPENG (`228163`, `@228163-Leo`) · **Role:** M1 — Project Lead & Data Engineer (`Issues #1–#4`)  
> **GitHub Repository:** https://github.com/228163-Leo/CCS4600-Mini-Project-Group7-LFB  
> **Live Dashboard:** https://ccs4600-mini-project-group7-lfb-diu9huzewyv7jsmxlzbj3b.streamlit.app/  
> **Owned Artifacts:** `src/preprocess.py`, `notebooks/00_colab_template.ipynb`, `notebooks/01_eda_and_preprocessing.ipynb`, `data/processed/*`, `docs/data_card.md`, `outputs/tables/p0_quality_summary.csv`, `outputs/figures/p0_*.png`

---

## 1. Introduction

Every day, the London Fire Brigade (LFB) dispatches crews across 33 boroughs and 102 station grounds under a statutory six-minute (360 s) attendance standard for the first arriving fire pump. Meeting that target grows harder when false alarms tie up local engines. Across LFB's 2024–2026 records, false alarms account for 45.7% of all attendances and carry £87.0M in cumulative notional cost (37.8% of £230.0M total). Automatic Fire Alarms (AFA) alone make up 35.3% of calls. When a station's home pump is busy on a false alarm or another call, control rooms pull cover from a neighbouring station. Those cross-station dispatches represent 28.6% of full 2024–2026 calls (28.93% in our 40,000-row modelling sample) and push the six-minute breach rate from 21.7% to 61.0% (+39.4 percentage points). The burden also falls unevenly across London: Outer London breaches the target on 40.6% of calls compared with 25.7% in Inner London.

This project supports the **Operations and Resource Planning Commander, London Fire Brigade (LFB)**, who decides standby cover, cross-station mobilisation policy, and seasonal staffing across the brigade. Two operational questions frame the work:

1. **Prediction (Binary Classification):** At 999 dispatch, will the first arriving fire pump exceed the statutory six-minute (360 s) attendance standard (`SLA_Breach = 1`)?
2. **Projection (Time-Series & What-If):** How will London's monthly incident demand move over the next 6 to 12 months under baseline seasonality, a summer heatwave (+20% June–August load), and targeted AFA call screening (−25% AFA calls)?

Table 1.1 states the success criteria fixed in our Week 6 proposal before model tuning or forecasting began.

**Table 1.1 — Proposal Success Metrics**

| Workstream | Target Metric | Verification Protocol |
| :--- | :--- | :--- |
| Prediction | 5-fold CV `ROC-AUC >= 0.82` and `Recall >= 0.75` (minimising missed delays) | Tuned and selected on 32,000 training rows; tested once on 8,000 locked hold-out rows |
| Projection | 12-month hold-out `MAPE < 8%`, beating Seasonal Naïve | Chronological split (45 train / 12 hold-out months); 80% / 95% bounds & What-If sensitivity |
| Delivery & Ethics | Lightweight interactive scorer (`< 1 MB`, ms latency) & 3-view dashboard | Live Streamlit Cloud app plus Chapter 8 checklist and 33-borough equity audit |

---

## 2. Dataset Description and Exploratory Data Audit

We use the public **London Fire Brigade Incident Records** released via London Datastore under the UK Open Government Licence v2.0/v3.0 (London Fire Brigade, 2026). The dataset combines two official releases (`2018–2023`, filtered from January 2022 onward, and `2024 onwards`) alongside the brigade's official `Metadata.xlsx` dictionary. It has zero overlap with any Pair Assignment or other Mini Project dataset in CCS4600. Table 2.1 summarises the source profile.

**Table 2.1 — Official Data Card**

| Attribute | Details |
| :--- | :--- |
| Source & Licence | London Datastore — LFB Incident Records (`data.london.gov.uk/dataset/london-fire-brigade-incident-records`), UK OGL v2.0 / v3.0 |
| Raw Files (`2022–2026`) | `LFB Incident data from 2018 - 2023.csv` (2022–2023 subset), `LFB Incident data from 2024 onwards.csv`, `Metadata.xlsx` |
| Raw Scale (`>= 2022`) | 649,409 rows × 39 columns; 0 duplicate `IncidentNumber` rows; 0 missing call dates |
| Projection Archive | `data/processed/lfb_monthly_57m.csv` — 57 complete months (`2022-01` to `2026-09`), 637,028 calls |
| Modelling Sample | `data/processed/lfb_modeling_40k.csv` — 40,000 stratified rows (`2024-01` to `2026-09`), 33.41% `SLA_Breach` |
| Target & Time Index | `SLA_Breach = 1` if `FirstPumpArriving_AttendanceTime > 360 s`; monthly index `DateOfCall` (`ym`) |
| Privacy (PDPA / UK GDPR) | 0 PII; residential exact coordinates and full postcodes officially redacted; 50 m rounded OS grid kept |

### Privacy and Quality Findings

To satisfy Malaysia's Personal Data Protection Act (PDPA 2010, amended 2024) and UK GDPR principles (UK GDPR, 2018), we checked identifier exposure directly on the raw records. No names, phone numbers, or caller details exist in the public release. Residential dwellings (61.3% of 2024+ rows, 243,908 incidents) show 100.0% official redaction on `Postcode_full`, `Latitude`, `Longitude`, `Easting_m`, and `Northing_m`, compared with 0.8% missing on non-dwelling sites. Only 50 m rounded Ordnance Survey grid coordinates (`Easting_rounded`, `Northing_rounded`), which are 100% populated, enter our pipeline. We also flagged 380,908 zero or missing `UPRN` placeholder values in `outputs/tables/p0_quality_summary.csv` and excluded `UPRN` from modelling.

Three additional quality checks shaped downstream design:

- **Incomplete trailing month:** Raw data for `2026-10` ends on 30 October (missing 31 October). Keeping it would create a false drop at the end of the series, so we truncated the archive to `2026-09`, leaving 57 complete months with zero gaps. July–August demand averages 12,322 calls/month versus 9,484 in February—a 1.30× summer peak—with a smaller November Bonfire Night rise.
- **Attendance time completeness and tail values:** `FirstPumpArriving_AttendanceTime` is missing in 5.23% of 2024+ rows (20,804 incidents: 11.47% of Special Service calls versus 1.18% of fires), with zero invalid values `<= 0 s`. The median response is 310 s (IQR 153 s, max 1,200 s). We retained the 13,344 upper-IQR delays (> 624 s) because slow turnouts are genuine operational events rather than typing errors; Section 4.1 confirms this with `IsolationForest`.
- **Geographic and dispatch gaps:** Outer London records a 40.56% breach rate (332 s median) versus 25.74% in Inner London (289 s median), ranging from 53.45% in Hillingdon to 18.54% in Kensington and Chelsea (2.88×). Figure 2.1 shows all 33 boroughs, and Figure 2.2 highlights the +39.0 percentage point jump associated with cross-station dispatch in the 40,000-row sample (22.11% home-station vs 61.16% cross-station).

![33-borough 6-minute SLA breach disparity showing Outer London up to 2.88x higher than Inner London.](../../outputs/figures/p0_borough_sla_disparity.png)

*Fig. 2.1 — Six-minute SLA breach rate across all 33 London boroughs (`p0_borough_sla_disparity.png`).*

![Cross-station dispatch lifts 6-minute SLA breach rate from 22.1% to 61.2% in the 40k stratified sample.](../../outputs/figures/p0_cross_station_impact.png)

*Fig. 2.2 — Impact of cross-station dispatch on 6-minute SLA breaches in the 40,000-row sample (`p0_cross_station_impact.png`).*

---

## 3. Zero-Leakage Data Preparation and 80/20 Contract

All cleaning and freezing steps live in `src/preprocess.py` and `notebooks/01_eda_and_preprocessing.ipynb`, following our course pipeline rules (`Pedregosa et al., 2011`). Because sampling before aggregation would distort monthly demand totals, we first aggregated all 637,028 valid calls across the 57 complete months into `lfb_monthly_57m.csv`. Only then did we build the classification table from `2024-01` to `2026-09` records with valid attendance times, taking a deterministic stratified sample of 40,000 rows (`seed = 42`) across `ym × SLA_Breach` strata. The exported CSV (`8.6 MB`) stays compact for Google Colab and keeps real `NaN` values intact so imputers fit only inside cross-validation folds.

### Post-Arrival Leakage Exclusion

A common pitfall in emergency-service datasets is feeding post-outcome fields into a dispatch model. Table 3.1 lists all 16 columns excluded via `data/processed/schema_config.json`. Two helper columns stay in `lfb_modeling_40k.csv` strictly outside the modelling feature sets: `overview_incident_group` powers View 1 historical filtering in the dashboard, and `leak_demo_pump_minutes` supports the controlled leakage test in Section 4.1.

**Table 3.1 — Excluded Post-Arrival and Helper Columns (`schema_config.json`)**

| Excluded Column(s) | Reason for Exclusion |
| :--- | :--- |
| `FirstPumpArriving_AttendanceTime`, `attendance_time_sec` | Direct source of the target label (`> 360 s`); `attendance_time_sec` used only for Overview KPI and IQR audit |
| `StopCodeDescription`, `IncidentGroup`, `overview_incident_group`, `SpecialServiceType` | Post-arrival confirmed classification; `overview_incident_group` restricted to View 1 filter only |
| `SecondPumpArriving_AttendanceTime`, `SecondPumpArriving_DeployedFromStation` | Backup mobilisation outcomes unknown at initial dispatch |
| `NumStationsWithPumpsAttending`, `NumPumpsAttending`, `PumpCount` | Final attendance scale determined after incident closure |
| `PumpMinutesRounded`, `PumpMinutesRounding`, `Notional Cost (£)`, `leak_demo_pump_minutes` | Post-closure duration and financial settlement (`leak_demo_pump_minutes` isolated for Section 4.1 check only) |
| `NumCalls` | Cumulative caller count accrued while an incident unfolds |

### Frozen 80/20 Split, Feature Engineering, and Pipeline Guardrails

Before any modelling, `data/processed/split_indices.json` freezes an 80/20 stratified split (`random_state = 42`): **32,000 training rows** assigned to five fixed stratified folds (6,400 rows each) and **8,000 locked hold-out test rows**. Every baseline comparison (Sections 4.1–4.2), improvement experiment, tuning search, and threshold sweep (Section 4.3) shares those exact five folds. The 8,000-row test set remains untouched until the single final evaluation (Section 4.4) and spatial fairness audit (Section 7.3).

We added deterministic row-level features that require no target access: cyclical encodings (`sin_hour`, `cos_hour`, `sin_month`, `cos_month`), `is_weekend`, meteorological `uk_season`, and `area_type` (14 ONS Inner London vs 19 Outer London boroughs). Straight-line `dist_to_station_km` measures distance from each incident's 50 m grid to its station ground's median coordinates, estimated strictly from the 32,000 training rows—never touching target labels or the 8,000 test rows.

Because `is_cross_station` is known at dispatch allocation rather than initial call intake, we publish two locked feature lists: **Call-Time** (19 columns, excluding `is_cross_station`) and **Dispatch-Time** (20 columns, adding `is_cross_station` from `dispatch_only_cols`). In `ColumnTransformer` pipelines, downstream modules must union `numeric_cols` and `dispatch_only_cols` so `is_cross_station` is never dropped silently. Zero global imputation, scaling, encoding, feature selection, or SMOTE runs in `src/preprocess.py`; all statistical transforms fit strictly inside `scikit-learn` or `imbalanced-learn` pipelines within each fold.

---

**References for Sections 1–3**

London Fire Brigade. (2026). *London Fire Brigade incident records* [Data set]. London Datastore, Greater London Authority. https://data.london.gov.uk/dataset/london-fire-brigade-incident-records

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*(85), 2825–2830. https://www.jmlr.org/papers/v12/pedregosa11a.html

Personal Data Protection Act 2010 (Act 709) (Malaysia), as amended by the Personal Data Protection (Amendment) Act 2024 (Act A1727). https://lom.agc.gov.my

UK General Data Protection Regulation (UK GDPR), retained Regulation (EU) 2016/679, Data Protection Act 2018. https://www.legislation.gov.uk/ukpga/2018/12

---

**Appendix — AI Tools Statement (CHEN SHUAIPENG, M1)**

I used an AI coding assistant (Antigravity / Gemini) to help scaffold the GitHub repository structure, draft and verify `src/preprocess.py` and `notebooks/01_eda_and_preprocessing.ipynb`, automate pull-request checks and issue tracking, and polish the wording of Sections 1–3 from verified project outputs. I verified all counts, schema definitions, leakage exclusions, and generated figures directly against the official LFB files and frozen contracts in `data/processed/`.

# Official Data Card — London Fire Brigade (LFB) Incident Records (V2 SSOT)

> **Owner:** M1 — CHEN SHUAIPENG (`228163`, `@228163-Leo`) · **Issues:** `#2`, `#3`  
> **Status:** Aligned to V2 verified audit (re-verified automatically upon running `src/preprocess.py` & `notebooks/01_eda_and_preprocessing.ipynb`).

## 1. Provenance & Eligibility
- **Dataset:** London Fire Brigade Incident Records
- **Publisher:** London Fire Brigade (LFB) via London Datastore, Greater London Authority
- **Official URL:** https://data.london.gov.uk/dataset/london-fire-brigade-incident-records
- **License:** UK Open Government Licence v2.0 / v3.0 (public, citable)
- **Source Files:** `LFB Incident data from 2018 - 2023` (2022–2023 subset) + `LFB Incident data from 2024 onwards` + `Metadata.xlsx`
- **Uniqueness:** Brand-new public dataset — zero overlap with any group member's Pair Assignment, lecture examples (Titanic), or hands-on labs (Online Retail, Groceries, Bank Marketing).

## 2. Scale, Time Scope & Frozen Contracts
| Asset | Scope / Size | Role |
| :--- | :--- | :--- |
| Combined Raw Archive (`2022–2026`, local `data/raw/`) | `649,409 rows × 39 cols` (`0` dupes, `0` missing dates) | Official raw baseline (`git-ignored`, >150 MB) |
| `data/processed/lfb_monthly_57m.csv` | `57` complete months (`2022-01`..`2026-09`, `637,028` calls; trailing incomplete `2026-10` ending Oct 30 truncated) | Full-population monthly series for M4 PAN Projection (`#13–#16`) & M5 SHENG Overview (`#17`) |
| `data/processed/lfb_modeling_40k.csv` | `40,000` stratified rows (`2024-01`..`2026-09`, `<10 MB`) | Unified ML table for M2 PING (`#5–#8`), M3 LI (`#9–#12`), M5 SHENG (`#17–#19`) |
| `data/processed/split_indices.json` | `32,000` Train (`80%`, with fixed 5-Fold `fold_id`) + `8,000` Hold-out Test (`20%`), `seed=42` | Enforces identical CV folds and single-touch test isolation |
| `data/processed/schema_config.json` | Locked column groups (`numeric`, `low_card_cat`, `high_card_cat`, `dispatch_only`, `overview_only`, `leakage_demo`, `forbidden`) | Prevents schema drift and leakage across all 5 members |

## 3. Verified Data-Quality & Operational Findings
- **GDPR Structural Redaction (PDPA 2010/2024 Compliant — 0 PII):** Residential dwellings (`61.30%`, `243,908` rows) have `100.00%` officially redacted/missing `Postcode_full`, `Latitude/Longitude`, and exact `Easting/Northing` (vs `0.80%` non-dwellings). 50 m rounded coordinates (`Easting_rounded`, `Northing_rounded`) are `100%` complete; `UPRN` placeholders are audited during cleaning (`src/preprocess.py`).
- **Attendance Time Quality (`2024+`):** `FirstPumpArriving_AttendanceTime` has `5.23%` missing (`20,804` rows — Special Service `11.47%` vs Fire `1.18%`), `0` invalid `<=0s` rows; median `310s` (`Q1=241s`, `Q3=394s`, `IQR=153s`, `max=1200s`); `13,344` upper IQR outliers (`>624s`) retained as true emergency delays and audited with `IsolationForest` (*Anomaly ≠ Error*).
- **Statutory SLA Target (`SLA_Breach`):** `FirstPumpArriving_AttendanceTime > 360s` (`33.49%` positive in `2024–2026` valid rows; `32.06%` across `2022–2026`).
- **Key Operational Drivers:**
  - False Alarms account for `45.71%` of `2024+` calls (`£87.04M` notional cost = `37.84%` of `£230.0M` total; Automatic Fire Alarms `AFA` alone = `35.29%`).
  - Cross-station dispatch (`is_cross_station = 1`, `28.64%` of calls) lifts 6-min SLA breach rate from `21.66%` to `61.03%` (`+39.4 pp`).
  - **Seasonality (57 mo):** Jul–Aug peak (`12,322/mo`) vs Feb trough (`9,484/mo`) = `1.30×` cycle + Nov fireworks bump.
  - **Spatial Equity Gap (Ch 8):** Outer London `40.56%` breach (`332s` median) vs Inner London `25.74%` (`289s` median); borough extremes: Hillingdon `53.45%` vs Kensington & Chelsea `18.54%` (`2.88×`).

## 4. Strict Leakage Exclusion Boundary
| Forbidden Column(s) | Reason for Exclusion |
| :--- | :--- |
| `FirstPumpArriving_AttendanceTime` | Target definition source only (`SLA_Breach = t > 360`), never an input feature |
| `StopCodeDescription`, `IncidentGroup`, `SpecialServiceType` | Post-arrival confirmed incident classification (`overview_incident_group` kept strictly for View 1 filtering, banned from ML) |
| `SecondPumpArriving_AttendanceTime`, `SecondPumpArriving_DeployedFromStation` | Post-arrival backup mobilisation outcomes |
| `NumStationsWithPumpsAttending`, `NumPumpsAttending`, `PumpCount` | Post-incident scale & actual attendance counts |
| `PumpMinutesRounded`, `Notional Cost (£)` | Post-closure duration and financial settlement (`leak_demo_pump_minutes` isolated strictly for Issue #5 leakage check) |
| `NumCalls` | Cumulative caller count accrued during incident progression (post-call leakage) |

- **Transparent Dual Reporting (`is_cross_station`):** `is_cross_station` (`FirstPumpArriving_DeployedFromStation != IncidentStationGround`) is known at dispatch allocation time (not pre-allocation call intake). Both **Call-Time** (19 cols, without `is_cross_station`) and **Dispatch-Time** (20 cols, with `is_cross_station`) sets are reported transparently. In `schema_config.json`, `is_cross_station` is stored in `dispatch_only_cols` (separate from Call-Time `numeric_cols`), so Dispatch-Time `ColumnTransformer` pipelines MUST explicitly union `numeric_cols` + `dispatch_only_cols`.

# CCS4600 Mini Project (Group 07) — Colab & Coding Standards (V2 SSOT)

All 5 members MUST follow these rules so every notebook matches **CCS4600 Exercise & Lab** idioms (`Act3-Chapter4-Part2`, `CCS4600_Ch5Lab`, `CCS4600_Ch5bLab`, `Activity 2 Matplotlib`) and passes Google Colab **Runtime → Run all** cleanly.

## 1. Mandatory Notebook Header & Reproducibility
- **Cell 0 (Markdown):** Project title, Module & Issue IDs (e.g., `Issues #5–#8`), Member Name, Matric No., Role, and input/output summary.
- **Cell 1 (Code):** Quiet `!pip -q install ...` for non-default Colab packages + standard imports + fixed seed:
  ```python
  RANDOM_STATE = 42
  np.random.seed(RANDOM_STATE)
  ```
- **Cell 2 (Code — Dual-Mode Loader):** Always support both local execution and Google Colab via GitHub Raw URL:
  ```python
  from pathlib import Path
  import json, urllib.request, pandas as pd

  GITHUB_RAW_BASE = "https://raw.githubusercontent.com/228163-Leo/CCS4600-Mini-Project-Group7-LFB/main"
  LOCAL_ROOT = Path("..") if Path("../data/processed").exists() else Path(".")

  def load_csv(rel_path: str) -> pd.DataFrame:
      local_file = LOCAL_ROOT / rel_path
      if local_file.exists():
          return pd.read_csv(local_file)
      return pd.read_csv(f"{GITHUB_RAW_BASE}/{rel_path}")

  def load_json(rel_path: str) -> dict:
      local_file = LOCAL_ROOT / rel_path
      if local_file.exists():
          return json.loads(local_file.read_text(encoding="utf-8"))
      with urllib.request.urlopen(f"{GITHUB_RAW_BASE}/{rel_path}") as resp:
          return json.loads(resp.read().decode("utf-8"))
  ```

## 2. Anti-Leakage & 80/20 Hold-Out Discipline (Ch 4 & Ch 7 Red Lines)
1. **Never overwrite raw DataFrames**: always operate on `df = raw.copy()`.
2. **Never feed `forbidden_cols` or `overview_only_cols` into any real model**:
   - Strictly banned: `FirstPumpArriving_AttendanceTime`, `StopCodeDescription`, `IncidentGroup` (`overview_incident_group`), `SpecialServiceType`, `SecondPump*`, `NumStations*`, `NumPumps*`, `PumpCount`, `PumpMinutesRounded`, `Notional Cost (£)`, `NumCalls`, and `leak_demo_pump_minutes` (allowed ONLY inside M2 PING's isolated Issue #5 leakage comparison cell).
3. **Never fit statistical preprocessing before splitting**: ALL imputers (`SimpleImputer`), scalers (`StandardScaler`), encoders (`OneHotEncoder(handle_unknown="ignore")`, `TargetEncoder(random_state=42)`), feature selectors (`SelectKBest`, `RFE`, `SelectFromModel`, `PCA`), and resamplers (`SMOTE`) MUST reside inside `sklearn.pipeline.Pipeline` or `imblearn.pipeline.Pipeline`.
4. **Strict 80/20 & Fixed 5-Fold Freeze**:
   - Load `data/processed/split_indices.json` (`train_idx` = 32,000 rows, `test_idx` = 8,000 rows, `cv_folds` = 0..4 on `train_idx`).
   - Build identical fold tuples: `cv_splits = [(np.where(folds != k)[0], np.where(folds == k)[0]) for k in range(5)]`.
   - **M2 (PING) and M3 (LI) MUST NEVER touch `test_idx` during model comparison, hyperparameter tuning, feature selection, or threshold optimization.** `test_idx` is evaluated **EXACTLY ONCE** at the end of Issue #11 and audited for spatial fairness in Issue #19.
5. **Dispatch-Time `ColumnTransformer` Guardrail (Never Silently Drop `is_cross_station`)**:
   - In frozen `data/processed/schema_config.json`, `is_cross_station` is stored in `dispatch_only_cols` (separate from Call-Time `numeric_cols`).
   - Whenever building a `ColumnTransformer(remainder="drop")` for `dispatch_time_features` (20 columns), you **MUST** union `dispatch_only_cols` into the numeric branch and assert full feature coverage:
     ```python
     numeric_pool = set(schema["numeric_cols"]) | set(schema.get("dispatch_only_cols", []))
     num_cols = [c for c in feature_cols if c in numeric_pool]
     low_cols = [c for c in feature_cols if c in schema["low_card_cat_cols"]]
     high_cols = [c for c in feature_cols if c in schema["high_card_cat_cols"]]
     assert set(num_cols + low_cols + high_cols) == set(feature_cols), "Column silently dropped!"
     ```

## 3. File Prefix Isolation (Zero Merge Conflicts)
| Member | Prefix | Owned Notebook(s) | Owned Outputs |
| :--- | :---: | :--- | :--- |
| M1 CHEN (`#1–#4`) | `p0_` | `00_colab_template.ipynb`, `01_eda_and_preprocessing.ipynb` | `outputs/*/p0_*`, `data/processed/*` |
| M2 PING (`#5–#8`) | `m1_` | `02a_ch6_baseline_models.ipynb` | `outputs/*/m1_*` |
| M3 LI (`#9–#12`) | `m2_` | `02b_ch7_experiments_shap.ipynb` | `outputs/*/m2_*`, `models/*` |
| M4 PAN (`#13–#16`) | `ts_` | `03_projection_whatif.ipynb` | `outputs/*/ts_*` |
| M5 SHENG (`#17–#20`) | `db_` | `04_ch8_fairness_audit.ipynb`, `dashboard/app.py` | `outputs/*/db_*`, `dashboard/*` |

## 4. Visualization & Evaluation Standards (Lab-Aligned)
- **Classification metrics (never Accuracy alone!)**: report `ROC-AUC`, `PR-AUC (Average Precision)`, `F1`, `Recall`, `Precision`, `MCC`, `Brier Score`, and confusion matrix.
- **Charts**: one key finding per chart stated directly in the title; Okabe-Ito color-blind safe palette (`#0072B2`, `#D55E00`, `#009E73`, `#E69F00`, `#CC79A7`, `#999999`); no 3D charts; remove top/right spines; sort bars by value; save at **300 DPI** (`plt.tight_layout(); plt.savefig(..., dpi=300, bbox_inches="tight")`).
- **Academic Integrity**: every notebook must be saved with all outputs visible; every report draft in `docs/report_drafts/` must be human-written in original English (Turnitin Similarity `< 20%` and AI writing `< 20%`).

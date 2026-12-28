"""
CCS4600 Mini Project (Group 07) — Zero-Leakage Ch 4 Preprocessing & Contract Freeze
Owner: M1 CHEN SHUAIPENG (228163) · Issue #3

Reads official LFB raw CSV/XLSX files from `data/raw/` (git-ignored) and exports
the 4 frozen V2 contract files into `data/processed/`:
  1. lfb_monthly_57m.csv   (2022-01..2026-09 full-population 57 complete months)
  2. lfb_modeling_40k.csv  (2024-01..2026-09 stratified 40,000 rows, zero global imputation)
  3. split_indices.json    (80% Train 32,000 w/ fixed 5-Fold fold_id + 20% Hold-out Test 8,000)
  4. schema_config.json    (locked feature groups, overview-only, leakage-demo & forbidden lists)
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd

RANDOM_STATE = 42
SLA_THRESHOLD_SEC = 360
SAMPLE_SIZE = 40_000
TS_START_YM = "2022-01"
ML_START_YM = "2024-01"

# Official ONS / GLA Inner London Boroughs (14 boroughs)
INNER_LONDON_BOROUGHS = {
    "CAMDEN",
    "CITY OF LONDON",
    "GREENWICH",
    "HACKNEY",
    "HAMMERSMITH AND FULHAM",
    "ISLINGTON",
    "KENSINGTON AND CHELSEA",
    "LAMBETH",
    "LEWISHAM",
    "NEWHAM",
    "SOUTHWARK",
    "TOWER HAMLETS",
    "WANDSWORTH",
    "WESTMINSTER",
}

# UK seasonal mapping (meteorological seasons)
MONTH_TO_SEASON = {
    12: "Winter", 1: "Winter", 2: "Winter",
    3: "Spring", 4: "Spring", 5: "Spring",
    6: "Summer", 7: "Summer", 8: "Summer",
    9: "Autumn", 10: "Autumn", 11: "Autumn",
}


def find_project_root(start: Path | None = None) -> Path:
    cur = (start or Path.cwd()).resolve()
    for candidate in [cur, cur.parent, cur.parent.parent]:
        if (candidate / "data" / "raw").exists():
            return candidate
    raise FileNotFoundError("Could not locate project root containing data/raw/.")


def load_raw_lfb(raw_dir: Path) -> pd.DataFrame:
    raw_files = sorted([
        p for p in raw_dir.iterdir()
        if p.suffix.lower() in {".csv", ".xlsx", ".xls"}
        and "metadata" not in p.name.lower()
    ])
    if not raw_files:
        raise FileNotFoundError(
            f"No LFB raw CSV/XLSX files found in {raw_dir}. "
            "Download 2018-2023 and 2024 onwards from London Datastore first."
        )
    frames = []
    for path in raw_files:
        print(f"[load_raw_lfb] Reading {path.name} ...")
        if path.suffix.lower() == ".csv":
            part = pd.read_csv(path, low_memory=False)
        else:
            part = pd.read_excel(path)
        part.columns = [str(c).strip() for c in part.columns]
        frames.append(part)
    raw = pd.concat(frames, ignore_index=True)
    print(f"[load_raw_lfb] Combined raw shape: {raw.shape}")
    return raw


def _first_present(df: pd.DataFrame, candidates: list[str]) -> str | None:
    for c in candidates:
        if c in df.columns:
            return c
    return None


def _stratified_sample_indices(strata: np.ndarray, n_sample: int, seed: int) -> np.ndarray:
    """Deterministic proportional stratified sampling (no external ML library required)."""
    rng = np.random.default_rng(seed)
    n_total = len(strata)
    if n_sample >= n_total:
        return np.arange(n_total)
    unique_vals, counts = np.unique(strata, return_counts=True)
    raw_alloc = counts * (n_sample / n_total)
    alloc = np.floor(raw_alloc).astype(int)
    # Guarantee at least 1 if stratum exists and distribute remaining by largest fractional remainder
    alloc = np.minimum(alloc, counts)
    remainder = n_sample - int(alloc.sum())
    if remainder > 0:
        frac = raw_alloc - alloc
        eligible = np.where(alloc < counts)[0]
        order = eligible[np.argsort(-frac[eligible])]
        alloc[order[:remainder]] += 1
    chosen = []
    for val, k in zip(unique_vals, alloc):
        if k <= 0:
            continue
        idx = np.where(strata == val)[0]
        chosen.append(rng.choice(idx, size=int(k), replace=False))
    return np.sort(np.concatenate(chosen))


def _stratified_train_test_split(row_ids: np.ndarray, y: np.ndarray, test_size: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Deterministic stratified train/test split returning sorted train_idx and test_idx."""
    rng = np.random.default_rng(seed)
    train_parts, test_parts = [], []
    for cls in np.unique(y):
        cls_ids = row_ids[y == cls].copy()
        rng.shuffle(cls_ids)
        n_test = int(round(len(cls_ids) * test_size))
        test_parts.append(cls_ids[:n_test])
        train_parts.append(cls_ids[n_test:])
    return np.sort(np.concatenate(train_parts)), np.sort(np.concatenate(test_parts))


def _stratified_kfold_labels(y: np.ndarray, n_splits: int, seed: int) -> np.ndarray:
    """Deterministic stratified k-fold assignment (0..n_splits-1) matching train_idx order."""
    rng = np.random.default_rng(seed)
    folds = np.zeros(len(y), dtype=int)
    for cls in np.unique(y):
        pos = np.where(y == cls)[0].copy()
        rng.shuffle(pos)
        for i, p in enumerate(pos):
            folds[p] = i % n_splits
    return folds


def run_preprocess(project_root: Path | None = None) -> dict:
    root = find_project_root(project_root)
    raw_dir = root / "data" / "raw"
    proc_dir = root / "data" / "processed"
    tab_dir = root / "outputs" / "tables"
    proc_dir.mkdir(parents=True, exist_ok=True)
    tab_dir.mkdir(parents=True, exist_ok=True)

    raw = load_raw_lfb(raw_dir)
    df = raw.copy()

    # Parse dates robustly and restrict to >= 2022-01-01
    df["DateOfCall_dt"] = pd.to_datetime(
        df["DateOfCall"], dayfirst=True, format="mixed", errors="coerce"
    )
    df = df.dropna(subset=["DateOfCall_dt"]).copy()
    df = df[df["DateOfCall_dt"] >= pd.Timestamp("2022-01-01")].copy()

    # Deduplicate by IncidentNumber if available
    n_before_dedup = len(df)
    if "IncidentNumber" in df.columns:
        df = df.drop_duplicates(subset=["IncidentNumber"], keep="first").copy()
    else:
        df = df.drop_duplicates().copy()
    n_dupes = n_before_dedup - len(df)

    # Detect and truncate incomplete trailing month (e.g., 2026-10 ending Oct 30)
    df["ym_period"] = df["DateOfCall_dt"].dt.to_period("M")
    df["ym"] = df["ym_period"].astype(str)
    last_period = df["ym_period"].max()
    last_date = df["DateOfCall_dt"].max()
    expected_month_end = last_period.end_time.normalize()
    if last_date.normalize() < expected_month_end:
        print(
            f"[run_preprocess] Truncating incomplete trailing month {last_period} "
            f"(ends {last_date.date()} < {expected_month_end.date()})."
        )
        df = df[df["ym_period"] < last_period].copy()

    df = df[df["ym"] >= TS_START_YM].copy()

    # Numeric target & cost parsing
    df["FirstPumpArriving_AttendanceTime"] = pd.to_numeric(
        df["FirstPumpArriving_AttendanceTime"], errors="coerce"
    )
    cost_col = _first_present(df, ["Notional Cost (£)", "NotionalCost", "Notional Cost"])
    if cost_col:
        df["_cost_gbp"] = pd.to_numeric(df[cost_col], errors="coerce").fillna(0.0)
    else:
        df["_cost_gbp"] = 0.0

    # GDPR structural redaction & UPRN audit summary
    prop_cat_col = _first_present(df, ["PropertyCategory"]) or "PropertyCategory"
    is_dwelling = df[prop_cat_col].astype(str).str.strip().str.lower().eq("dwelling")
    gdpr_check_cols = [c for c in ["Postcode_full", "Latitude", "Longitude", "Easting_m", "Northing_m"] if c in df.columns]
    gdpr_dwelling_missing_pct = {
        c: round(float(df.loc[is_dwelling, c].isna().mean() * 100), 2) for c in gdpr_check_cols
    }
    uprn_zero_or_placeholder = 0
    if "UPRN" in df.columns:
        uprn_num = pd.to_numeric(df["UPRN"], errors="coerce")
        uprn_zero_or_placeholder = int(((uprn_num == 0) | uprn_num.isna()).sum())

    # ---------- 1. Export full-population 57-month series (lfb_monthly_57m.csv) ----------
    inc_col = _first_present(df, ["IncidentGroup"])
    stop_col = _first_present(df, ["StopCodeDescription"])
    valid_att_mask = df["FirstPumpArriving_AttendanceTime"].notna() & (df["FirstPumpArriving_AttendanceTime"] > 0)
    df["_is_valid_att"] = valid_att_mask.astype(int)
    df["_is_breach"] = (valid_att_mask & (df["FirstPumpArriving_AttendanceTime"] > SLA_THRESHOLD_SEC)).astype(int)
    df["_is_fire"] = (df[inc_col].astype(str).str.lower() == "fire").astype(int) if inc_col else 0
    df["_is_fa"] = df[inc_col].astype(str).str.lower().str.contains("false alarm", na=False).astype(int) if inc_col else 0
    df["_is_afa"] = df[stop_col].astype(str).str.upper().str.contains("AFA", na=False).astype(int) if stop_col else 0
    df["_is_outdoor"] = df[prop_cat_col].astype(str).str.lower().str.contains("outdoor", na=False).astype(int)
    df["_fa_cost"] = np.where(df["_is_fa"] == 1, df["_cost_gbp"], 0.0)

    monthly_57m = (
        df.groupby("ym", as_index=False)
        .agg(
            total_calls=("ym", "size"),
            valid_att_cnt=("_is_valid_att", "sum"),
            sla_breach_cnt=("_is_breach", "sum"),
            median_sec=("FirstPumpArriving_AttendanceTime", "median"),
            fire_cnt=("_is_fire", "sum"),
            outdoor_cnt=("_is_outdoor", "sum"),
            false_alarm_cnt=("_is_fa", "sum"),
            afa_cnt=("_is_afa", "sum"),
            total_cost_gbp=("_cost_gbp", "sum"),
            fa_cost_gbp=("_fa_cost", "sum"),
        )
        .sort_values("ym")
        .reset_index(drop=True)
    )
    monthly_57m["sla_rate"] = (monthly_57m["sla_breach_cnt"] / monthly_57m["valid_att_cnt"]).round(4)
    monthly_57m["total_cost_gbp"] = monthly_57m["total_cost_gbp"].round(2)
    monthly_57m["fa_cost_gbp"] = monthly_57m["fa_cost_gbp"].round(2)
    monthly_57m.to_csv(proc_dir / "lfb_monthly_57m.csv", index=False)
    print(f"[run_preprocess] Saved lfb_monthly_57m.csv | months={len(monthly_57m)} ({monthly_57m['ym'].iloc[0]}..{monthly_57m['ym'].iloc[-1]})")

    # ---------- 2. Build 2024-01..2026-09 ML table (zero global imputation!) ----------
    ml_pool = df[(df["ym"] >= ML_START_YM) & valid_att_mask].copy()
    ml_pool["SLA_Breach"] = (ml_pool["FirstPumpArriving_AttendanceTime"] > SLA_THRESHOLD_SEC).astype(int)

    # Deterministic calendar & cyclical features (aligned with Ch 4 Session 2 Slide 13)
    ml_pool["hour"] = pd.to_numeric(ml_pool["HourOfCall"], errors="coerce").fillna(ml_pool["DateOfCall_dt"].dt.hour).astype(int)
    ml_pool["month"] = ml_pool["DateOfCall_dt"].dt.month.astype(int)
    ml_pool["day_of_week"] = ml_pool["DateOfCall_dt"].dt.dayofweek.astype(int)
    ml_pool["is_weekend"] = (ml_pool["day_of_week"] >= 5).astype(int)
    ml_pool["cal_year"] = ml_pool["DateOfCall_dt"].dt.year.astype(int)
    ml_pool["uk_season"] = ml_pool["month"].map(MONTH_TO_SEASON)
    ml_pool["sin_hour"] = np.sin(2 * np.pi * ml_pool["hour"] / 24.0).round(6)
    ml_pool["cos_hour"] = np.cos(2 * np.pi * ml_pool["hour"] / 24.0).round(6)
    ml_pool["sin_month"] = np.sin(2 * np.pi * ml_pool["month"] / 12.0).round(6)
    ml_pool["cos_month"] = np.cos(2 * np.pi * ml_pool["month"] / 12.0).round(6)

    # Spatial standardisation & Inner/Outer London grouping (for Ch 8 fairness)
    borough_col = _first_present(ml_pool, ["IncGeo_BoroughName", "BoroughName"])
    ml_pool["borough"] = ml_pool[borough_col].astype(str).str.strip().str.upper()
    ml_pool["area_type"] = np.where(ml_pool["borough"].isin(INNER_LONDON_BOROUGHS), "Inner London", "Outer London")

    # Dispatch-time allocation signal: cross-station mobilisation (reported transparently with & without)
    st_ground_col = _first_present(ml_pool, ["IncidentStationGround"])
    dep_st_col = _first_present(ml_pool, ["FirstPumpArriving_DeployedFromStation"])
    if st_ground_col and dep_st_col:
        g_norm = ml_pool[st_ground_col].astype(str).str.strip().str.upper()
        d_norm = ml_pool[dep_st_col].astype(str).str.strip().str.upper()
        ml_pool["is_cross_station"] = np.where(
            ml_pool[st_ground_col].isna() | ml_pool[dep_st_col].isna(),
            np.nan,
            (g_norm != d_norm).astype(float),
        )
    else:
        ml_pool["is_cross_station"] = 0.0

    # Clean column naming (preserve real missingness for Pipeline imputers!)
    rename_map = {
        "PropertyCategory": "property_category",
        "PropertyType": "property_type",
        "AddressQualifier": "address_qualifier",
        "Postcode_district": "postcode_district",
        "IncidentStationGround": "incident_station_ground",
        "Easting_rounded": "easting_rounded",
        "Northing_rounded": "northing_rounded",
    }
    for old, new in rename_map.items():
        if old in ml_pool.columns:
            ml_pool[new] = ml_pool[old]

    # Isolated helper columns (explicitly listed in forbidden_cols so NEVER fed to real models!)
    # (a) overview_incident_group -> ONLY for M5 SHENG View 1 sidebar filter (Issue #17)
    ml_pool["overview_incident_group"] = ml_pool[inc_col] if inc_col else "Unknown"
    # (b) leak_demo_pump_minutes -> ONLY for M2 PING controlled leakage ablation (Issue #5)
    pm_col = _first_present(ml_pool, ["PumpMinutesRounded", "PumpMinutesRounding"])
    if pm_col:
        ml_pool["leak_demo_pump_minutes"] = pd.to_numeric(ml_pool[pm_col], errors="coerce")
    else:
        ml_pool["leak_demo_pump_minutes"] = (ml_pool["FirstPumpArriving_AttendanceTime"] / 60.0).round(2)
    # (c) attendance_time_sec -> ONLY for M2 PING IQR/IsolationForest EDA & M5 Overview median sec (forbidden in ML!)
    ml_pool["attendance_time_sec"] = ml_pool["FirstPumpArriving_AttendanceTime"].astype(float)

    numeric_cols = [
        c for c in [
            "hour", "month", "day_of_week", "is_weekend",
            "sin_hour", "cos_hour", "sin_month", "cos_month",
            "easting_rounded", "northing_rounded",
        ]
        if c in ml_pool.columns
    ]
    low_card_cat_cols = [
        c for c in ["property_category", "area_type", "address_qualifier", "uk_season"]
        if c in ml_pool.columns
    ]
    high_card_cat_cols = [
        c for c in ["borough", "incident_station_ground", "property_type", "postcode_district"]
        if c in ml_pool.columns
    ]
    dispatch_only_cols = ["is_cross_station"]

    keep_cols = (
        ["ym", "cal_year"]
        + numeric_cols
        + low_card_cat_cols
        + high_card_cat_cols
        + dispatch_only_cols
        + ["SLA_Breach", "attendance_time_sec", "overview_incident_group", "leak_demo_pump_minutes"]
    )
    ml_clean = ml_pool[keep_cols].copy()

    # Stratified sampling to 40,000 rows preserving ym x SLA_Breach distribution
    if len(ml_clean) > SAMPLE_SIZE:
        strata = (ml_clean["ym"].astype(str) + "_" + ml_clean["SLA_Breach"].astype(str)).values
        sample_pos = _stratified_sample_indices(strata, SAMPLE_SIZE, RANDOM_STATE)
        ml_40k = ml_clean.iloc[sample_pos].reset_index(drop=True)
    else:
        ml_40k = ml_clean.reset_index(drop=True)

    ml_40k.insert(0, "row_id", np.arange(len(ml_40k)))

    # ---------- 3. Freeze 80% Train (32k + 5-Fold fold_id) & 20% Hold-out Test (8k) ----------
    train_idx, test_idx = _stratified_train_test_split(
        ml_40k["row_id"].values,
        ml_40k["SLA_Breach"].values,
        test_size=0.20,
        seed=RANDOM_STATE,
    )

    # Compute leak-free distance to incident_station_ground centroid using TRAIN rows ONLY
    if {"easting_rounded", "northing_rounded", "incident_station_ground"}.issubset(ml_40k.columns):
        train_slice = ml_40k.loc[train_idx]
        centroids = (
            train_slice.groupby("incident_station_ground")[["easting_rounded", "northing_rounded"]]
            .median()
            .rename(columns={"easting_rounded": "_st_e", "northing_rounded": "_st_n"})
        )
        global_e = float(train_slice["easting_rounded"].median())
        global_n = float(train_slice["northing_rounded"].median())
        merged_c = ml_40k[["incident_station_ground", "easting_rounded", "northing_rounded"]].merge(
            centroids, on="incident_station_ground", how="left"
        )
        st_e = merged_c["_st_e"].fillna(global_e)
        st_n = merged_c["_st_n"].fillna(global_n)
        ml_40k["dist_to_station_km"] = (
            np.hypot(merged_c["easting_rounded"] - st_e, merged_c["northing_rounded"] - st_n) / 1000.0
        ).round(3)
        numeric_cols.append("dist_to_station_km")

    y_train = ml_40k.loc[train_idx, "SLA_Breach"].values
    cv_folds = _stratified_kfold_labels(y_train, n_splits=5, seed=RANDOM_STATE)

    ml_40k.to_csv(proc_dir / "lfb_modeling_40k.csv", index=False)

    split_payload = {
        "random_state": RANDOM_STATE,
        "test_size": 0.20,
        "n_splits": 5,
        "train_idx": train_idx.tolist(),
        "test_idx": test_idx.tolist(),
        "cv_folds": cv_folds.tolist(),
    }
    (proc_dir / "split_indices.json").write_text(json.dumps(split_payload), encoding="utf-8")

    forbidden_cols = [
        "FirstPumpArriving_AttendanceTime",
        "attendance_time_sec",
        "StopCodeDescription",
        "IncidentGroup",
        "overview_incident_group",
        "SpecialServiceType",
        "SecondPumpArriving_AttendanceTime",
        "SecondPumpArriving_DeployedFromStation",
        "NumStationsWithPumpsAttending",
        "NumPumpsAttending",
        "PumpCount",
        "PumpMinutesRounded",
        "PumpMinutesRounding",
        "Notional Cost (£)",
        "NumCalls",
        "leak_demo_pump_minutes",
    ]
    call_time_features = numeric_cols + low_card_cat_cols + high_card_cat_cols
    dispatch_time_features = call_time_features + dispatch_only_cols

    schema_payload = {
        "id_col": "row_id",
        "time_col": "ym",
        "target_col": "SLA_Breach",
        "sla_threshold_sec": SLA_THRESHOLD_SEC,
        "numeric_cols": numeric_cols,
        "low_card_cat_cols": low_card_cat_cols,
        "high_card_cat_cols": high_card_cat_cols,
        "dispatch_only_cols": dispatch_only_cols,
        "call_time_features": call_time_features,
        "dispatch_time_features": dispatch_time_features,
        "fairness_group_cols": ["area_type", "borough"],
        "overview_only_cols": ["overview_incident_group", "attendance_time_sec"],
        "leakage_demo_col": "leak_demo_pump_minutes",
        "forbidden_cols": forbidden_cols,
    }
    (proc_dir / "schema_config.json").write_text(json.dumps(schema_payload, indent=2), encoding="utf-8")

    # Export p0_quality_summary.csv
    summary = pd.DataFrame([
        {"metric": "raw_rows_2022_plus", "value": int(n_before_dedup)},
        {"metric": "duplicates_removed", "value": int(n_dupes)},
        {"metric": "complete_months_57m", "value": int(len(monthly_57m))},
        {"metric": "full_57m_total_calls", "value": int(monthly_57m["total_calls"].sum())},
        {"metric": "ml_40k_rows", "value": int(len(ml_40k))},
        {"metric": "ml_40k_sla_breach_pct", "value": round(float(ml_40k["SLA_Breach"].mean() * 100), 2)},
        {"metric": "ml_40k_cross_station_pct", "value": round(float(ml_40k["is_cross_station"].mean() * 100), 2)},
        {"metric": "train_rows_80pct", "value": int(len(train_idx))},
        {"metric": "test_rows_20pct", "value": int(len(test_idx))},
        {"metric": "uprn_zero_or_missing", "value": int(uprn_zero_or_placeholder)},
    ])
    summary.to_csv(tab_dir / "p0_quality_summary.csv", index=False)

    print(
        f"[run_preprocess] Saved lfb_modeling_40k.csv ({len(ml_40k):,} rows, "
        f"{(proc_dir / 'lfb_modeling_40k.csv').stat().st_size / 1e6:.2f} MB) | "
        f"Train={len(train_idx):,}, Test={len(test_idx):,} | GDPR dwelling missing %: {gdpr_dwelling_missing_pct}"
    )
    return {"summary": summary, "gdpr_dwelling_missing_pct": gdpr_dwelling_missing_pct}


if __name__ == "__main__":
    run_preprocess()

"""
CCS4600 Data Mining Mini Project (Group 07) — London Fire Brigade (LFB)
Interactive 3-View Streamlit + Plotly Dashboard (Issues #17 & #18)

Author: SHENG JIAWEI (Matric: 226994 | GitHub: @226994-oss | Role: M5)
Stakeholder: Operations & Resource Planning Commander, London Fire Brigade (LFB)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import warnings

import joblib
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

# ---------------------------------------------------------------------------
# Page Config & Constants
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="LFB 6-Min SLA & Demand Analytics | CCS4600 Group 07",
    page_icon="🚒",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT = Path(__file__).resolve().parent.parent

# Okabe-Ito color-blind safe palette (CCS4600 Visualization Standard)
PALETTE = {
    "blue": "#0072B2",       # Inner London / Primary
    "orange": "#D55E00",     # Outer London / High Risk / Heatwave
    "green": "#009E73",      # Target / AFA Relief / Safe
    "yellow": "#E69F00",     # Elevated Warning / FA Share
    "purple": "#CC79A7",     # Secondary Accent
    "grey": "#6B7280",       # Neutral / Reference
    "light_grey": "#E5E7EB",
    "dark": "#111827",
}

# Frozen M4 PAN What-If Economic & Operational Anchors (2024-2026 regime)
AFA_SHARE_24_26 = 0.3522834          # 35.23% of 2024-2026 incidents are AFA
UNIT_FA_COST_GBP = 476.90            # Mean notional cost per false alarm (£)
CROSS_STATION_PENALTY_PP = 39.37     # 61.03% cross-station vs 21.66% home-station
ARCHIVE_FA_COST_24_26_M = 87.04      # Official 2024-2026 cumulative all-FA archive cost (£M)

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
UK_SEASON_BY_MONTH = {
    1: "Winter", 2: "Winter", 3: "Spring", 4: "Spring", 5: "Spring", 6: "Summer",
    7: "Summer", 8: "Summer", 9: "Autumn", 10: "Autumn", 11: "Autumn", 12: "Winter",
}

BOROUGH_SPECIAL_NAMES = {
    "CITY OF LONDON": "City of London",
    "HAMMERSMITH AND FULHAM": "Hammersmith & Fulham",
    "KENSINGTON AND CHELSEA": "Kensington & Chelsea",
    "BARKING AND DAGENHAM": "Barking & Dagenham",
    "KINGSTON UPON THAMES": "Kingston upon Thames",
    "RICHMOND UPON THAMES": "Richmond upon Thames",
}

SHAP_LABEL_MAP = {
    "is_cross_station": "Cross-Station Dispatch (0/1)",
    "dist_to_station_km": "Distance to Station Ground (km)",
    "postcode_district": "Postcode District (Target Enc.)",
    "property_type": "Property Type (Target Enc.)",
    "hour": "Hour of Call (0–23)",
    "incident_station_ground": "Station Ground (Target Enc.)",
    "northing_rounded": "OS Northing (50 m Grid)",
    "easting_rounded": "OS Easting (50 m Grid)",
    "borough": "London Borough (Target Enc.)",
    "cos_hour": "Hour Cyclical Cosine",
    "sin_hour": "Hour Cyclical Sine",
    "day_of_week": "Day of Week",
    "month": "Calendar Month",
    "cos_month": "Month Cyclical Cosine",
    "sin_month": "Month Cyclical Sine",
    "is_weekend": "Weekend Indicator",
    "area_type_Inner London": "Area Type: Inner London",
    "area_type_Outer London": "Area Type: Outer London",
    "property_category_Other Residential": "Property: Other Residential",
    "property_category_Non Residential": "Property: Non Residential",
    "property_category_Dwelling": "Property: Dwelling",
    "property_category_Outdoor": "Property: Outdoor",
    "address_qualifier_Correct incident location": "Address: Exact Incident Location",
}

# ---------------------------------------------------------------------------
# Custom CSS for Clean Academic / Executive UI
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.15rem;
        padding-bottom: 2.0rem;
    }
    .headline-banner {
        background: linear-gradient(90deg, #F8FAFC 0%, #EEF2FF 100%);
        border-left: 5px solid #0072B2;
        border-radius: 6px;
        padding: 0.85rem 1.1rem;
        margin-bottom: 1.0rem;
    }
    .headline-banner.orange {
        border-left-color: #D55E00;
        background: linear-gradient(90deg, #FFF7ED 0%, #F8FAFC 100%);
    }
    .headline-banner.green {
        border-left-color: #009E73;
        background: linear-gradient(90deg, #ECFDF5 0%, #F8FAFC 100%);
    }
    .headline-title {
        font-size: 1.25rem;
        font-weight: 700;
        color: #0F172A;
        margin: 0 0 0.2rem 0;
    }
    .headline-sub {
        font-size: 0.88rem;
        color: #475569;
        margin: 0;
    }
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 0.85rem 1.0rem;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        height: 100%;
    }
    .kpi-label {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.03em;
        color: #64748B;
        margin-bottom: 0.25rem;
    }
    .kpi-value {
        font-size: 1.65rem;
        font-weight: 700;
        color: #0F172A;
        line-height: 1.15;
    }
    .kpi-note {
        font-size: 0.76rem;
        color: #475569;
        margin-top: 0.3rem;
    }
    .alert-box {
        border-radius: 8px;
        padding: 0.85rem 1.0rem;
        margin-top: 0.5rem;
        font-size: 0.9rem;
    }
    .alert-high {
        background: #FEF2F2;
        border: 1px solid #FCA5A5;
        border-left: 5px solid #D55E00;
        color: #7F1D1D;
    }
    .alert-elevated {
        background: #FFFBEB;
        border: 1px solid #FCD34D;
        border-left: 5px solid #E69F00;
        color: #78350F;
    }
    .alert-low {
        background: #ECFDF5;
        border: 1px solid #6EE7B7;
        border-left: 5px solid #009E73;
        color: #064E3B;
    }
    .callout-strip {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 6px;
        padding: 0.7rem 0.95rem;
        font-size: 0.85rem;
        color: #334155;
        margin-top: 0.6rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def fmt_borough(name: str) -> str:
    return BOROUGH_SPECIAL_NAMES.get(str(name).upper(), str(name).title())


def clean_shap_feature(raw_name: str) -> str:
    stripped = raw_name
    for prefix in ("num__", "high__", "low__"):
        if stripped.startswith(prefix):
            stripped = stripped[len(prefix):]
            break
    if stripped in SHAP_LABEL_MAP:
        return SHAP_LABEL_MAP[stripped]
    return stripped.replace("_", " ").title()


def render_kpi_card(label: str, value: str, note: str, accent: str = "#0072B2") -> None:
    st.markdown(
        f"""
        <div class="kpi-card" style="border-top: 3px solid {accent};">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Cached Data & Model Loaders
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_csv_cached(rel_path: str) -> pd.DataFrame:
    return pd.read_csv(ROOT / rel_path)


@st.cache_data(show_spinner=False)
def load_json_cached(rel_path: str) -> dict:
    return json.loads((ROOT / rel_path).read_text(encoding="utf-8"))


@st.cache_resource(show_spinner=False)
def load_final_model():
    model_path = ROOT / "models" / "final_model.joblib"
    if not model_path.exists():
        return None, f"Model artifact missing at {model_path}"
    try:
        return joblib.load(model_path), None
    except Exception as exc:
        return None, str(exc)


@st.cache_data(show_spinner=False)
def build_lookup_tables(df_40k: pd.DataFrame) -> dict:
    """Precompute realistic station-ground and borough defaults for Live 999 Scorer."""
    borough_area = (
        df_40k.groupby("borough")["area_type"]
        .agg(lambda s: s.mode().iloc[0])
        .to_dict()
    )
    borough_stations = (
        df_40k.groupby("borough")["incident_station_ground"]
        .apply(lambda s: s.value_counts().index.tolist())
        .to_dict()
    )
    station_stats = (
        df_40k.groupby("incident_station_ground")
        .agg(
            easting_med=("easting_rounded", "median"),
            northing_med=("northing_rounded", "median"),
            dist_med=("dist_to_station_km", "median"),
            postcode_mode=("postcode_district", lambda s: s.mode().iloc[0]),
            addr_mode=("address_qualifier", lambda s: s.mode().iloc[0]),
            cross_rate=("is_cross_station", "mean"),
            breach_rate=("SLA_Breach", "mean"),
        )
        .to_dict(orient="index")
    )
    prop_cat_types = (
        df_40k.groupby("property_category")["property_type"]
        .apply(lambda s: s.value_counts().index.tolist())
        .to_dict()
    )
    return {
        "borough_area": borough_area,
        "borough_stations": borough_stations,
        "station_stats": station_stats,
        "prop_cat_types": prop_cat_types,
        "all_boroughs": sorted(df_40k["borough"].dropna().unique().tolist()),
        "all_prop_cats": df_40k["property_category"].value_counts().index.tolist(),
    }


# Load frozen upstream & M5 artifacts
df_40k = load_csv_cached("data/processed/lfb_modeling_40k.csv")
df_monthly = load_csv_cached("data/processed/lfb_monthly_57m.csv")
schema = load_json_cached("data/processed/schema_config.json")
meta = load_json_cached("models/model_metadata.json")
df_exp = load_csv_cached("outputs/tables/m2_experiment_log.csv")
df_eff = load_csv_cached("outputs/tables/m2_efficiency_table.csv")
df_shap = load_csv_cached("outputs/tables/m2_shap_summary.csv")
df_ts_err = load_csv_cached("outputs/tables/ts_error_summary.csv")
df_ts_val = load_csv_cached("outputs/tables/ts_validation_12m.csv")
df_ts_fc = load_csv_cached("outputs/tables/ts_forecast_whatif.csv")
df_fair = load_csv_cached("outputs/tables/db_fairness_by_borough.csv")
df_ch8 = load_csv_cached("outputs/tables/db_ch8_checklist.csv")
lookups = build_lookup_tables(df_40k)
final_model, model_err = load_final_model()

# Pre-parse calendar year in monthly series
df_monthly = df_monthly.copy()
df_monthly["year"] = df_monthly["ym"].str.slice(0, 4).astype(int)
df_monthly["fa_share_pct"] = (df_monthly["false_alarm_cnt"] / df_monthly["total_calls"]) * 100.0
df_monthly["afa_share_pct"] = (df_monthly["afa_cnt"] / df_monthly["total_calls"]) * 100.0

# ---------------------------------------------------------------------------
# Global Sidebar Filters (Live Across Views)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🚒 LFB Analytics Controls")
    st.caption("UPM CCS4600 · Group 07 · Stakeholder: LFB Operations & Resource Planning Commander")
    st.divider()

    year_range = st.slider(
        "Year Range (Historical Window)",
        min_value=2022,
        max_value=2026,
        value=(2022, 2026),
        step=1,
        help="Filters the 57-month trend (2022–2026) and the 2024–2026 borough sample in View 1.",
    )

    area_filter = st.radio(
        "London Area Scope",
        options=["All 33 Boroughs", "Inner London", "Outer London"],
        index=0,
    )

    if area_filter == "All 33 Boroughs":
        available_boroughs = lookups["all_boroughs"]
    else:
        available_boroughs = [
            b for b in lookups["all_boroughs"] if lookups["borough_area"].get(b) == area_filter
        ]

    selected_boroughs = st.multiselect(
        "Specific Boroughs (optional)",
        options=available_boroughs,
        default=[],
        format_func=fmt_borough,
        placeholder="All boroughs in selected area",
    )

    st.markdown("**Incident Group (View 1 Historical Only)**")
    all_inc_groups = ["Fire", "False Alarm", "Special Service"]
    selected_inc_groups = st.multiselect(
        "Incident Group Filter",
        options=all_inc_groups,
        default=all_inc_groups,
        label_visibility="collapsed",
    )
    st.caption(
        "Uses `overview_incident_group` strictly for View 1 historical filtering — "
        "**never** passed to `final_model.joblib` in View 2."
    )

    st.divider()
    st.markdown("**View 3 · What-If Simulator**")
    whatif_scenario = st.selectbox(
        "Active Scenario Overlay",
        options=[
            "Compare All Scenarios",
            "AFA Call-Screening",
            "Summer Heatwave (+20% Jun–Aug)",
            "Baseline SARIMA Only",
        ],
        index=0,
    )
    afa_cut_pct = st.slider(
        "AFA Call-Screening Cut (%)",
        min_value=0,
        max_value=40,
        value=25,
        step=1,
        format="%d%%",
        help="Dynamically recalculates View 3 freed dispatches, £ notional savings, and SLA relief band.",
    )

    st.divider()
    st.caption(
        "**Governance Notice:** Human-in-the-loop decision support only. "
        "Zero PII (50 m rounded OS grid). Threshold: `p > 0.495`."
    )

# Apply sidebar filters to View 1 dataframes
monthly_filt = df_monthly[
    (df_monthly["year"] >= year_range[0]) & (df_monthly["year"] <= year_range[1])
].copy()

ml_year_low = max(2024, year_range[0])
ml_year_high = max(2024, year_range[1])
df_40k_filt = df_40k[
    (df_40k["cal_year"] >= ml_year_low) & (df_40k["cal_year"] <= ml_year_high)
].copy()
if area_filter != "All 33 Boroughs":
    df_40k_filt = df_40k_filt[df_40k_filt["area_type"] == area_filter]
if selected_boroughs:
    df_40k_filt = df_40k_filt[df_40k_filt["borough"].isin(selected_boroughs)]
if selected_inc_groups and set(selected_inc_groups) != set(all_inc_groups):
    df_40k_filt = df_40k_filt[df_40k_filt["overview_incident_group"].isin(selected_inc_groups)]
elif not selected_inc_groups:
    df_40k_filt = df_40k_filt.iloc[0:0]

# ---------------------------------------------------------------------------
# App Header & 3-View Navigation Tabs
# ---------------------------------------------------------------------------
st.markdown(
    "## 🚒 London Fire Brigade: 6-Min SLA-Breach Prediction & Demand Projection"
)
st.caption(
    "CCS4600 Data Mining Mini Project (Group 07) · Frozen 57-Month Archive (637,028 Calls) · "
    "Tuned LightGBM (`0.99 MB`, `8.09 ms/call`) · SARIMA 12-Month Projection (`5.56%` MAPE)"
)

tab1, tab2, tab3 = st.tabs(
    [
        "📊 View 1 · Operational Overview",
        "🎯 View 2 · Prediction & Ch 8 Fairness",
        "📈 View 3 · Projection & What-If",
    ]
)

# ===========================================================================
# VIEW 1 · OPERATIONAL OVERVIEW
# ===========================================================================
with tab1:
    st.markdown(
        """
        <div class="headline-banner orange">
            <div class="headline-title">Outer London Breaches 6-Min SLA: 40.6% vs 25.7% Inner — False Alarms (45.7%, £87.0M) Drive Cross-Station Strain</div>
            <div class="headline-sub">
                Full 57-month archive (2022-01 to 2026-09) paired with 40,000 stratified 2024–2026 records.
                Sidebar Year Range, Area/Borough, and Incident Group filters update charts below live.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Top-left 4 KPI cards
    k1, k2, k3, k4 = st.columns(4)

    full_calls_sel = int(monthly_filt["total_calls"].sum()) if len(monthly_filt) else 0
    fa_cost_sel_m = float(monthly_filt["fa_cost_gbp"].sum()) / 1e6 if len(monthly_filt) else 0.0
    sample_calls_sel = int(len(df_40k_filt))
    is_full_geo_inc = (
        area_filter == "All 33 Boroughs"
        and len(selected_boroughs) == 0
        and len(selected_inc_groups) == 3
    )

    if sample_calls_sel > 0:
        sla_pct_sel = float(df_40k_filt["SLA_Breach"].mean()) * 100.0
        med_sec_sel = float(df_40k_filt["attendance_time_sec"].median())
        cross_pct_sel = float(df_40k_filt["is_cross_station"].mean()) * 100.0
    else:
        sla_pct_sel, med_sec_sel, cross_pct_sel = float("nan"), float("nan"), float("nan")

    with k1:
        if is_full_geo_inc:
            render_kpi_card(
                "Total Calls (Selected Years)",
                f"{full_calls_sel:,}",
                f"{len(monthly_filt)} complete months ({year_range[0]}–{year_range[1]}) · 40k sample: {sample_calls_sel:,}",
                accent=PALETTE["blue"],
            )
        else:
            render_kpi_card(
                "Filtered Sample Calls",
                f"{sample_calls_sel:,}",
                f"Subset of 40k (2024–2026) · Full {year_range[0]}–{year_range[1]} London total: {full_calls_sel:,}",
                accent=PALETTE["blue"],
            )

    with k2:
        val_sla = f"{sla_pct_sel:.1f}%" if pd.notna(sla_pct_sel) else "N/A"
        render_kpi_card(
            "6-Min SLA Breach Rate",
            val_sla,
            f"Statutory target: <= 360 s · Cross-station share: {cross_pct_sel:.1f}%" if pd.notna(cross_pct_sel) else "No rows match filter",
            accent=PALETTE["orange"],
        )

    with k3:
        render_kpi_card(
            "False Alarm Cost (2024–2026 All-FA)",
            f"£{ARCHIVE_FA_COST_24_26_M:.1f}M",
            f"2024–2026 cumulative all-FA archive · {year_range[0]}–{year_range[1]} ({len(monthly_filt)}m): £{fa_cost_sel_m:.1f}M",
            accent=PALETTE["yellow"],
        )

    with k4:
        val_med = f"{med_sec_sel:.0f} s" if pd.notna(med_sec_sel) else "N/A"
        delta_vs_360 = f"{med_sec_sel - 360:+.0f} s vs 360 s SLA" if pd.notna(med_sec_sel) else "No rows match filter"
        render_kpi_card(
            "Median Attendance Time",
            val_med,
            f"{delta_vs_360} · Outer 332 s vs Inner 289 s",
            accent=PALETTE["green"],
        )

    st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)

    # Main 2-column charts
    c_left, c_right = st.columns([1.08, 1.0], gap="medium")

    with c_left:
        st.subheader("33-Borough 6-Min SLA Breach Disparity (0-Based, Sorted)")
        if len(df_40k_filt) == 0:
            st.warning("No incidents match the current sidebar filter combination.")
        else:
            boro_agg = (
                df_40k_filt.groupby(["borough", "area_type"], as_index=False)
                .agg(
                    calls=("SLA_Breach", "size"),
                    breach_rate=("SLA_Breach", "mean"),
                    median_sec=("attendance_time_sec", "median"),
                    cross_rate=("is_cross_station", "mean"),
                )
            )
            boro_agg["breach_pct"] = boro_agg["breach_rate"] * 100.0
            boro_agg["cross_pct"] = boro_agg["cross_rate"] * 100.0
            boro_agg["borough_label"] = boro_agg["borough"].apply(fmt_borough)
            boro_agg = boro_agg.sort_values("breach_pct", ascending=True)

            london_mean_pct = float(df_40k["SLA_Breach"].mean()) * 100.0

            fig_boro = go.Figure()
            for area_name, color_hex in [
                ("Inner London", PALETTE["blue"]),
                ("Outer London", PALETTE["orange"]),
            ]:
                sub = boro_agg[boro_agg["area_type"] == area_name]
                if len(sub) == 0:
                    continue
                fig_boro.add_trace(
                    go.Bar(
                        y=sub["borough_label"],
                        x=sub["breach_pct"],
                        orientation="h",
                        name=area_name,
                        marker_color=color_hex,
                        customdata=np.stack(
                            [sub["calls"], sub["median_sec"], sub["cross_pct"]], axis=-1
                        ),
                        hovertemplate=(
                            "<b>%{y}</b> (" + area_name + ")<br>"
                            "6-Min SLA Breach: <b>%{x:.1f}%</b><br>"
                            "Median Attendance: %{customdata[1]:.0f} s<br>"
                            "Cross-Station Share: %{customdata[2]:.1f}%<br>"
                            "Sample Calls: %{customdata[0]:,}<extra></extra>"
                        ),
                    )
                )

            fig_boro.add_vline(
                x=london_mean_pct,
                line_dash="dash",
                line_color=PALETTE["dark"],
                line_width=1.6,
            )
            fig_boro.add_annotation(
                x=london_mean_pct,
                y=1.02,
                yref="paper",
                text=f"London Mean ({london_mean_pct:.1f}%)",
                showarrow=False,
                font=dict(size=11, color=PALETTE["dark"]),
                xanchor="left",
                xshift=4,
            )

            chart_h = max(430, min(700, 19 * len(boro_agg) + 110))
            fig_boro.update_layout(
                barmode="overlay",
                height=chart_h,
                margin=dict(l=10, r=18, t=22, b=36),
                xaxis=dict(
                    title="6-Min SLA Breach Rate (%)",
                    range=[0, max(60, float(boro_agg["breach_pct"].max()) + 6)],
                    showgrid=True,
                    gridcolor="#F1F5F9",
                ),
                yaxis=dict(
                    categoryorder="array",
                    categoryarray=boro_agg["borough_label"].tolist(),
                    tickfont=dict(size=10.5),
                ),
                legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0),
                plot_bgcolor="white",
            )
            st.plotly_chart(fig_boro, width="stretch")

    with c_right:
        st.subheader("57-Month Incident Demand & False Alarm Share (2022–2026)")
        if len(monthly_filt) == 0:
            st.warning("No monthly records in selected year range.")
        else:
            fig_m = make_subplots(specs=[[{"secondary_y": True}]])
            is_summer = monthly_filt["ym"].str.slice(5, 7).isin(["07", "08"])
            bar_colors = [PALETTE["orange"] if s else PALETTE["blue"] for s in is_summer]

            fig_m.add_trace(
                go.Bar(
                    x=monthly_filt["ym"],
                    y=monthly_filt["total_calls"],
                    name="Monthly Total Calls (Orange = Jul–Aug Peak)",
                    marker_color=bar_colors,
                    opacity=0.82,
                    hovertemplate=(
                        "<b>%{x}</b><br>"
                        "Total Calls: <b>%{y:,}</b><extra></extra>"
                    ),
                ),
                secondary_y=False,
            )
            fig_m.add_trace(
                go.Scatter(
                    x=monthly_filt["ym"],
                    y=monthly_filt["fa_share_pct"],
                    name="All False Alarm Share (%)",
                    mode="lines+markers",
                    line=dict(color=PALETTE["yellow"], width=2.4),
                    marker=dict(size=4.5),
                    hovertemplate="<b>%{x}</b><br>All False Alarms: <b>%{y:.1f}%</b><extra></extra>",
                ),
                secondary_y=True,
            )
            fig_m.add_trace(
                go.Scatter(
                    x=monthly_filt["ym"],
                    y=monthly_filt["afa_share_pct"],
                    name="Automatic Fire Alarm (AFA) Share (%)",
                    mode="lines",
                    line=dict(color=PALETTE["green"], width=2.0, dash="dot"),
                    hovertemplate="<b>%{x}</b><br>AFA Share: <b>%{y:.1f}%</b><extra></extra>",
                ),
                secondary_y=True,
            )

            fig_m.update_layout(
                height=440,
                margin=dict(l=10, r=12, t=22, b=36),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(size=10.5)),
                plot_bgcolor="white",
                hovermode="x unified",
            )
            fig_m.update_yaxes(
                title_text="Monthly Incident Calls",
                rangemode="tozero",
                showgrid=True,
                gridcolor="#F1F5F9",
                secondary_y=False,
            )
            fig_m.update_yaxes(
                title_text="Share of Monthly Calls (%)",
                range=[0, 65],
                showgrid=False,
                secondary_y=True,
            )
            st.plotly_chart(fig_m, width="stretch")

            # Root-cause mechanism bar directly underneath
            st.markdown(
                """
                <div class="callout-strip">
                    <b>Operational Mechanism:</b> Across 2024–2026 full LFB records, <b>45.7%</b> of attendances are False Alarms
                    (<b>£87.0M</b> cumulative notional cost; Automatic Fire Alarms alone = <b>35.2%</b>). When false alarms occupy local
                    home-station appliances, incoming emergencies trigger <b>cross-station cover moves</b> (28.6% of calls), jumping the
                    6-minute SLA breach rate from <b>21.7%</b> (home-station) to <b>61.0%</b> (cross-station, <b>+39.4 pp</b>).
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Compact Incident Mix breakdown for current filter
            if len(df_40k_filt) > 0:
                mix = (
                    df_40k_filt.groupby("overview_incident_group", as_index=False)
                    .agg(
                        calls=("SLA_Breach", "size"),
                        sla_breach_pct=("SLA_Breach", lambda s: round(s.mean() * 100, 1)),
                        median_sec=("attendance_time_sec", "median"),
                    )
                    .sort_values("calls", ascending=False)
                )
                mix["share_pct"] = (mix["calls"] / mix["calls"].sum() * 100).round(1)
                mix.columns = ["Incident Group", "Calls", "SLA %", "Median s", "Share %"]
                st.dataframe(mix, width="stretch", hide_index=True)

# ===========================================================================
# VIEW 2 · PREDICTION & CHAPTER 8 FAIRNESS
# ===========================================================================
with tab2:
    st.markdown(
        f"""
        <div class="headline-banner">
            <div class="headline-title">Tuned LightGBM Hits {meta['test_roc_auc']:.4f} Test ROC-AUC ({meta['test_recall']*100:.1f}% Recall); Cross-Station Dispatch Is the #1 Risk Driver</div>
            <div class="headline-sub">
                Strict dispatch-time contract (20 features, <code>p &gt; {meta['decision_threshold']:.3f}</code>) ·
                <code>0.99 MB</code> / <code>{meta['predict_ms_per_record']:.2f} ms/call</code> ·
                8,000-row untouched Test Set spatial equity audit embedded below.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- SECTION A: LIVE 999 SLA-BREACH RISK SCORER ---
    st.subheader("🚨 Live 999 SLA-Breach Risk Scorer (Human-in-the-Loop Dispatch Advisory)")
    if final_model is None:
        st.error(f"Could not load `models/final_model.joblib`: {model_err}")
    else:
        sc_in, sc_out = st.columns([1.15, 1.0], gap="large")

        with sc_in:
            r1c1, r1c2 = st.columns(2)
            default_boro_idx = (
                lookups["all_boroughs"].index("HILLINGDON")
                if "HILLINGDON" in lookups["all_boroughs"]
                else 0
            )
            in_borough = r1c1.selectbox(
                "Borough",
                options=lookups["all_boroughs"],
                index=default_boro_idx,
                format_func=fmt_borough,
            )
            boro_stations = lookups["borough_stations"].get(in_borough, sorted(lookups["station_stats"].keys()))
            in_station = r1c2.selectbox("Incident Station Ground", options=boro_stations, index=0)

            st_info = lookups["station_stats"][in_station]
            area_inferred = lookups["borough_area"][in_borough]

            r2c1, r2c2, r2c3 = st.columns(3)
            in_hour = r2c1.slider("Hour of Call (0–23)", min_value=0, max_value=23, value=18, step=1)
            in_month = r2c2.selectbox(
                "Month",
                options=list(range(1, 13)),
                index=6,  # July
                format_func=lambda m: f"{m:02d} — {MONTH_NAMES[m - 1]}",
            )
            in_weekday = r2c3.selectbox(
                "Day of Week",
                options=list(range(7)),
                index=4,  # Friday
                format_func=lambda d: DAY_NAMES[d],
            )

            r3c1, r3c2 = st.columns(2)
            in_prop_cat = r3c1.selectbox(
                "Property Category",
                options=lookups["all_prop_cats"],
                index=0,
            )
            prop_types_for_cat = lookups["prop_cat_types"].get(in_prop_cat, ["House - single occupancy "])
            in_prop_type = r3c2.selectbox(
                "Property Type",
                options=prop_types_for_cat[:25],
                index=0,
            )

            r4c1, r4c2 = st.columns(2)
            cross_choice = r4c1.radio(
                "Dispatch Assignment (`is_cross_station`)",
                options=[1, 0],
                index=0,
                format_func=lambda v: "1 — Cross-Station Cover Move" if v == 1 else "0 — Home-Station Pump Available",
            )
            default_dist = float(np.clip(round(st_info["dist_med"], 2), 0.1, 8.0))
            in_dist = r4c2.slider(
                "Distance to Station Ground (km)",
                min_value=0.10,
                max_value=8.00,
                value=default_dist,
                step=0.05,
                help="Defaults to historical median distance for the selected station ground.",
            )

            # Build exact 20-column dispatch-time feature row matching model_metadata.json
            feature_cols = list(meta["feature_columns"])
            assert len(feature_cols) == 20, f"Expected 20 dispatch features, got {len(feature_cols)}"
            assert "is_cross_station" in feature_cols, "is_cross_station missing from dispatch feature_columns!"
            assert "overview_incident_group" not in feature_cols, "Forbidden overview_incident_group leaked!"

            live_row = {
                "hour": int(in_hour),
                "month": int(in_month),
                "day_of_week": int(in_weekday),
                "is_weekend": int(in_weekday >= 5),
                "sin_hour": math.sin(2.0 * math.pi * in_hour / 24.0),
                "cos_hour": math.cos(2.0 * math.pi * in_hour / 24.0),
                "sin_month": math.sin(2.0 * math.pi * in_month / 12.0),
                "cos_month": math.cos(2.0 * math.pi * in_month / 12.0),
                "easting_rounded": float(st_info["easting_med"]),
                "northing_rounded": float(st_info["northing_med"]),
                "dist_to_station_km": float(in_dist),
                "property_category": str(in_prop_cat),
                "area_type": str(area_inferred),
                "address_qualifier": str(st_info["addr_mode"]),
                "uk_season": UK_SEASON_BY_MONTH[int(in_month)],
                "borough": str(in_borough),
                "incident_station_ground": str(in_station),
                "property_type": str(in_prop_type),
                "postcode_district": str(st_info["postcode_mode"]),
                "is_cross_station": float(cross_choice),
            }
            X_live = pd.DataFrame([live_row])[feature_cols]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                pred_prob = float(final_model.predict_proba(X_live)[0, 1])
            threshold = float(meta["decision_threshold"])  # 0.495
            is_alert = bool(pred_prob > threshold)         # strict > 0.495 contract

            st.caption(
                f"Auto-populated context: **{area_inferred}** · Season **{live_row['uk_season']}** · "
                f"Postcode **{live_row['postcode_district']}** · OS Grid ({int(live_row['easting_rounded'])}, {int(live_row['northing_rounded'])}) · "
                f"Exact 20-col input verified."
            )

        with sc_out:
            bar_color = (
                PALETTE["orange"] if pred_prob > 0.70
                else (PALETTE["yellow"] if is_alert else PALETTE["green"])
            )
            fig_gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number+delta",
                    value=pred_prob * 100.0,
                    number={"suffix": "%", "valueformat": ".1f", "font": {"size": 40, "color": PALETTE["dark"]}},
                    delta={
                        "reference": threshold * 100.0,
                        "suffix": " pp vs 49.5% cutoff",
                        "increasing": {"color": PALETTE["orange"]},
                        "decreasing": {"color": PALETTE["green"]},
                        "font": {"size": 13},
                    },
                    title={"text": "Predicted 6-Min SLA Breach Probability", "font": {"size": 15}},
                    gauge={
                        "axis": {"range": [0, 100], "tickwidth": 1, "ticksuffix": "%"},
                        "bar": {"color": bar_color, "thickness": 0.30},
                        "bgcolor": "white",
                        "borderwidth": 1,
                        "bordercolor": "#CBD5E1",
                        "steps": [
                            {"range": [0, threshold * 100.0], "color": "#ECFDF5"},
                            {"range": [threshold * 100.0, 70.0], "color": "#FFFBEB"},
                            {"range": [70.0, 100.0], "color": "#FEF2F2"},
                        ],
                        "threshold": {
                            "line": {"color": PALETTE["dark"], "width": 3},
                            "thickness": 0.85,
                            "value": threshold * 100.0,
                        },
                    },
                )
            )
            fig_gauge.update_layout(height=280, margin=dict(l=46, r=46, t=48, b=14))
            st.plotly_chart(fig_gauge, width="stretch")

            if pred_prob > 0.70:
                st.markdown(
                    f"""
                    <div class="alert-box alert-high">
                        <b>HIGH RISK ALERT (p = {pred_prob:.3f} &gt; {threshold:.3f})</b><br>
                        Strong delay signal ({'Cross-station cover move' if cross_choice == 1 else 'Long home-station run'}, {in_dist:.2f} km in {fmt_borough(in_borough)}).
                        <b>Advisory:</b> Duty Commander should immediately check nearest secondary pump availability and consider standby cover.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            elif is_alert:
                st.markdown(
                    f"""
                    <div class="alert-box alert-elevated">
                        <b>ELEVATED RISK REVIEW (p = {pred_prob:.3f} &gt; {threshold:.3f})</b><br>
                        Exceeds the locked OOF life-safety threshold (0.495).
                        <b>Advisory:</b> Perform quick traffic and adjacent-station readiness check before final dispatch confirmation.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f"""
                    <div class="alert-box alert-low">
                        <b>STANDARD RISK (p = {pred_prob:.3f} &le; {threshold:.3f})</b><br>
                        Below the 49.5% breach alert cutoff ({'Home-station pump available' if cross_choice == 0 else 'Cross-station cover move'}, {in_dist:.2f} km).
                        <b>Advisory:</b> Proceed with standard mobilisation; Duty Commander retains override authority for live traffic or road closures.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    st.divider()

    # --- SECTION B: CH 7 IMPROVEMENT PATH & TREESHAP TOP DRIVERS ---
    p_left, p_right = st.columns([1.05, 1.0], gap="medium")

    with p_left:
        st.subheader("Ch 7 Model Improvement Path (5-Fold CV ROC-AUC)")
        main_ids = ["E0", "E1", "E2", "E3", "E8-LGBM", "E9-LGBM"]
        comp_ids = ["E10-Vote", "E10-Stack"]
        label_map = {
            "E0": "E0<br>Dummy",
            "E1": "E1<br>Ch6 Tree",
            "E2": "E2<br>RF",
            "E3": "E3<br>LGBM",
            "E8-LGBM": "E8<br>RandSearch",
            "E9-LGBM": "E9<br>Optuna LGBM*",
            "E10-Vote": "E10-Vote<br>(80.2 MB)",
            "E10-Stack": "E10-Stack<br>(80.2 MB)",
        }

        main_df = df_exp.set_index("experiment_id").loc[main_ids].reset_index()
        comp_df = df_exp.set_index("experiment_id").loc[comp_ids].reset_index()

        text_positions = [
            "top center" if i != "E9-LGBM" else "bottom center"
            for i in main_df["experiment_id"]
        ]
        fig_path = go.Figure()
        fig_path.add_trace(
            go.Scatter(
                x=[label_map[i] for i in main_df["experiment_id"]],
                y=main_df["roc_auc_mean"],
                error_y=dict(type="data", array=main_df["roc_auc_std"], visible=True, color=PALETTE["blue"]),
                mode="lines+markers+text",
                name="Selected Single-Model Path (CV)",
                line=dict(color=PALETTE["blue"], width=2.8),
                marker=dict(size=9, color=PALETTE["blue"]),
                text=[f"{v:.4f}" for v in main_df["roc_auc_mean"]],
                textposition=text_positions,
                textfont=dict(size=10.5),
                hovertemplate="<b>%{x}</b><br>5-Fold CV ROC-AUC: <b>%{y:.4f}</b><extra></extra>",
            )
        )
        fig_path.add_trace(
            go.Scatter(
                x=[label_map[i] for i in comp_df["experiment_id"]],
                y=comp_df["roc_auc_mean"],
                mode="markers+text",
                name="Heavy Ensembles (Not Deployed)",
                marker=dict(size=10, symbol="diamond", color=PALETTE["purple"]),
                text=[f"{v:.4f}" for v in comp_df["roc_auc_mean"]],
                textposition="bottom center",
                textfont=dict(size=10),
                hovertemplate="<b>%{x}</b><br>5-Fold CV ROC-AUC: <b>%{y:.4f}</b><extra></extra>",
            )
        )
        fig_path.add_trace(
            go.Scatter(
                x=[label_map["E9-LGBM"]],
                y=[meta["test_roc_auc"]],
                mode="markers+text",
                name="8k Locked Test (E9-LGBM)",
                marker=dict(size=13, symbol="star", color=PALETTE["orange"]),
                text=[f"8k Test: {meta['test_roc_auc']:.4f}"],
                textposition="top center",
                textfont=dict(size=10.5, color=PALETTE["orange"]),
            )
        )
        fig_path.add_hline(
            y=0.82,
            line_dash="dot",
            line_color=PALETTE["green"],
            line_width=1.8,
            annotation_text="Proposal Target (0.82)",
            annotation_position="bottom right",
        )
        fig_path.update_layout(
            height=370,
            margin=dict(l=10, r=12, t=22, b=30),
            yaxis=dict(title="ROC-AUC", range=[0.48, 0.90], showgrid=True, gridcolor="#F1F5F9"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(size=10)),
            plot_bgcolor="white",
        )
        st.plotly_chart(fig_path, width="stretch")

    with p_right:
        st.subheader("Global TreeSHAP Top Risk Drivers (Mean |SHAP|)")
        shap_top = df_shap.head(12).copy()
        shap_top["clean_label"] = shap_top["feature"].apply(clean_shap_feature)
        shap_top = shap_top.sort_values("mean_abs_shap", ascending=True)

        bar_cols_shap = [
            PALETTE["orange"] if "Cross-Station" in lbl else PALETTE["blue"]
            for lbl in shap_top["clean_label"]
        ]
        fig_shap = go.Figure(
            go.Bar(
                y=shap_top["clean_label"],
                x=shap_top["mean_abs_shap"],
                orientation="h",
                marker_color=bar_cols_shap,
                text=[f"{v:.3f}" for v in shap_top["mean_abs_shap"]],
                textposition="outside",
                hovertemplate="<b>%{y}</b><br>Mean |SHAP| (log-odds): <b>%{x:.4f}</b><extra></extra>",
            )
        )
        fig_shap.update_layout(
            height=370,
            margin=dict(l=10, r=42, t=22, b=30),
            xaxis=dict(
                title="Mean |SHAP Value| (Log-Odds Contribution)",
                range=[0, float(shap_top["mean_abs_shap"].max()) * 1.18],
                showgrid=True,
                gridcolor="#F1F5F9",
            ),
            yaxis=dict(tickfont=dict(size=10.5)),
            plot_bgcolor="white",
        )
        st.plotly_chart(fig_shap, width="stretch")
        st.caption(
            "Note: TreeSHAP measures statistical contribution across 2,000 sampled test calls, not causal proof. "
            "Prefixes (`num__`, `high__`, `low__`) stripped for readability."
        )

    st.divider()

    # --- SECTION C: DEPLOYMENT EFFICIENCY & 8K TEST CH 8 FAIRNESS READOUT ---
    e_left, e_right = st.columns([1.0, 1.05], gap="medium")

    with e_left:
        st.subheader("Deployment Efficiency Trade-Off (`m2_efficiency_table.csv`)")
        eff_disp = df_eff[
            ["model", "cv_roc_auc_mean", "cv_recall_mean", "predict_ms_per_record", "model_size_mb", "train_time_s"]
        ].copy()
        eff_disp["Deployed?"] = eff_disp["model"].apply(lambda m: "Selected" if m == "LGBM" else "—")
        eff_disp["cv_roc_auc_mean"] = eff_disp["cv_roc_auc_mean"].round(4)
        eff_disp["cv_recall_mean"] = (eff_disp["cv_recall_mean"] * 100).round(2)
        eff_disp["predict_ms_per_record"] = eff_disp["predict_ms_per_record"].round(2)
        eff_disp["model_size_mb"] = eff_disp["model_size_mb"].round(3)
        eff_disp["train_time_s"] = eff_disp["train_time_s"].round(2)
        eff_disp.columns = ["Model", "CV AUC", "Recall %", "ms/call", "MB", "Fit (s)", "Status"]
        st.dataframe(eff_disp, width="stretch", hide_index=True)
        st.caption(
            "Tuned LightGBM (`0.993 MB`, `8.09 ms/call`) saves **80x memory** and **3.5x inference latency** vs Soft Voting "
            "(`80.173 MB`, `28.20 ms/call`) for only `-0.0016` CV AUC."
        )

    with e_right:
        st.subheader("Ch 8 Spatial Fairness Audit (Locked 8k Test, `p > 0.495`)")
        inner_f = df_fair[(df_fair["group_level"] == "area_type") & (df_fair["group_name"] == "Inner London")].iloc[0]
        outer_f = df_fair[(df_fair["group_level"] == "area_type") & (df_fair["group_name"] == "Outer London")].iloc[0]

        fc1, fc2, fc3 = st.columns(3)
        with fc1:
            render_kpi_card(
                "Outer London (n=3,952)",
                f"{outer_f['recall']*100:.1f}% Recall",
                f"FNR (Missed): {outer_f['fnr']*100:.1f}% · FPR: {outer_f['fpr']*100:.1f}%",
                accent=PALETTE["orange"],
            )
        with fc2:
            render_kpi_card(
                "Inner London (n=4,048)",
                f"{inner_f['recall']*100:.1f}% Recall",
                f"FNR (Missed): {inner_f['fnr']*100:.1f}% · FPR: {inner_f['fpr']*100:.1f}%",
                accent=PALETTE["blue"],
            )
        with fc3:
            gap_rec = (outer_f["recall"] - inner_f["recall"]) * 100.0
            render_kpi_card(
                "Outer − Inner Gap",
                f"{gap_rec:+.1f} pp",
                f"ROC-AUC nearly equal ({outer_f['roc_auc']:.3f} vs {inner_f['roc_auc']:.3f})",
                accent=PALETTE["purple"],
            )

        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

        # Mini comparison chart respecting Area/Borough filter
        fair_boros = df_fair[df_fair["group_level"] == "borough"].copy()
        if area_filter != "All 33 Boroughs":
            fair_boros = fair_boros[fair_boros["area_type"] == area_filter]
        if selected_boroughs:
            fair_boros = fair_boros[fair_boros["group_name"].isin(selected_boroughs)]

        eq_metrics = ["Actual SLA %", "Recall %", "FNR (Missed) %", "FPR (False Alert) %"]
        fig_eq = go.Figure()
        fig_eq.add_trace(
            go.Bar(
                name="Inner London",
                x=eq_metrics,
                y=[
                    inner_f["actual_sla_rate"] * 100,
                    inner_f["recall"] * 100,
                    inner_f["fnr"] * 100,
                    inner_f["fpr"] * 100,
                ],
                marker_color=PALETTE["blue"],
                text=[f"{v:.1f}%" for v in [inner_f["actual_sla_rate"]*100, inner_f["recall"]*100, inner_f["fnr"]*100, inner_f["fpr"]*100]],
                textposition="outside",
            )
        )
        fig_eq.add_trace(
            go.Bar(
                name="Outer London",
                x=eq_metrics,
                y=[
                    outer_f["actual_sla_rate"] * 100,
                    outer_f["recall"] * 100,
                    outer_f["fnr"] * 100,
                    outer_f["fpr"] * 100,
                ],
                marker_color=PALETTE["orange"],
                text=[f"{v:.1f}%" for v in [outer_f["actual_sla_rate"]*100, outer_f["recall"]*100, outer_f["fnr"]*100, outer_f["fpr"]*100]],
                textposition="outside",
            )
        )
        fig_eq.update_layout(
            barmode="group",
            height=240,
            margin=dict(l=10, r=10, t=18, b=24),
            yaxis=dict(range=[0, 100], title="%", showgrid=True, gridcolor="#F1F5F9"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            plot_bgcolor="white",
        )
        st.plotly_chart(fig_eq, width="stretch")

    with st.expander("View Full 33-Borough 8k Test Fairness Table & Chapter 8 Governance Checklist"):
        fair_disp = fair_boros[
            ["group_name", "area_type", "n", "actual_sla_rate", "recall", "fnr", "fpr", "precision", "f1", "median_attendance_sec"]
        ].copy()
        fair_disp["group_name"] = fair_disp["group_name"].apply(fmt_borough)
        for col in ["actual_sla_rate", "recall", "fnr", "fpr", "precision"]:
            fair_disp[col] = (fair_disp[col] * 100).round(1)
        fair_disp["f1"] = fair_disp["f1"].round(3)
        fair_disp.columns = ["Borough", "Area", "Test n", "Actual SLA %", "Recall %", "FNR %", "FPR %", "Precision %", "F1", "Median Sec"]
        st.dataframe(fair_disp, width="stretch", hide_index=True)
        st.markdown("**Chapter 8 Responsible Data Mining Audit (`db_ch8_checklist.csv`)**")
        st.dataframe(
            df_ch8[["dimension", "audit_status", "quantitative_evidence", "operational_mitigation"]],
            width="stretch",
            hide_index=True,
        )

# ===========================================================================
# VIEW 3 · PROJECTION & WHAT-IF SIMULATOR
# ===========================================================================
with tab3:
    hist_fc = df_ts_fc[df_ts_fc["record_type"] == "historical"].copy()
    fut_fc = df_ts_fc[df_ts_fc["record_type"] == "forecast"].copy()

    # Live dynamic recalculation for sidebar AFA Cut % (0-40%)
    # Anchored to M4 PAN's exact 2024-2026 constants (matches ts_forecast_whatif.csv exactly at 25%)
    afa_frac = afa_cut_pct / 100.0
    scale_vs_25 = afa_cut_pct / 25.0
    fut_fc["afa_live_calls"] = fut_fc["baseline"] * (1.0 - AFA_SHARE_24_26 * afa_frac)
    fut_fc["live_saved_dispatches"] = fut_fc["baseline"] * AFA_SHARE_24_26 * afa_frac
    fut_fc["live_saved_gbp"] = fut_fc["live_saved_dispatches"] * UNIT_FA_COST_GBP
    fut_fc["live_sla_relief_low"] = fut_fc["sla_relief_low"] * scale_vs_25
    fut_fc["live_sla_relief_high"] = fut_fc["sla_relief_high"] * scale_vs_25

    annual_base_calls = float(fut_fc["baseline"].sum())
    jul27_base = float(fut_fc.loc[fut_fc["ym"] == "2027-07", "baseline"].iloc[0])
    jul27_hw = float(fut_fc.loc[fut_fc["ym"] == "2027-07", "heatwave_plus20"].iloc[0])
    annual_saved_calls = float(fut_fc["live_saved_dispatches"].sum())
    annual_saved_gbp_m = float(fut_fc["live_saved_gbp"].sum()) / 1e6
    annual_sla_low = float(fut_fc["live_sla_relief_low"].sum())
    annual_sla_high = float(fut_fc["live_sla_relief_high"].sum())

    st.markdown(
        f"""
        <div class="headline-banner green">
            <div class="headline-title">SARIMA Cuts Hold-Out MAPE to 5.56% (vs 7.88% Naïve); Jul '27 Peak Hits {jul27_base/1000:.1f}k &amp; AFA −{afa_cut_pct}% Frees {annual_saved_calls:,.0f}/yr</div>
            <div class="headline-sub">
                57-month historical demand (2022-01 to 2026-09) + 12-month forecast (2026-10 to 2027-09) with 80% / 95% bands.
                Adjust the sidebar <b>AFA Cut % (0–40%)</b> slider or Scenario selector to update cards and curves live.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Top 4 Impact KPI Cards
    w1, w2, w3, w4 = st.columns(4)
    with w1:
        render_kpi_card(
            "12-Month Baseline Forecast",
            f"{annual_base_calls:,.0f}",
            f"Jul '27 peak: {jul27_base:,.0f} · Heatwave (+20%): {jul27_hw:,.0f}",
            accent=PALETTE["blue"],
        )
    with w2:
        render_kpi_card(
            f"Annual Dispatches Freed (AFA −{afa_cut_pct}%)",
            f"{annual_saved_calls:,.0f} / yr",
            f"~{annual_saved_calls/12:,.0f} calls/mo · Anchored to 35.23% AFA share",
            accent=PALETTE["green"],
        )
    with w3:
        render_kpi_card(
            f"Annual Notional Saved (AFA −{afa_cut_pct}%)",
            f"£{annual_saved_gbp_m:.2f}M / yr",
            f"At £{UNIT_FA_COST_GBP:.2f}/FA · Distinct from View 1's 2024–2026 £87.0M all-FA total",
            accent=PALETTE["yellow"],
        )
    with w4:
        render_kpi_card(
            "SLA Relief Sensitivity Band",
            f"{annual_sla_low:,.0f} – {annual_sla_high:,.0f} / yr",
            f"Avoided 6-min breaches (2–5 pp cross-station drop × +{CROSS_STATION_PENALTY_PP:.1f} pp)",
            accent=PALETTE["orange"],
        )

    st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)

    # Main Fan Chart
    st.subheader("57-Month Historical Volume + 12-Month SARIMA Forecast & What-If Scenarios")
    fig_fc = go.Figure()

    # Connect last historical point cleanly to forecast traces
    last_hist_ym = hist_fc["ym"].iloc[-1]
    last_hist_val = float(hist_fc["actual"].iloc[-1])

    fc_x = [last_hist_ym] + fut_fc["ym"].tolist()
    fc_base_y = [last_hist_val] + fut_fc["baseline"].tolist()
    fc_hw_y = [last_hist_val] + fut_fc["heatwave_plus20"].tolist()
    fc_afa_y = [last_hist_val] + fut_fc["afa_live_calls"].tolist()

    # 95% CI polygon
    fig_fc.add_trace(
        go.Scatter(
            x=fut_fc["ym"].tolist() + fut_fc["ym"].tolist()[::-1],
            y=fut_fc["upper_95"].tolist() + fut_fc["lower_95"].tolist()[::-1],
            fill="toself",
            fillcolor="rgba(0, 114, 178, 0.12)",
            line=dict(color="rgba(255,255,255,0)"),
            hoverinfo="skip",
            name="95% Prediction Band",
        )
    )
    # 80% CI polygon
    fig_fc.add_trace(
        go.Scatter(
            x=fut_fc["ym"].tolist() + fut_fc["ym"].tolist()[::-1],
            y=fut_fc["upper_80"].tolist() + fut_fc["lower_80"].tolist()[::-1],
            fill="toself",
            fillcolor="rgba(0, 114, 178, 0.24)",
            line=dict(color="rgba(255,255,255,0)"),
            hoverinfo="skip",
            name="80% Prediction Band",
        )
    )
    # Historical line
    fig_fc.add_trace(
        go.Scatter(
            x=hist_fc["ym"],
            y=hist_fc["actual"],
            mode="lines",
            name="Historical Actuals (57m)",
            line=dict(color=PALETTE["dark"], width=2.2),
            hovertemplate="<b>%{x}</b><br>Actual Calls: <b>%{y:,.0f}</b><extra></extra>",
        )
    )
    # Baseline SARIMA forecast
    fig_fc.add_trace(
        go.Scatter(
            x=fc_x,
            y=fc_base_y,
            mode="lines+markers",
            name="Baseline SARIMA(1,0,0)(0,1,0,12)+c",
            line=dict(color=PALETTE["blue"], width=2.8),
            marker=dict(size=5.5),
            hovertemplate="<b>%{x}</b><br>Baseline Forecast: <b>%{y:,.0f}</b><extra></extra>",
        )
    )

    if whatif_scenario in ("Compare All Scenarios", "Summer Heatwave (+20% Jun–Aug)"):
        fig_fc.add_trace(
            go.Scatter(
                x=fc_x,
                y=fc_hw_y,
                mode="lines+markers",
                name="Heatwave (+20% Jun–Aug '27)",
                line=dict(color=PALETTE["orange"], width=2.5, dash="dash"),
                marker=dict(size=5.5, symbol="triangle-up"),
                hovertemplate="<b>%{x}</b><br>Heatwave Scenario: <b>%{y:,.0f}</b><extra></extra>",
            )
        )

    if whatif_scenario in ("Compare All Scenarios", "AFA Call-Screening"):
        fig_fc.add_trace(
            go.Scatter(
                x=fc_x,
                y=fc_afa_y,
                mode="lines+markers",
                name=f"AFA Call-Screening (−{afa_cut_pct}% AFA)",
                line=dict(color=PALETTE["green"], width=2.6),
                marker=dict(size=5.5, symbol="square"),
                hovertemplate=f"<b>%{{x}}</b><br>AFA −{afa_cut_pct}% Scenario: <b>%{{y:,.0f}}</b><extra></extra>",
            )
        )

    fig_fc.add_vline(
        x=last_hist_ym,
        line_dash="dot",
        line_color=PALETTE["grey"],
        line_width=1.5,
    )
    fig_fc.add_annotation(
        x=last_hist_ym,
        y=1.02,
        yref="paper",
        text="Forecast Start (2026-10)",
        showarrow=False,
        font=dict(size=10.5, color=PALETTE["grey"]),
        xanchor="left",
    )

    fig_fc.update_layout(
        height=430,
        margin=dict(l=10, r=14, t=28, b=34),
        yaxis=dict(
            title="Monthly Incident Calls",
            range=[7500, 19500],
            showgrid=True,
            gridcolor="#F1F5F9",
        ),
        xaxis=dict(title="Month (YYYY-MM)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.03, xanchor="left", x=0, font=dict(size=10.5)),
        plot_bgcolor="white",
        hovermode="x unified",
    )
    st.plotly_chart(fig_fc, width="stretch")

    # Bottom 2-column diagnostics: 12-month Hold-Out Error Table & Forecast Schedule
    b_left, b_right = st.columns([1.0, 1.1], gap="medium")

    with b_left:
        st.subheader("12-Month Hold-Out Validation (`2025-10` to `2026-09`)")
        err_disp = df_ts_err.copy()
        err_disp["beats_naive"] = err_disp["beats_naive"].apply(lambda x: "Yes" if bool(x) else "Baseline")
        err_disp.columns = ["Forecasting Method", "MAE", "RMSE", "MAPE (%)", "Beats Naïve?"]
        st.dataframe(err_disp, width="stretch", hide_index=True)

        fig_val = go.Figure()
        fig_val.add_trace(
            go.Scatter(x=df_ts_val["ym"], y=df_ts_val["actual"], name="Actual", mode="lines+markers", line=dict(color=PALETTE["dark"], width=2.4))
        )
        fig_val.add_trace(
            go.Scatter(x=df_ts_val["ym"], y=df_ts_val["sarima_or_ridge"], name="SARIMA (5.56% MAPE)", mode="lines+markers", line=dict(color=PALETTE["blue"], width=2.2))
        )
        fig_val.add_trace(
            go.Scatter(x=df_ts_val["ym"], y=df_ts_val["ets_hw"], name="Damped ETS (6.34%)", mode="lines", line=dict(color=PALETTE["green"], width=1.8, dash="dot"))
        )
        fig_val.add_trace(
            go.Scatter(x=df_ts_val["ym"], y=df_ts_val["seasonal_naive"], name="Seasonal Naïve (7.88%)", mode="lines", line=dict(color=PALETTE["grey"], width=1.6, dash="dash"))
        )
        fig_val.update_layout(
            height=255,
            margin=dict(l=10, r=10, t=18, b=24),
            yaxis=dict(title="Monthly Calls", range=[8500, 15500], showgrid=True, gridcolor="#F1F5F9"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(size=9.5)),
            plot_bgcolor="white",
            hovermode="x unified",
        )
        st.plotly_chart(fig_val, width="stretch")

    with b_right:
        st.subheader(f"Next 12-Month Scenario Schedule (AFA −{afa_cut_pct}%)")
        sched = fut_fc[
            ["ym", "baseline", "lower_95", "upper_95", "heatwave_plus20", "afa_live_calls", "live_saved_dispatches", "live_saved_gbp"]
        ].copy()
        sched["baseline"] = sched["baseline"].round(0).astype(int)
        sched["95% Band"] = (
            sched["lower_95"].round(0).astype(int).map("{:,}".format)
            + " – "
            + sched["upper_95"].round(0).astype(int).map("{:,}".format)
        )
        sched["heatwave_plus20"] = sched["heatwave_plus20"].round(0).astype(int)
        sched["afa_live_calls"] = sched["afa_live_calls"].round(0).astype(int)
        sched["live_saved_dispatches"] = sched["live_saved_dispatches"].round(0).astype(int)
        sched["live_saved_gbp"] = (sched["live_saved_gbp"] / 1e3).round(1)
        sched_disp = sched[
            ["ym", "baseline", "95% Band", "heatwave_plus20", "afa_live_calls", "live_saved_dispatches", "live_saved_gbp"]
        ]
        sched_disp.columns = [
            "Month", "Base", "95% CI", "Heat +20%", f"AFA −{afa_cut_pct}%", "Freed", "£k"
        ]
        st.dataframe(sched_disp, width="stretch", hide_index=True, height=385)
        st.caption(
            "Note: Univariate SARIMA cannot foresee sudden heatwaves or call-challenge policy changes; "
            "pair with View 2's live dispatch scorer and refit quarterly."
        )

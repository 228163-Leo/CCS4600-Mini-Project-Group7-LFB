# CCS4600 Data Mining Mini Project (Group 07) — London Fire Brigade (LFB)

**London Fire Brigade: 6-Min SLA-Breach Prediction & Monthly Incident Demand Projection**

- **Course:** CCS4600 Data Mining (25%) · Semester 1, 2026/2027 · FSKTM, Universiti Putra Malaysia (UPM)
- **Lecturer:** Ts. Dr. Raihani Mohamed
- **Stakeholder:** Operations & Resource Planning Commander, London Fire Brigade (LFB)
- **GitHub Repository:** https://github.com/228163-Leo/CCS4600-Mini-Project-Group7-LFB
- **Live Streamlit Dashboard:** https://ccs4600-mini-project-group7-lfb-diu9huzewyv7jsmxlzbj3b.streamlit.app/

---

## Team Members, Roles & GitHub Issues (5 Members — Lecturer Approved)

| # | Member (Matric No.) | GitHub | Role (Official Mapping) | Bound Issues | Branch & Prefix |
| :-: | :--- | :--- | :--- | :---: | :--- |
| **M1** | **CHEN SHUAIPENG** (`228163`) *(Group Leader)* | `@228163-Leo` | Project Lead & Data Engineer (Role 1 · Ch 4) | `#1 – #4` | `main` / `feat/p0-data-prep` · `p0_*` |
| **M2** | **PING WENCHAO** (`226969`) | `@pingwenchao` | Ch 6 Prediction & Rules Modeller (Role 2A · Ch 6) | `#5 – #8` | `feat/m1-ch6-models` · `m1_*` |
| **M3** | **LI MINGZHU** (`226820`) | `@226820-blip` | Ch 7 Experimentation, XAI & Efficiency (Role 2B · Ch 7) | `#9 – #12` | `feat/m2-ch7-experiments` · `m2_*` |
| **M4** | **PAN ZIHENG** (`226922`) | `@pannnnn-cyber` | Projection & Scenario Analyst (Role 3 · TS) | `#13 – #16` | `feat/ts-projection` · `ts_*` |
| **M5** | **SHENG JIAWEI** (`226994`) | `@226994-oss` | Dashboard, Ch 8 Ethics & Story Lead (Role 4 · Ch 8) | `#17 – #20` | `feat/db-dashboard-ethics` · `db_*` |

---

## Repository Structure (V2 Single Source of Truth)

```text
CCS4600-Mini-Project-Group7-LFB/
├── README.md
├── requirements.txt
├── .gitignore
├── scripts/
│   └── bootstrap_issues.sh                # One-click gh CLI script to create Labels, Milestones & Issues #1-#20
├── data/
│   ├── raw/                               # Local-only official LFB files (git-ignored)
│   └── processed/                         # Frozen contract layer (<15 MB, Colab Raw URL ready)
│       ├── lfb_modeling_40k.csv           # 40k stratified ML table (2024-01..2026-09)
│       ├── lfb_monthly_57m.csv            # 57 complete months full aggregation (2022-01..2026-09)
│       ├── split_indices.json             # Frozen 80% Train (32k, 5-Fold fold_id) + 20% Test (8k)
│       └── schema_config.json             # Locked feature groups, overview-only & forbidden leakage lists
├── src/
│   └── preprocess.py                      # Reproducible zero-leakage Ch 4 preprocessing & freeze module
├── notebooks/
│   ├── 00_colab_template.ipynb            # Shared Colab / Local dual-mode starter template
│   ├── 01_eda_and_preprocessing.ipynb     # M1 CHEN  (Issues #2–#3)
│   ├── 02a_ch6_baseline_models.ipynb      # M2 PING  (Issues #5–#8)
│   ├── 02b_ch7_experiments_shap.ipynb     # M3 LI    (Issues #9–#12)
│   ├── 03_projection_whatif.ipynb         # M4 PAN   (Issues #13–#16)
│   └── 04_ch8_fairness_audit.ipynb        # M5 SHENG (Issue #19)
├── models/
│   ├── final_model.joblib                 # Frozen end-to-end sklearn Pipeline (M3 LI)
│   └── model_metadata.json                # OOF threshold, latency (ms), size (MB), 8k Test metrics
├── outputs/
│   ├── figures/                           # 300 DPI PNGs isolated by prefix: p0_ / m1_ / m2_ / ts_ / db_
│   └── tables/                            # Exported CSVs isolated by prefix: p0_ / m1_ / m2_ / ts_ / db_
├── dashboard/
│   ├── app.py                             # 3-View Streamlit + Plotly app (@st.cache_resource)
│   └── requirements.txt
├── proposal/                              # V2 3-slide Proposal PDF/PPTX
├── report/                                # Final <=12-page Report, 10–12 Slides, Turnitin report
└── docs/
    ├── coding_standards.md                # Colab & Lab/Exercise alignment rules
    ├── data_card.md                       # Official 39-col Data Card & GDPR/UPRN audit
    ├── handoffs/                          # 5 Issue-bound AI-Agent handoff specs (01_..05_)
    ├── meeting_notes/                     # Appendix meeting minutes & task log
    └── report_drafts/                     # Per-member human-written draft sections
```

---

## Data Source, License & Privacy (PDPA 2010/2024)

- **Official Source:** London Fire Brigade Incident Records — https://data.london.gov.uk/dataset/london-fire-brigade-incident-records
- **License:** UK Open Government Licence v2.0 / v3.0 (public, citable)
- **Privacy:** Residential `Postcode_full`, `Latitude/Longitude`, and exact `Easting/Northing` are 100% officially redacted prior to publication (`0 PII`); 50 m rounded OS grid coordinates are retained.

## Quick Start

### 1. Run Any Notebook on Google Colab
Open any notebook in `notebooks/` in Google Colab and click **Runtime → Run all**. The dual-mode data loader reads directly from `data/processed/` locally or via GitHub Raw URL on Colab.

### 2. Run the Interactive Dashboard Locally
```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

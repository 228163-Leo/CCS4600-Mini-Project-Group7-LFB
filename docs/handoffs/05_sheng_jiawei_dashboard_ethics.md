# CCS4600 Mini Project (Group 07) 开发交接说明书 — 05 Dashboard, Ch 8 Ethics & Story Lead (M5)

## 1. 任务基本信息与硬红线
- **负责人：** SHENG JIAWEI（Matric: `226994` · GitHub: `@226994-oss` · Email: `226994@student.upm.edu.my`）
- **角色定位：** M5 — Dashboard, Ch 8 Ethics & Story Lead（对应官方 Role 4: *Dashboard and story lead*）
- **绑定 GitHub Issues（全量 4 条）：**
  - `#17` Build 3-view Streamlit + Plotly dashboard shell w/ sidebar & `@st.cache_resource`（`M2: Modelling & Projection` · Deps: `#3`）
  - `#18` Integrate live 999 SLA Risk Gauge, Ch 7/SHAP & What-if slider; deploy Cloud（`M3: Dashboard, Report & Final` · Deps: `#11`, `#16`, `#17`）
  - `#19` Run Ch 8 Responsible Data Mining checklist & 8k Test 33-borough equity audit（`M3: Dashboard, Report & Final` · Deps: `#11`）
  - `#20` Build 10–12 final slides & lead 5-member 10-min rehearsal + Q&A prep（`M3: Dashboard, Report & Final` · Deps: `#18`, `#19`）
- **绑定课程评分点：** Marking Rubric #6 **Dashboard demo（3 分）** + Rubric #5 **Ch 8 Responsible data mining & equity（2 分）** + Rubric #7 **Presentation & Q&A（2 分）**
- **目标分支：** `feat/db-dashboard-ethics`
- **输出文件前缀：** `db_*` + `dashboard/*`

### 允许新建 / 修改的文件（零跨分支冲突）
- `notebooks/04_ch8_fairness_audit.ipynb`
- `dashboard/app.py`、`dashboard/requirements.txt`
- `outputs/tables/db_fairness_by_borough.csv`、`outputs/tables/db_ch8_checklist.csv`
- `outputs/figures/db_fairness_gap.png`、`db_view1_overview.png`、`db_view2_prediction.png`、`db_view3_projection.png`
- `docs/report_drafts/s06_08_dashboard_ethics.md`
- `report/CCS4600_MP_Group07_Slides.pptx` / `.pdf`（10–12 页终版 PPT）

### 严禁修改的冻结文件
- `data/processed/*`、`src/*`、`models/*`（只读加载，绝不重训覆盖！）
- `notebooks/00_*`、`01_*`、`02a_*`、`02b_*`、`03_*`
- `README.md`、`requirements.txt`、`docs/coding_standards.md`
- 其他成员的输出文件（`p0_*`、`m1_*`、`m2_*`、`ts_*`）

---

## 2. `main` 现有冻结契约速查（上游全部就绪 — 可一次性端到端完成 `#17–#19`！）
- **全量 14 个上游文件已随 M1/M2/M3/M4 全部合入 `main`（无任何阻塞！）**，拉取最新 `main` 后只读接入：
  - **M1 冻结底座**：`data/processed/lfb_modeling_40k.csv`（用 **`overview_incident_group`** 驱动侧边栏 Incident Group 筛选器，绝不传给模型）、`lfb_monthly_57m.csv`、`split_indices.json`、`schema_config.json`。
  - **M2 基线表**：`outputs/tables/m1_ch6_metrics.csv`（10 行，含 Call vs Dispatch 双口径；Dispatch 最佳 Ch 6 `DecisionTree 0.8093` / `LogReg 0.8077`）。
  - **M3 终版模型与 8k 测试产物（PR `#23` 已合入）**：
    - `models/final_model.joblib`（`0.993 MB`，纯标准 `sklearn` + `lightgbm`，零 lambda/FunctionTransformer，序列化环境为 **`scikit-learn==1.6.1`** 与 **`lightgbm==4.6.0`**）
    - `models/model_metadata.json`（`model_name = "Tuned LightGBM (Dispatch-Time)"`，**严格大于阈值规则 `y_prob > 0.495`**；8k Test 实测：`ROC-AUC = 0.8405`、`PR-AUC = 0.7234`、`Recall = 76.58%`、`F1 = 0.6898`、`Precision = 62.75%`、`MCC = 0.5161`、`Brier = 0.1597`、`predict_ms_per_record = 8.09 ms`）
    - `outputs/tables/m2_experiment_log.csv`（25 行，含 `experiment_id, experiment_type, model, roc_auc_mean, roc_auc_std, kept, deployment_selected` 等列；绘改进路径时筛选主路径 `E0, E1, E2, E3, E8-LGBM, E9-LGBM` 并对比 `E10-Vote / E10-Stack`）
    - `outputs/tables/m2_efficiency_table.csv`（7 行：`model, train_time_s, predict_ms_per_record, model_size_mb, cv_roc_auc_mean, cv_roc_auc_std, cv_recall_mean`）
    - `outputs/tables/m2_test_predictions.csv`（精确 8,000 行：`row_id, y_true, y_prob, y_pred_default, y_pred_tuned`；供 `#19` 直接跑 8k Test 空间公平性审计）
    - `outputs/tables/m2_shap_summary.csv`（42 行：`feature, mean_abs_shap` 降序，Top 3 为 `num__is_cross_station` `0.857`、`num__dist_to_station_km` `0.488`、`high__postcode_district` `0.275`；看板展示时建议清洗 `num__`/`high__`/`low__` 前缀提升可读性）
  - **M4 展望与情景表（PR `#22` 已合入）**：
    - `outputs/tables/ts_validation_12m.csv`（12 行）与 `outputs/tables/ts_error_summary.csv`（`SARIMA(1,0,0)(0,1,0,12)+c` `5.56%` MAPE 胜出，`Damped ETS` `6.34%`，`Seasonal Naive` `7.88%`）
    - `outputs/tables/ts_forecast_whatif.csv`（69 行 = 57 历史 + 12 预测，列含 `baseline, lower_80, upper_80, lower_95, upper_95, heatwave_plus20, afa_screen_minus25, saved_dispatches, saved_gbp, sla_relief_low, sla_relief_high, best_method`；View 3 实时 AFA `0–40%` 滑块按 2024–2026 实测 `afa_share = 35.23%`、单次误报均价 `£476.90`、跨站超时差 `+39.37 pp` 联动重算）

---

## 3. 逐文件详细技术规格与教学/Lab 对齐指引

### 3.1 `dashboard/app.py` & `dashboard/requirements.txt`（Issues `#17`, `#18`）
严格对齐 [11月5日课堂纪要](file:///Users/leo/Desktop/UPM/Sem%201%202026:2027/CCS4600/4600%20会议纪要/智能纪要：Data%20Mining%20Course%20Teaching%202026年11月5日.pdf)（推荐 **Streamlit**、KPI 置左上角、每页 3–6 图、结论型标题）与 V2 Proposal Slide 3 线框图：

- **全局侧边栏（Sidebar Filters — 实时联动 3 视图）**：
  - `Year Range` 滑块（`2022–2026`）
  - `Area / Borough` 选择器（`All 33 / Inner London / Outer London` + 具体行政区多选）
  - `Incident Group` 筛选器（基于 `overview_incident_group`：`Fire / False Alarm / Special Service`，仅作用于 Overview，绝不传给预测模型）
  - `What-If / AFA Cut %` 情景切换器（`Baseline` / `Summer Heatwave +20%` / `AFA Screening`）+ 自定义 `AFA Cut %` 滑块（`0%–40%`）
- **缓存与路径铁律**：统一 `ROOT = Path(__file__).resolve().parent.parent`；CSV 用 `@st.cache_data`，`joblib.load(ROOT / "models/final_model.joblib")` 用 `@st.cache_resource`。
- **3 个主视图（均配结论型 Headline）**：
  1. **`View 1 · Overview`**（Headline: *"Outer London Breaches 6-Min SLA: 40.6% vs 25.7% Inner"*）：
     - 左上 4 列 KPI 卡（Total Calls · SLA Breach % · False Alarm Cost £ · Median Attendance Sec）
     - 33-Borough 0 起点排序水平柱状图（Inner vs Outer 配色 + London Mean 虚线）
     - 57-Month 季节趋势与 False Alarm 占比双轴/组合图 + 根因说明条（45.7% 误报 £87M 驱动跨站派车）。
  2. **`View 2 · Prediction & Ch 8`**（Headline: *"Tuned LightGBM Hits 0.8405 Test AUC; Cross-Station = #1 Driver"*）：
     - Ch 7 改进路径折线图（读取 `m2_experiment_log.csv`）+ TreeSHAP 全局特征柱状图（读取 `m2_shap_summary.csv`，展示友好特征名）与效率权衡表（`m2_efficiency_table.csv`，突出 LightGBM `0.99 MB / 8.09 ms` vs Voting `80.17 MB / 28.2 ms`）
     - **Live 999 SLA-Breach Risk Scorer**：用户输入 `Borough`、`Hour`、`Month`、`Weekday`、`Property Category`、`Station Ground`、`is_cross_station (0/1)` → 自动补齐 `sin/cos`、该站坐标中位数与 `dist_to_station_km` → 实时调用 `final_model.joblib.predict_proba(...)` 并按严格阈值规则 **`prob > 0.495`**（`model_metadata.json["decision_threshold"]`）输出 **Plotly Gauge 概率仪表盘 + 风险等级 + 调度建议**
     - **Ch 8 Equity Readout**：直接展示 8k Test Set 上 Inner vs Outer London 的 Recall / FNR 对比卡片（读取 `db_fairness_by_borough.csv`）。
  3. **`View 3 · Projection & What-if`**（Headline: *"SARIMA 5.56% MAPE; Jul Peak Hits 15.1k & AFA −25% Frees 13.6k/yr"*）：
     - 57 月历史 + 12 月预测扇形图（80%/95% 半透明置信带 + 所选 What-if 情景曲线，响应侧边栏 AFA `0–40%` 滑块实时重算！）
     - Impact Cards（Calls Saved / yr · £ Notional Saved / yr · SLA Relief Sensitivity Band；明确标注区分 View 1 的 `2024–2026` 累计全误报 `£87.0M` 与 View 3 的年度 AFA 节省 `£6.50M/yr`）+ 12 月留出验证误差表（`ts_error_summary.csv`）。
- **部署上线**：部署至 **Streamlit Community Cloud**（免费公开链接），将线上 URL 同步给 M1 CHEN 填入 `README.md`，并截取 3 张高清视图存为 `outputs/figures/db_view1_overview.png` ~ `db_view3_projection.png`。

### 3.2 `notebooks/04_ch8_fairness_audit.ipynb`（Issue `#19`）
严格对齐 [CCS4600 Mini Project.docx](file:///Users/leo/Desktop/UPM/Sem%201%202026:2027/CCS4600/Mini%20Project/CCS4600%20Mini%20Project.docx) Report Section 7：
1. 按 `row_id` 合并 `lfb_modeling_40k.csv` 与 `outputs/tables/m2_test_predictions.csv`（**严格覆盖全部 8,000 行独立 Test Set**）。
2. 按 `area_type`（Inner vs Outer London）与全伦敦 33 个 `borough`，计算 `n, actual_sla_rate, recall, fnr, fpr, precision, f1, median_attendance_sec`，量化 **Outer vs Inner Recall Gap & FNR Gap**，导出 `outputs/tables/db_fairness_by_borough.csv` 与 `outputs/figures/db_fairness_gap.png`（300 DPI）。
3. 逐条诚实完成 **Chapter 8 Responsible Data Mining Checklist**（Privacy/PDPA 0 PII & 禁止逆地理编码、Spatial Fairness、Asymmetric FN>FP Life-Safety Cost、Explainability、Human-in-the-loop Dispatch Only、Concept Drift & Quarterly Retraining），导出 `outputs/tables/db_ch8_checklist.csv`。
4. 撰写 `docs/report_drafts/s06_08_dashboard_ethics.md`（S6 看板使用指引、S7 全部成功指标实测验收 `Test ROC-AUC 0.8405 ≥ 0.82` / `Recall 76.58% ≥ 75%` / `12m MAPE 5.56% < 8%` + Ch 8 Checklist + 8k 空间公平性 + 局限性、S8 结论与建议；请尽量用朴实自然的学术英语撰写、避免 AI 模板词，最终由 M1 统一合稿与降 AI 率；全文课程代码统一用 **`CCS4600`**）。

### 3.3 `report/CCS4600_MP_Group07_Slides.pptx/.pdf`（Issue `#20`）
- 10–12 页最终汇报 PPT，按任务书 10 分钟结构精准切分给 5 人每人 **2.0 分钟**：
  1. CHEN（2.0 min）：Stakeholder、双问题、数据体检与零泄漏设计
  2. PING（2.0 min）：Ch 6 对比、IF-THEN 规则、SMOTE 与双口径
  3. LI（2.0 min）：Ch 7 改进路径、效率权衡、8k 测试与 TreeSHAP
  4. PAN（2.0 min）：57 月季节性、12 月验证与 Heatwave/AFA 灵敏度
  5. SHENG（2.0 min）：Streamlit Live Demo 主操作 + Ch 8 公平性 + 收尾建议
- 组织至少 1 次全员计时彩排，并准备离线静态截图作为网络抖动兜底。

---

## 4. 避坑清单（Streamlit Cloud & Ch 8 雷区）
1. **依赖版本精确锁定（防 Streamlit Cloud `joblib.load` 报错！）**：M3 LI 导出 `models/final_model.joblib` 使用的是 **`scikit-learn==1.6.1`** 与 **`lightgbm==4.6.0`**；请在 `dashboard/requirements.txt` 中精确锁定 `scikit-learn==1.6.1`、`lightgbm==4.6.0`（及 `joblib`、`pandas`、`numpy`、`plotly`、`streamlit`），上线前本地务必验证 `joblib.load` 推理零报错！
2. **绝不把 `overview_incident_group` 传进 `final_model.joblib`，严格对齐 `p > 0.495` 且绝不能漏传 `is_cross_station`**：实时打分器构造单行 DataFrame 时，严格按 `model_metadata.json["feature_columns"]`（与 `schema["dispatch_time_features"]` 一致，共 20 列）顺序填列——注意 `is_cross_station` 在 `schema_config.json` 里位于 `dispatch_only_cols`（不在 `numeric_cols` 中），必须作为数值 `0`/`1` 显式传入并加列数断言；高风险预警判定使用严格大于 **`prob > meta["decision_threshold"]`**（`0.495`），与 `m2_test_predictions.csv` 的 `y_pred_tuned` 100% 保持一致。
3. **公平性审计必须跑在 8k Test Set 上**：切勿用 32k 训练集结果算公平性，避免过拟合掩盖真实漏报差异。
4. **演示前 5 分钟预热云端链接**：Streamlit Cloud 免费版闲置后会休眠，上台前务必先点开预热（同时本地备好 `streamlit run dashboard/app.py` 兜底）。

---

## 5. 验收标准（DoD — 对应 Issues `#17–#20`）
- [ ] `#17`：3 视图框架与全局侧边栏筛选器完成，View 1 实时筛选流畅，`@st.cache_data` 与 `@st.cache_resource` 生效。
- [ ] `#18`：View 2 实时 999 风险仪表盘、Ch 7/SHAP 与 View 3 情景扇形图/AFA 0–40% 滑块全部联调成功；Streamlit Cloud 在线链接可秒开，导出 3 张视图截图 `db_view1..3.png`。
- [ ] `#19`：`notebooks/04_ch8_fairness_audit.ipynb` 在 Google Colab 点击 **Runtime → Run all** 全绿跑通；导出 `db_fairness_by_borough.csv`、`db_ch8_checklist.csv`、`db_fairness_gap.png` 与原创草稿 `s06_08_dashboard_ethics.md`。
- [ ] `#20`：完成 10–12 页终版 PPT（`report/CCS4600_MP_Group07_Slides.pdf/.pptx`）与 ≥1 次 5 人 10 分钟计时彩排；PR 正文包含 `Closes #17`, `Closes #18`, `Closes #19`, `Closes #20`。

---

## 6. 完整 Git 操作命令
```bash
git clone https://github.com/228163-Leo/CCS4600-Mini-Project-Group7-LFB.git
cd CCS4600-Mini-Project-Group7-LFB
git config user.name "SHENG JIAWEI"
git config user.email "226994@student.upm.edu.my"
git checkout -b feat/db-dashboard-ethics

# 本地测试 Streamlit 看板：
pip install -r requirements.txt
streamlit run dashboard/app.py

# 提交推送：
git status
git add notebooks/04_ch8_fairness_audit.ipynb dashboard/ outputs/tables/db_* outputs/figures/db_* docs/report_drafts/s06_08_dashboard_ethics.md report/CCS4600_MP_Group07_Slides.*
git commit -m "feat(db): deploy 3-view Streamlit dashboard, 8k Ch8 fairness audit & final slides (#17-#20)"
git push -u origin feat/db-dashboard-ethics
# 在 GitHub 提 PR 到 main，正文写明：Closes #17, Closes #18, Closes #19, Closes #20
```

---

## 7. 答辩 Q&A 预测题（提前准备）
1. **在 8,000 行独立测试集上，内伦敦和外伦敦的模型 Recall/FNR 差异说明了什么？**  
   （答：外伦敦消防站间距大、基础超时率达 40.6% 远高于内伦敦 25.7%；分群审计能直接检验模型是否在某区域系统性漏报，指导指挥官对高 FNR 行政区采用更保守的预警阈值或高峰前置流动备勤。）
2. **如果现场网络断了或某个模型文件更新了，看板怎么保证稳定和低延迟？**  
   （答：采用 `@st.cache_resource` 常驻缓存 `final_model.joblib`（毫秒级推理）与 `@st.cache_data` 缓存冻结表，且所有文件路径通过 `Path(__file__).resolve().parent.parent` 动态解析，支持云端与本地一键无缝切换。）
3. **你们强调 Human-in-the-loop，为什么不让模型自动控制派车？**  
   （答：999 应急调度涉及公共生命安全，历史记录无法涵盖实时交通封路、天气突变或极端大型事故，模型存在漏报风险；只能作为指挥官的实时决策辅助预警工具，而非替代人工决策。）
4. **看板中 Overview 的 `Incident Group` 筛选器为什么不会引起预测泄漏？**  
   （答：`overview_incident_group` 在 `schema_config.json` 中被严格列为 `overview_only_cols` 与 `forbidden_cols`，仅用于 View 1 历史复盘过滤，View 2 实时预测器严格只向 `final_model.joblib` 传递 `model_metadata.json["feature_columns"]`。）

---

## 8. 可直接复制的完整 AI 辅助开发 Prompt
```text
You are implementing Module M5 (feat/db-dashboard-ethics, GitHub Issues #17, #18, #19, #20) for the UPM CCS4600 Data Mining Mini Project (Group 07 — London Fire Brigade 3-View Streamlit Dashboard & Ch 8 Equity Audit).
Strictly follow `docs/handoffs/05_sheng_jiawei_dashboard_ethics.md` and `docs/coding_standards.md` (V2 SSOT).
ONLY create/edit M5-owned files:
- notebooks/04_ch8_fairness_audit.ipynb
- dashboard/app.py, dashboard/requirements.txt
- outputs/tables/db_fairness_by_borough.csv, db_ch8_checklist.csv
- outputs/figures/db_fairness_gap.png, db_view1_overview.png, db_view2_prediction.png, db_view3_projection.png
- docs/report_drafts/s06_08_dashboard_ethics.md
Do NOT modify `data/processed/*`, `src/*`, `models/*`, or other members' notebooks/outputs.
Requirements:
1. In `dashboard/app.py`, use `ROOT = Path(__file__).resolve().parent.parent`, `@st.cache_data`, and `@st.cache_resource` to build a polished 3-view Streamlit + Plotly app with a global sidebar (Year Range, Inner/Outer/Borough, `overview_incident_group` for Overview only, and What-If / AFA Cut 0–40% slider):
   - View 1 (Overview): headline with finding, 4 KPI cards (Calls, SLA%, FA £, Median Sec), 0-based sorted 33-borough disparity bar chart, and 57-month seasonal + FA share trend.
   - View 2 (Prediction & Ch 8): Ch 7 improvement path (`m2_experiment_log.csv`), TreeSHAP top drivers (`m2_shap_summary.csv`), live 999 SLA Risk Gauge calling `models/final_model.joblib.predict_proba(...)` with exact `model_metadata.json["feature_columns"]` (graceful notice if model not merged yet), plus 8k Test Inner/Outer fairness readout.
   - View 3 (Projection & What-if): 57m historical + 12m forecast fan chart with 80%/95% bands (`ts_forecast_whatif.csv`), live Heatwave +20% / AFA 0–40% slider updating Calls Saved, £ Saved, and SLA relief sensitivity band, plus 12m hold-out error table.
2. In `notebooks/04_ch8_fairness_audit.ipynb`, merge `lfb_modeling_40k.csv` with `outputs/tables/m2_test_predictions.csv` on `row_id` (8,000 untouched Test rows), audit Inner vs Outer London and all 33 boroughs (Recall, FNR, FPR, Precision, F1), export `db_fairness_by_borough.csv`, `db_ch8_checklist.csv`, and `db_fairness_gap.png` (300 DPI, Okabe-Ito), and verify Colab Run-All passes cleanly.
```

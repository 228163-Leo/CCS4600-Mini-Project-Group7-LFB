# CCS4600 Mini Project (Group 07) 开发交接说明书 — 01 Project Lead & Data Engineer (M1)

## 1. 任务基本信息与硬红线
- **负责人：** CHEN SHUAIPENG（Matric: `228163` · GitHub: `@228163-Leo` · Email: `228163@student.upm.edu.my`）
- **角色定位：** M1 — Project Lead & Data Engineer（Group Leader & GitHub 仓库管理员 · 对应官方 Role 1: *Project lead and data engineer*）
- **绑定 GitHub Issues（全量 4 条）：**
  - `#1` Init repo, `.gitignore`, coding standards & `00_colab_template.ipynb`（`M1: Proposal & Freeze`）
  - `#2` Build Official Data Card, GDPR redaction & UPRN placeholder audit（`M1: Proposal & Freeze`）
  - `#3` Implement zero-leakage `src/preprocess.py` & freeze 80/20 contracts（`M1: Proposal & Freeze`）
  - `#4` Integrate report (S1–3, APA, 5 photos), Colab QA, Turnitin & PutraBLAST 6-file zip（`M3: Dashboard, Report & Final`）
- **绑定课程评分点：** Marking Rubric #1 **Data and preparation（3 分）** + Report S1–3/APA/Appendices + 最终交付打包与 PR 治理
- **目标分支：** `main`（初始化、PR 审核与分支保护）/ `feat/p0-data-prep`
- **输出文件前缀：** `p0_*`

### 允许新建 / 修改的文件（零跨分支冲突）
- `README.md`、`requirements.txt`、`.gitignore`、`data/raw/README.md`、`scripts/bootstrap_issues.sh`
- `src/preprocess.py`
- `notebooks/00_colab_template.ipynb`、`notebooks/01_eda_and_preprocessing.ipynb`
- `data/processed/lfb_modeling_40k.csv`、`data/processed/lfb_monthly_57m.csv`、`data/processed/split_indices.json`、`data/processed/schema_config.json`
- `outputs/tables/p0_*.csv`、`outputs/figures/p0_*.png`
- `docs/coding_standards.md`、`docs/data_card.md`、`docs/handoffs/*`、`docs/meeting_notes/*`、`docs/report_drafts/s01_03_intro_data.md`
- `proposal/*`、`report/*`（最终汇总打包）

### 严禁修改 / 提交的红线
- **绝不提交** `data/raw/*.csv` 或 `data/raw/*.xlsx` 原始大文件（>150 MB）以及任何 API Key / Token / 密码 / `submission/*.zip`。
- **数据冻结后严禁擅改** `data/processed/*` 字段名、行数或 `split_indices.json` 折号（若确需修改，必须在群内通告并通知全部 4 位成员 `git pull`）。
- **绝不在 `src/preprocess.py` 中做全局填充、全局缩放、全局编码或全局 SMOTE**（全部统计拟合必须留在 M2/M3 的 CV Pipeline 内）。
- **不要直接改写** M2–M5 专属文件（`02a_`、`02b_`、`03_`、`04_`、`models/*`、`dashboard/*` 及 `m1_/m2_/ts_/db_` 输出）。

---

## 2. `main` 冻结契约规范（由 M1 生产，全组消费）
M1 必须在 Issue `#3` 中生产并冻结以下 **4 个唯一真相源文件**到 `data/processed/`：
1. **`data/processed/lfb_monthly_57m.csv`**（全量 57 个完整连续月 `2022-01..2026-09`，自动截断缺月末的 `2026-10`）：
   - 必须含列：`ym, total_calls, valid_att_cnt, sla_breach_cnt, sla_rate, median_sec, fire_cnt, outdoor_cnt, false_alarm_cnt, afa_cnt, total_cost_gbp, fa_cost_gbp`。
2. **`data/processed/lfb_modeling_40k.csv`**（`2024-01..2026-09` 按 `ym × SLA_Breach` 分层抽样 `40,000` 行，`<10 MB`）：
   - 必须含唯一主键 `row_id`（`0..39999`）、目标 `SLA_Breach`（`0/1`）、派单特征 `is_cross_station`（`0/1`）、分群列 `area_type`（`Inner London`/`Outer London`）与 `borough`、静态/周期特征（`sin/cos` hour & month、`uk_season`、`dist_to_station_km` 仅用 Train 质心计算！）。
   - 必须保留**真实缺失值**供 M2/M3 Pipeline 内部填充。
   - **已修补的两列隔离辅助字段**（均显式写入 `forbidden_cols`，严禁进入正式模型）：
     - `leak_demo_pump_minutes`：仅供 M2 PING 在 Issue `#5` 跑受控有泄漏 vs 无泄漏对照；
     - `overview_incident_group` & `attendance_time_sec`：仅供 M5 SHENG 在 Issue `#17` 侧边栏筛选与 M2 PING 在 Issue `#5` 跑 IQR 异常审计。
3. **`data/processed/split_indices.json`**：
   - `{"random_state": 42, "test_size": 0.20, "n_splits": 5, "train_idx": [32000], "test_idx": [8000], "cv_folds": [32000个0..4]}`。
4. **`data/processed/schema_config.json`**：
   - 明确定义 `numeric_cols`、`low_card_cat_cols`、`high_card_cat_cols`、`dispatch_only_cols`、`call_time_features`、`dispatch_time_features`、`fairness_group_cols`、`overview_only_cols`、`leakage_demo_col`、`forbidden_cols`。

---

## 3. 逐文件详细技术规格与教学/Lab 对齐指引

### 3.1 `src/preprocess.py` & `notebooks/01_eda_and_preprocessing.ipynb`（Issues `#2`, `#3`）
严格对齐 `Act3-Chapter4-Part2.docx`、`CCS4600_Ch5Lab_228163.ipynb` 与 `Chapter4_Session1 & Session2` 讲义：
- 读取 `data/raw/` 全部官方 LFB 文件（支持 `.csv` 或 `.xlsx`，自动跳过 `Metadata.xlsx`），保持 `raw` 不动，操作 `df = raw.copy()`。
- 打印并验证：合并行数（`2022+`）、去重数、不完整月末自动截断日志（`2026-10` 缺 Oct 31 → 截断至 `2026-09` 得 57 月）、住宅 `Dwelling` 的 `Postcode_full` / `Lat/Lon` 100% GDPR 脱敏缺失率、`UPRN` 占位值计数。
- 计算 `dist_to_station_km` 时**仅使用 `train_idx` 的各消防站坐标中位数作为质心**，杜绝空间泄漏。
- 导出 `outputs/tables/p0_quality_summary.csv` 与 3 张 300 DPI Okabe-Ito 配色 EDA 图（`p0_borough_sla_disparity.png`、`p0_monthly_57m_trend.png`、`p0_cross_station_impact.png`）。

### 3.2 `scripts/bootstrap_issues.sh`（Issue `#1` 落地建单）
- 推送 `main` 后执行 `gh auth login && bash scripts/bootstrap_issues.sh`，自动在 `228163-Leo/CCS4600-Mini-Project-Group7-LFB` 创建全部 Labels、3 个 Milestones（`M1`、`M2`、`M3`）以及 `#1–#20` 共 20 条严格指派给 5 位组员的 Issues。

### 3.3 最终整合与 PutraBLAST 6 件套（Issue `#4`）
- 汇总 5 位成员在 `docs/report_drafts/` 下的原创英文草稿，整合成 `report/CCS4600_MP_Group07.pdf`（正文严格 **≤ 12 页**，不含附录；**封面含 5 人姓名、学号、角色与 5 张证件照**；APA 参考文献；附录含会议纪要、任务清单与 AI 工具声明）。
- 在提交前对 `01`、`02a`、`02b`、`03`、`04` 全部 5 本 Notebook 做 Google Colab `Runtime → Run all` 终审。
- 在 Turnitin（Class ID `56048146` / Key `PTY8-AE6R-P9ZV-XPQ7`）确认 Similarity `< 20%`（并确保全员人工原创使 AI writing `< 20%`），导出首页 `CCS4600_MP_Group07_Turnitin.pdf` 并打包 PutraBLAST 6 件套（`Data.zip < 25 MB`）。

---

## 4. 避坑清单（组长红线）
1. **绝不把 `IncidentGroup`、`SpecialServiceType`、`NumCalls` 放入模型特征**：已放进 `forbidden_cols`，仅允许 `overview_incident_group` 用于 View 1 描述性筛选。
2. **先全量 57 月聚合，再做 40k 分层抽样**：切勿对抽样后的 4 万行做月度总量汇总。
3. **验证 `train_idx ∩ test_idx == ∅`**：确保 32k 训练与 8k 测试零重叠，且 `lfb_modeling_40k.csv` 体积 `< 10 MB`。
4. **分支保护顺序**：先推送首次 `main` 提交，再到 GitHub `Settings → Rules → Rulesets` 开启 `main` 分支保护（`Require a pull request before merging`）。

---

## 5. 验收标准（DoD — 对应 Issues `#1–#4`）
- [ ] `#1`：目录树、`README.md`、`.gitignore`、`docs/coding_standards.md`、`notebooks/00_colab_template.ipynb` 已推至 `main`；`bootstrap_issues.sh` 已跑通生成 20 条 Issues 且全员接受 Collaborator 邀请。
- [ ] `#2`：`docs/data_card.md` 完整记录 39 个字段、GDPR 100% 住宅脱敏实测、UPRN 占位审计与禁止入模黑名单。
- [ ] `#3`：`src/preprocess.py` 与 `notebooks/01_eda_and_preprocessing.ipynb` 无报错跑通（Colab Run-All 通过）；`data/processed/` 4 份契约文件（`<15 MB`）、`p0_quality_summary.csv` 与 3 张 `p0_*.png` 均已冻结入库。
- [ ] `#4`：全组 5 本 Notebook 均通过 Colab 端到端复现检查；最终报告 ≤12 页（含 5 人证件照）、Turnitin `<20%`、PutraBLAST 6 件套命名全部符合 `CCS4600_MP_Group07.*`。

---

## 6. 完整 Git 操作命令
```bash
cd "/Users/leo/Desktop/UPM/Sem 1 2026:2027/CCS4600/Mini Project/lfb-mini-project"
git init -b main
git config user.name "CHEN SHUAIPENG"
git config user.email "228163@student.upm.edu.my"
git remote add origin https://github.com/228163-Leo/CCS4600-Mini-Project-Group7-LFB.git

# 1. 跑通预处理冻结数据（确保 data/raw/ 已放好官方 LFB 原始文件）
python3 src/preprocess.py

# 2. 确认 git status 未包含 data/raw/*.csv 或 *.xlsx
git status
git add .
git commit -m "chore(init): freeze Group07 V2 scaffold, preprocess.py, 40k/57m contracts, and handoffs"
git push -u origin main

# 3. 一键批量创建全部 20 条 GitHub Issues
gh auth login
bash scripts/bootstrap_issues.sh
```

---

## 7. 答辩 Q&A 预测题（提前准备）
1. **为什么把 `IncidentGroup` 和 `NumCalls` 也列为泄漏特征剔除，而不只剔除到达时间？**  
   （答：`IncidentGroup` 如 Fire vs False Alarm 是消防员到场核实后的结案分类，`NumCalls` 是事件发酵期间持续累积的报警数，接警瞬间均未知；保留它们会造成隐性 Target Leakage。仅保留 `overview_incident_group` 供 View 1 历史统计使用。）
2. **为什么要截断 `2026-10` 并使用 57 个完整月，而不是直接用全部原始数据？**  
   （答：审计发现 `2026-10` 仅记录至 10 月 30 日、缺失 10 月 31 日，直接纳入月度展望会制造虚假的月末下跌趋势偏差；截断至 `2026-09` 得到 57 个无断口完整月。）
3. **为什么不把缺失值填充和 `StandardScaler` 写在 `src/preprocess.py` 里一次性做完？**  
   （答：在划分 Train/Test 或 CV 之前做全局统计填充/缩放会把测试集分布泄漏进训练集，违背 Ch 4/Ch 7 零泄漏铁律；`preprocess.py` 仅做行级确定性清洗与 80/20 切分冻结，统计变换一律在各折 Pipeline 内部拟合。）
4. **怎么证明这份数据符合马来西亚 PDPA 2010（2024 修订）隐私合规要求？**  
   （答：实测审计证实全部 243,908 条住宅记录的 `Postcode_full`、经纬度与精确坐标已被伦敦消防局官方 100% 脱敏隐藏，仅保留 50 米粗网格与行政区，含 0 PII，且我们严禁做住宅逆地理编码。）

---

## 8. 可直接复制的完整 AI 辅助开发 Prompt
```text
You are assisting M1 (Group Leader & Data Engineer: CHEN SHUAIPENG, 228163, @228163-Leo) for the UPM CCS4600 Data Mining Mini Project (Group 07 — London Fire Brigade SLA-Breach Prediction & Demand Projection), covering GitHub Issues #1–#4.
Strictly follow `docs/handoffs/01_chen_shuaipeng_lead_data.md` and `docs/coding_standards.md` (V2 Single Source of Truth).
ONLY create/edit M1-owned files (`README.md`, `.gitignore`, `requirements.txt`, `scripts/bootstrap_issues.sh`, `src/preprocess.py`, `notebooks/00_colab_template.ipynb`, `notebooks/01_eda_and_preprocessing.ipynb`, `data/processed/*`, `outputs/tables/p0_*`, `outputs/figures/p0_*`, `docs/data_card.md`, `docs/coding_standards.md`, `docs/report_drafts/s01_03_intro_data.md`).
Enforce every V2 contract:
1. NEVER commit `data/raw/*.csv` or `*.xlsx` and NEVER perform global imputation, scaling, encoding, or SMOTE before splitting.
2. Truncate incomplete trailing months (e.g., 2026-10 ending Oct 30) to export full-population `data/processed/lfb_monthly_57m.csv` (2022-01..2026-09).
3. Export stratified 40,000-row `data/processed/lfb_modeling_40k.csv` (2024-01..2026-09) preserving real NaNs, computing `dist_to_station_km` strictly from `train_idx` station medians, constructing `is_cross_station`, `area_type`, `uk_season`, cyclical `sin/cos` hour & month, and isolating `leak_demo_pump_minutes` (Issue #5 only) and `overview_incident_group` (Issue #17 only) inside `forbidden_cols`.
4. Freeze `data/processed/split_indices.json` (80% Train = 32,000 w/ 5-fold `cv_folds` + 20% Test = 8,000, `random_state=42`) and `data/processed/schema_config.json`.
5. Produce `outputs/tables/p0_quality_summary.csv` and 3 Okabe-Ito 300 DPI EDA figures (`p0_*.png`), and ensure `01_eda_and_preprocessing.ipynb` runs top-to-bottom cleanly.
```

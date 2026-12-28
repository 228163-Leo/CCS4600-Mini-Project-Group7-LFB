# CCS4600 Mini Project (Group 07) 开发交接说明书 — 02 Ch 6 Prediction & Rules Modeller (M2)

## 1. 任务基本信息与硬红线
- **负责人：** PING WENCHAO（Matric: `226969` · GitHub: `@pingwenchao` · Email: `226969@student.upm.edu.my`）
- **角色定位：** M2 — Ch 6 Prediction & Rules Modeller（对应官方 Role 2A: *Prediction modeller — Ch 4 Diagnostics, Ch 6 Core Models, IF-THEN Rules & Imbalance Audit*）
- **绑定 GitHub Issues（全量 4 条）：**
  - `#5` Run controlled leakage check & IQR/IsolationForest anomaly diagnostic（`M2: Modelling & Projection` · Deps: `#3`）
  - `#6` Train Dummy + 4 Ch 6 models on 32k 5-fold CV (Call vs Dispatch)（`M2: Modelling & Projection` · Deps: `#3`）
  - `#7` Compare Default vs `class_weight` vs Pipeline-inside SMOTE + depth-3 IF-THEN rules（`M2: Modelling & Projection` · Deps: `#6`）
  - `#8` Export `m1_` artifacts, verify Colab Run-All & draft Report Sections 4.1–4.2（`M3: Dashboard, Report & Final` · Deps: `#5`, `#7`）
- **绑定课程评分点：** Marking Rubric #2 **Prediction modelling（3 分）** + Rubric #1 防泄漏与异常审计实证
- **目标分支：** `feat/m1-ch6-models`
- **输出文件前缀：** `m1_*`

### 允许新建 / 修改的文件（零跨分支冲突）
- `notebooks/02a_ch6_baseline_models.ipynb`
- `outputs/tables/m1_ch6_metrics.csv`
- `outputs/tables/m1_leakage_smote.csv`
- `outputs/tables/m1_dt_rules.txt`
- `outputs/figures/m1_roc_curves.png`
- `outputs/figures/m1_confusion_matrices.png`
- `outputs/figures/m1_dt_depth3_rules.png`
- `outputs/figures/m1_call_vs_dispatch_auc.png`
- `docs/report_drafts/s04a_ch6.md`

### 严禁修改的冻结文件
- `data/processed/*`、`src/preprocess.py`（只读！）
- `notebooks/00_*`、`01_*`、`02b_*`、`03_*`、`04_*`
- `models/*`、`dashboard/*`、`README.md`、`requirements.txt`、`docs/coding_standards.md`
- 其他成员的输出文件（`p0_*`、`m2_*`、`ts_*`、`db_*`）

---

## 2. `main` 现有冻结契约速查（依赖 Issue `#3` 完成后读取）
继承 `notebooks/00_colab_template.ipynb` 中的双模式加载器（Colab 直接读 GitHub Raw URL，本地自动读相对路径），加载：
- **`data/processed/lfb_modeling_40k.csv`**：`40,000` 行，主键 `row_id`，二分类标签 `SLA_Breach`（`1` = `>360s`，约 `33.5%`）。
- **`data/processed/split_indices.json`**：
  - **`train_idx`（32,000 行）**：M2 **所有评估必须严格只在 `train_idx` 的 5 折 `cv_folds` 上执行**！
  - **`test_idx`（8,000 行）**：**严禁触碰！** 留给 M3 LI 在 Issue `#11` 做唯一一次最终测试及 M5 SHENG 在 Issue `#19` 做 Ch 8 公平性审计。
- **`data/processed/schema_config.json`**：
  - `numeric_cols`、`low_card_cat_cols`、`high_card_cat_cols`（`borough`, `incident_station_ground`, `property_type`, `postcode_district`）
  - `call_time_features`（不含 `is_cross_station`）与 `dispatch_time_features`（含 `is_cross_station`）
  - `leakage_demo_col`：`leak_demo_pump_minutes`（**仅限 Issue `#5` 受控泄漏演示 Cell 使用，严禁进入 `#6`/`#7` 任何正式模型！**）
  - `overview_only_cols`：`overview_incident_group`（禁止入模）与 `attendance_time_sec`（仅限 `#5` IQR 异常诊断，禁止入模！）

---

## 3. 逐文件详细技术规格与教学/Lab 对齐指引

### 3.1 `notebooks/02a_ch6_baseline_models.ipynb`（覆盖 Issues `#5–#8`）
严格对齐 `Act3-Chapter4-Part2.docx`（Part C2 泄漏对照、Part C3 SMOTE、Part C4 5-Fold Leak-Free Pipeline）、`CCS4600_Ch5Lab_228163.ipynb`（Task D/E）、`Chapter6_Session1`（决策树、IF-THEN 规则、Naïve Bayes）与 `Chapter7_Session1`（Slide 15 全指标表）：

1. **Cell 1–2（Colab Setup & 冻结 32k 5-Fold 加载）**
   - 复用 `00_colab_template.ipynb` 加载器，`RANDOM_STATE = 42`，构建 `train_df`（32,000 行）与自定义 5 折元组 `cv_splits = [(np.where(folds != k)[0], np.where(folds == k)[0]) for k in range(5)]`。
2. **Cell 3（Issue `#5` — 精简受控泄漏对照 + IQR & IsolationForest 异常诊断）**
   - **受控泄漏对照（复刻 Ch 4 Lab Part C2）**：在相同 32k 5 折上对比 `LogisticRegression`：① 错误加入 `leak_demo_pump_minutes`（Leaky）vs ② 严格只用 `dispatch_time_features`（Zero-Leakage），定量证明事后字段如何虚抬分数。
   - **异常值诊断（复刻 Ch 5 Lab Task E & Ch 5b Lab C1/C3）**：对 `train_df["attendance_time_sec"]` 计算 `Q1, Median, Q3, IQR, Upper Fence (Q3 + 1.5*IQR)` 及离群比例；再对 `["easting_rounded", "northing_rounded", "hour", "dist_to_station_km"]` 跑 `IsolationForest(contamination=0.01, random_state=0)`，论证为何保留真实延误案例（*Anomaly ≠ Error*）。
3. **Cell 4（标准无泄漏 `ColumnTransformer` 工厂函数）**
   - `build_preprocessor(feature_cols, dense_output=False)`：
     - 数值列（**必须并入 `dispatch_only_cols`**，即 `numeric_pool = set(schema["numeric_cols"]) | set(schema.get("dispatch_only_cols", []))`，防止 `remainder="drop"` 静默丢弃 `is_cross_station`！）：`Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())])`
     - 低基数类别：`Pipeline([("imp", SimpleImputer(strategy="most_frequent")), ("oh", OneHotEncoder(handle_unknown="ignore", sparse_output=not dense_output))])`
     - 高基数类别：`Pipeline([("imp", SimpleImputer(strategy="most_frequent")), ("te", TargetEncoder(random_state=42))])`（对齐 Ch 4 Session 2 Slide 11！）
4. **Cell 5（Issue `#6` — Dummy + 4 类 Ch 6 核心模型 & Call-Time vs Dispatch-Time 双口径）**
   - 在**完全相同的 32k 5 折**上分别运行 **Dispatch-Time（含 `is_cross_station`）** 与 **Call-Time（不含 `is_cross_station`）** 两套特征集：
     1. **`E0_Dummy_Majority`**：`DummyClassifier(strategy="most_frequent")`
     2. **`Ch6_LogisticRegression`**：`LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)`
     3. **`Ch6_DecisionTree`**：`DecisionTreeClassifier(max_depth=6, min_samples_leaf=50, class_weight="balanced", random_state=42)`
     4. **`Ch6_GaussianNB`**：`GaussianNB()`（传 `dense_output=True`！）
     5. **`Ch6_kNN`**：`KNeighborsClassifier(n_neighbors=15, n_jobs=-1)`
   - 计算全指标（5 折 `mean ± std` + OOF 概率）：`ROC-AUC`、`PR-AUC (average_precision)`、`F1`、`Recall`、`Precision`、`MCC (matthews_corrcoef)`、`Brier Score (brier_score_loss)`、`Accuracy`、`train_time_s`。
   - 导出 **`outputs/tables/m1_ch6_metrics.csv`**（供 M3 LI 在 Issue `#10` 直接对齐 `E0`/`E1` 基线！），并绘制 `m1_roc_curves.png`、`m1_confusion_matrices.png`、`m1_call_vs_dispatch_auc.png`（300 DPI，Okabe-Ito 配色）。
5. **Cell 6（Issue `#7` — Default vs `class_weight` vs Pipeline 内 `SMOTE` + Depth-3 IF-THEN 规则）**
   - **不平衡对照（复刻 Ch 4 Lab Part C3）**：对 `LogisticRegression`（Dispatch-Time 特征）在 32k 5 折内对比：① `Default`、② `class_weight="balanced"`、③ `imblearn.pipeline.Pipeline([("prep", build_preprocessor(..., dense_output=True)), ("smote", SMOTE(random_state=42)), ("clf", LogisticRegression(max_iter=1000))])`，打印训练折重采样前后计数与 Precision/Recall/F1/AUC 权衡，连同 `#5` 泄漏对照导出至 **`outputs/tables/m1_leakage_smote.csv`**。
   - **可读 IF-THEN 规则（复刻 Ch 6 Slide 15 & Ch 5 Lab Task D）**：在 `train_df` 上训练 `DecisionTreeClassifier(max_depth=3, class_weight="balanced", random_state=42)`，调用 `export_text()` 输出可读规则至 **`outputs/tables/m1_dt_rules.txt`**，并绘制清晰决策树图 **`outputs/figures/m1_dt_depth3_rules.png`**。

### 3.2 `docs/report_drafts/s04a_ch6.md`（Issue `#8`）
- 本人原创英文撰写 450–650 词草稿（严禁直接粘贴 AI 整段文字，确保 Turnitin AI `<20%`），覆盖：泄漏对照结论、异常值保留依据、4 类 Ch 6 模型全指标对比、Call-Time (~0.714) vs Dispatch-Time (~0.772+) 双口径透明度、`SMOTE` vs `class_weight` 权衡，以及 2–3 条浅层决策树业务规则解读。

---

## 4. 避坑清单（CCS4600 评分红线 / Colab 陷阱）
1. **绝对不能碰 8,000 行 `test_idx`**：所有分数与图（ROC / 混淆矩阵）必须基于 32k `train_df` 的 5 折 Out-of-Fold（OOF）结果。
2. **`SMOTE` 必须包在 `imblearn.pipeline.Pipeline` 内**：不可用 `sklearn.pipeline.Pipeline`（会报错），更严禁在 5 折外部先 `fit_resample` 再切分（严重泄漏！）。
3. **`GaussianNB` 需密集矩阵**：确保调用 `build_preprocessor(..., dense_output=True)`。
4. **切勿误把 `overview_incident_group` 或 `attendance_time_sec` 混进特征列表**：始终从 `schema["call_time_features"]` / `schema["dispatch_time_features"]` 读取列名。

---

## 5. 验收标准（DoD — 对应 Issues `#5–#8`）
- [ ] `#5`：完成受控泄漏对照（`m1_leakage_smote.csv`）与 IQR + `IsolationForest` 诊断。
- [ ] `#6`：在冻结 32k 5 折上跑完 Dummy + 4 类 Ch 6 模型（含 `GaussianNB`）的 Call-Time 与 Dispatch-Time 双口径评估，导出 `m1_ch6_metrics.csv`（含 `MCC` & `Brier`）。
- [ ] `#7`：完成 Default / `class_weight` / Pipeline 内 `SMOTE` 对照，并导出深度 3 决策树 `m1_dt_rules.txt` 与 `m1_dt_depth3_rules.png`。
- [ ] `#8`：`notebooks/02a_ch6_baseline_models.ipynb` 在 Google Colab 点击 **Runtime → Run all** 零报错且全部输出可见；4 张 300 DPI 图与原创英文草稿 `docs/report_drafts/s04a_ch6.md` 齐全；PR 正文包含 `Closes #5`, `Closes #6`, `Closes #7`, `Closes #8`。

---

## 6. 完整 Git 操作命令
```bash
git clone https://github.com/228163-Leo/CCS4600-Mini-Project-Group7-LFB.git
cd CCS4600-Mini-Project-Group7-LFB
git config user.name "PING WENCHAO"
git config user.email "226969@student.upm.edu.my"
git checkout -b feat/m1-ch6-models

# 在 Colab 完成运行并下载保存 notebook 与 outputs/*/m1_* 后：
git status
git add notebooks/02a_ch6_baseline_models.ipynb outputs/tables/m1_* outputs/figures/m1_* docs/report_drafts/s04a_ch6.md
git commit -m "feat(m1): complete Ch6 baseline models, leakage/SMOTE ablations, IF-THEN rules (#5-#8)"
git push -u origin feat/m1-ch6-models
# 在 GitHub 提 PR 到 main，正文写明：Closes #5, Closes #6, Closes #7, Closes #8
```

---

## 7. 答辩 Q&A 预测题（提前准备）
1. **为什么你们要同时报告 Call-Time（无 `is_cross_station`）和 Dispatch-Time（含 `is_cross_station`）两套结果？**  
   （答：`is_cross_station` 在指挥台派车分配瞬间已知，但接通电话第 0 秒尚未知；双口径透明报告既展示了真实派单场景下的强判别力，又向评委诚实量化了纯接警时的性能下界，杜绝任何泄漏争议。）
2. **为什么要专门报告 `MCC` 和 `Brier Score`，有 F1 和 ROC-AUC 还不够吗？**  
   （答：对齐 Ch 7 Slide 15——`MCC` 在 33.5% 不平衡下综合考量混淆矩阵全部四格，`Brier Score` 衡量预测概率的校准质量；999 看板向指挥官显示“超时概率 74%”，概率校准度至关重要。）
3. **`class_weight="balanced"` 和 Pipeline 内 `SMOTE` 哪个更适合 LFB 表格数据？**  
   （答：两者均显著提升超时 Recall、降低漏报风险；`SMOTE` 虽平衡训练样本但在高维混合类别编码后可能引入边界噪声且增加训练耗时，实测结果可直接用 `m1_leakage_smote.csv` 量化论证。）
4. **既然最后上线的是树集成模型，为什么还要做深度 3 的决策树 `export_text()`？**  
   （答：深度 3 浅树能提炼出指挥官一眼看懂的透明 IF-THEN 业务规则，如 `IF is_cross_station == 1 AND area_type == Outer London THEN High Breach Risk`，兼顾 Ch 6 教学核心与业务可解释性。）

---

## 8. 可直接复制的完整 AI 辅助开发 Prompt
```text
You are implementing Module M2 (feat/m1-ch6-models, GitHub Issues #5, #6, #7, #8) for the UPM CCS4600 Data Mining Mini Project (Group 07 — London Fire Brigade SLA-Breach Prediction).
Strictly follow `docs/handoffs/02_ping_wenchao_ch6_models.md` and `docs/coding_standards.md` (V2 SSOT).
ONLY create/edit M2-owned files:
- notebooks/02a_ch6_baseline_models.ipynb
- outputs/tables/m1_ch6_metrics.csv, m1_leakage_smote.csv, m1_dt_rules.txt
- outputs/figures/m1_roc_curves.png, m1_confusion_matrices.png, m1_dt_depth3_rules.png, m1_call_vs_dispatch_auc.png
- docs/report_drafts/s04a_ch6.md
Do NOT modify `data/processed/*`, `src/*`, `models/*`, `dashboard/*`, or any other member's notebooks/outputs.
Requirements:
1. Load frozen `lfb_modeling_40k.csv`, `split_indices.json`, and `schema_config.json` using the dual-mode Colab/local loader (`RANDOM_STATE = 42`). Evaluate EXCLUSIVELY on the 32,000 `train_idx` rows using the exact 5 folds in `split_indices.json["cv_folds"]`. NEVER touch `test_idx`.
2. Issue #5: Run a controlled leakage ablation comparing LogisticRegression WITH `leak_demo_pump_minutes` vs zero-leakage `dispatch_time_features`, plus an IQR & `IsolationForest(contamination=0.01, random_state=0)` anomaly diagnostic on `attendance_time_sec` and spatial/time numerics.
3. Issue #6: Build a leak-free `ColumnTransformer` (median + StandardScaler for numerics; mode + OneHotEncoder for low-card categoricals; mode + sklearn `TargetEncoder(random_state=42)` for high-card categoricals). Compare `DummyClassifier`, `LogisticRegression`, `DecisionTreeClassifier`, `GaussianNB` (dense), and `KNeighborsClassifier` on BOTH `call_time_features` (no `is_cross_station`) and `dispatch_time_features` (with `is_cross_station`). Export full metrics (ROC-AUC, PR-AUC, F1, Recall, Precision, MCC, Brier, Accuracy, train time) to `outputs/tables/m1_ch6_metrics.csv`.
4. Issue #7: Compare Default vs `class_weight="balanced"` vs `imblearn.pipeline.Pipeline` with `SMOTE` strictly inside the 5 folds (`m1_leakage_smote.csv`), and fit a depth-3 DecisionTree to export `export_text()` IF-THEN rules (`m1_dt_rules.txt`) and tree visual (`m1_dt_depth3_rules.png`).
5. Save all 4 charts at 300 DPI with Okabe-Ito palette and verify `02a_ch6_baseline_models.ipynb` runs top-to-bottom on Google Colab with all outputs visible.
```

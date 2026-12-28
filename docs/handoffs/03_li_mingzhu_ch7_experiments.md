# CCS4600 Mini Project (Group 07) 开发交接说明书 — 03 Ch 7 Experimentation, XAI & Efficiency (M3)

## 1. 任务基本信息与硬红线
- **负责人：** LI MINGZHU（Matric: `226820` · GitHub: `@226820-blip` · Email: `226820@student.upm.edu.my`）
- **角色定位：** M3 — Ch 7 Experimentation, XAI & Efficiency Engineer（对应官方 Role 2B: *Prediction modeller — All 4 Ch 7 Areas, ≥10-Run Experiment Log, Single-Touch 8k Test & TreeSHAP*）
- **绑定 GitHub Issues（全量 4 条）：**
  - `#9` Ch 7 Tuning (Random + Optuna Bayesian) & Feature Selection/PCA in 32k CV（`M2: Modelling & Projection` · **已优化 Deps: `#3`，可与 PING 同步并行开工！**）
  - `#10` Ch 7 Ensembles (RF/LGBM/XGB/Stacking), Efficiency & ≥10-run Exp Log（`M2: Modelling & Projection` · Deps: `#6`, `#9`）
  - `#11` Final 8k Hold-out Test (once!), TreeSHAP XAI & export `final_model.joblib`（`M3: Dashboard, Report & Final` · Deps: `#10`）
  - `#12` Verify Colab Run-All reproducibility & draft Report Sections 4.3–4.4（`M3: Dashboard, Report & Final` · Deps: `#11`）
- **绑定课程评分点：** Marking Rubric #3 **Model improvement experiments (Chapter 7)（4 分，单项最高！）** + Rubric #2 最终模型可解释性（TreeSHAP）
- **目标分支：** `feat/m2-ch7-experiments`
- **输出文件前缀：** `m2_*` + `models/*`

### 允许新建 / 修改的文件（零跨分支冲突）
- `notebooks/02b_ch7_experiments_shap.ipynb`
- `models/final_model.joblib`
- `models/model_metadata.json`
- `outputs/tables/m2_experiment_log.csv`
- `outputs/tables/m2_efficiency_table.csv`
- `outputs/tables/m2_test_predictions.csv`
- `outputs/tables/m2_shap_summary.csv`
- `outputs/figures/m2_improvement_path.png`
- `outputs/figures/m2_feature_selection_vs_score.png`
- `outputs/figures/m2_threshold_tuning.png`
- `outputs/figures/m2_shap_beeswarm.png`
- `outputs/figures/m2_shap_waterfall_case.png`
- `docs/report_drafts/s04b_ch7.md`

### 严禁修改的冻结文件
- `data/processed/*`、`src/*`（只读！）
- `notebooks/00_*`、`01_*`、`02a_*`、`03_*`、`04_*`
- `dashboard/*`、`README.md`、`requirements.txt`、`docs/coding_standards.md`
- 其他成员的输出文件（`p0_*`、`m1_*`、`ts_*`、`db_*`）

---

## 2. `main` 现有冻结契约速查 & 下游交付契约
- **上游输入（只读）**：
  - `data/processed/lfb_modeling_40k.csv`、`split_indices.json`、`schema_config.json`（Issue `#3` 冻结后即可立即启动 `#9`！）
  - `outputs/tables/m1_ch6_metrics.csv`（**已随 PR `#21` 合入 `main`**，直接用于 `#10` 对齐 `E0_Dummy_Majority` = `0.5000` 与 `E1_Best_Ch6` Dispatch-Time 基线：`Ch6_DecisionTree(d=6)` = `0.8093 ± 0.0022` / `Ch6_LogisticRegression` = `0.8077 ± 0.0032`）。
  - **⚠️ `is_cross_station` Schema 防坑必读**：在 `schema_config.json` 中，`is_cross_station` 单独放在 `dispatch_only_cols`（不在 `numeric_cols` 内）！构造 `ColumnTransformer(remainder="drop")` 时，**必须显式合并** `numeric_pool = set(schema["numeric_cols"]) | set(schema.get("dispatch_only_cols", []))` 并断言 `set(num_cols + low_cols + high_cols) == set(dispatch_cols)`（共 20 列），严禁静默丢弃 `is_cross_station`！
  - **严格铁律**：所有 Ch 7 调参、特征选择、PCA、集成对比与阈值扫描**只能使用 `train_idx`（32,000 行）上的 5 折 `cv_folds`**；**`test_idx`（8,000 行）只能在 Issue `#11` 对唯一最终定型模型评估 1 次！**
- **下游交付契约（供 M5 SHENG 在 Issues `#18` & `#19` 消费）**：
  1. **`models/final_model.joblib`**：完整端到端 `sklearn.pipeline.Pipeline`（直接接受含 `schema["dispatch_time_features"]` 列的原始 DataFrame 并支持 `.predict_proba(X)`，**严禁内含自定义 lambda / FunctionTransformer**，确保 Streamlit Cloud `joblib.load` 零报错）。
  2. **`models/model_metadata.json`**：
     ```json
     {
       "model_name": "Tuned LightGBM (Dispatch-Time)",
       "feature_columns": ["...exact order from schema['dispatch_time_features']..."],
       "decision_threshold": 0.42,
       "cv_roc_auc_mean": 0.0,
       "cv_roc_auc_std": 0.0,
       "cv_f1_mean": 0.0,
       "test_roc_auc": 0.0,
       "test_pr_auc": 0.0,
       "test_f1": 0.0,
       "test_recall": 0.0,
       "test_precision": 0.0,
       "test_mcc": 0.0,
       "test_brier": 0.0,
       "train_time_s": 0.0,
       "predict_ms_per_record": 0.0,
       "model_size_mb": 0.0
     }
     ```
  3. **`outputs/tables/m2_test_predictions.csv`**：8,000 行，`row_id, y_true, y_prob, y_pred_default, y_pred_tuned`（供 M5 SHENG `#19` 直接跑 8k Test 公平性审计）。
  4. **`outputs/tables/m2_shap_summary.csv`**：列 `feature, mean_abs_shap`（降序排列，供 M5 看板 View 2 交互展示）。

---

## 3. 逐文件详细技术规格与教学/Lab 对齐指引

### 3.1 `notebooks/02b_ch7_experiments_shap.ipynb`（覆盖 Issues `#9–#12`）
严格对齐 [CCS4600 Mini Project.docx](file:///Users/leo/Desktop/UPM/Sem%201%202026:2027/CCS4600/Mini%20Project/CCS4600%20Mini%20Project.docx) p.3–4 **Ch 7 全部 4 大领域 + 同折单变量 ≥10–12 组实验日志 + 改进路径图 + TreeSHAP**：

#### 推荐 12 组同折单变量实验路线（全部在 32k `cv_splits` 上完成，含诚实负结果！）
| Exp ID | Ch 7 所属领域 | 相对上一最佳的单一改动 | 记录要点 |
| :-: | :--- | :--- | :--- |
| **E0** | Baseline | `DummyClassifier(most_frequent)`（与 `#6` `m1_ch6_metrics.csv` 对齐） | 起点（AUC 0.500） |
| **E1** | Ch 6 Best | 最佳 Ch 6 单模型（对齐 `m1_ch6_metrics.csv`：`DecisionTree(d=6)` `0.8093` / `LogisticRegression` `0.8077`） | 对齐 `#6` 实测起点 |
| **E2** | Area 3 · Bagging | 切换为 `RandomForestClassifier(n_estimators=200, class_weight="balanced", random_state=42)` | 报告 5 折 mean ± std |
| **E3** | Area 3 · Boosting 1 | 切换为 `LGBMClassifier(class_weight="balanced", random_state=42)` | 预期跃升至 ~0.817+ |
| **E4** | Area 3 · Boosting 2 | 对比 `XGBClassifier(scale_pos_weight=..., random_state=42)` | 与 E3 同折对比 |
| **E5** | Area 2 · Filter | 在最佳树 Pipeline 内部加 `SelectKBest(mutual_info_classif, k=...)`（扫 `k` 值绘图） | 若微降，诚实记 `No` |
| **E6** | Area 2 · Wrapper/Embedded | 在 Pipeline 内部换为 `SelectFromModel` / `RFE` 选最优特征子集 | 绘制 `m2_feature_selection_vs_score.png` |
| **E7** | Area 2 · Extraction (PCA) | 在 Pipeline 内部加 `PCA(n_components=0.95)` | **典型诚实负结果（树+PCA 降分 → 记 `No`）** |
| **E8** | Area 1 · Tuning (Random) | 对 **RandomForest** 与 **LightGBM**（≥2 模型！）做 `RandomizedSearchCV`（严格在 32k CV 内） | 记录搜索空间、最优超参、前后分数 |
| **E9** | Area 1 · Tuning (Bayesian) | 对 **LightGBM** 与 **XGBoost** 做 `Optuna` 贝叶斯优化（25–30 trials，严格优化 32k 5 折均值） | 记录搜索空间、最优超参、前后分数 |
| **E10** | Area 3 · Stacking / Voting | 对比 **Soft Voting** 与 **StackingClassifier**（`Tuned LGBM + Tuned XGB + Tuned RF`，meta=`LogisticRegression`） | 对比最佳单模型 + 折间波动 std |
| **E11** | Area 4 · Efficiency & Threshold | 实测候选模型（LogReg、Tuned RF、Tuned LGBM、Tuned XGB、Stacking）的**训练耗时 (s)、单条推理延迟 (ms/call，测 1000 次单行均值)、`.joblib` 体积 (MB)**；按 **Occam's Razor** 为 999 实时调度选定最终模型 + 在 32k OOF 概率上扫描阈值锁定高 Recall（≥0.75）业务阈值 | 导出 `m2_efficiency_table.csv` & `m2_threshold_tuning.png` |

#### Issue `#11` 锁定测试与 TreeSHAP 收尾
1. 用全部 32,000 行 `train_idx` 重训最终选定的端到端 Pipeline；
2. **首次且仅此一次**在封存的 8,000 行 `test_idx` 上推理，输出 `ROC-AUC, PR-AUC, F1, Recall, Precision, MCC, Brier Score`，校验是否达成 `ROC-AUC ≥ 0.82` & `Recall ≥ 0.75`；
3. 导出 `models/final_model.joblib`、`models/model_metadata.json`、`outputs/tables/m2_test_predictions.csv`；
4. 使用 `shap.TreeExplainer` 对预处理后的测试子样本（如 2,000 行）计算 SHAP 值：
   - 导出 `outputs/tables/m2_shap_summary.csv`
   - 绘制全局蜂群图 `outputs/figures/m2_shap_beeswarm.png`（300 DPI）
   - 挑选测试集中 1 条真实超时的高风险 999 案例，绘制单案瀑布图 `outputs/figures/m2_shap_waterfall_case.png`（300 DPI）。

### 3.2 `docs/report_drafts/s04b_ch7.md`（Issue `#12`）
- 本人原创英文撰写 650–850 词草稿（Turnitin AI `<20%`），完整论述 Ch 7 四大类证据表、诚实负结果原因、精度–延迟权衡选型、8k Test 最终成绩与 TreeSHAP 业务洞见。

---

## 4. 避坑清单（CCS4600 Ch 7 评分红线）
1. **调参/特征选择/阈值优化全程严禁触碰 `test_idx`**：阈值扫描必须用 32k 训练集上的 5 折 Out-of-Fold 概率，不可在 8k 测试集上挑阈值！
2. **所有特征选择器与 PCA 必须放在 Pipeline 内**：防止 CV 预筛选泄漏（Ch 7 Slide 28）。
3. **单次实验严格只改 1 个变量**：`m2_experiment_log.csv` 每行必须清晰写明相对上一个 `kept=Yes` 模型的单一变更。
4. **控制 Colab 耗时**：Optuna 设 `n_trials=25`、`optuna.logging.set_verbosity(optuna.logging.WARNING)`，确保整本 Notebook 在 Colab CPU 5–8 分钟内一键跑通。
5. **反序列化自测**：导出 `models/final_model.joblib` 后，立即在下一个 Cell 执行 `joblib.load(...).predict_proba(test_df.head(5)[dispatch_cols])` 验证无报错。
6. **严防 `is_cross_station` 被 `ColumnTransformer(remainder="drop")` 静默丢弃**：`is_cross_station` 在 `schema_config.json` 中位于 `dispatch_only_cols` 而非 `numeric_cols`！构建预处理器时必须将 `dispatch_only_cols` 并入数值管道（`numeric_pool = set(schema["numeric_cols"]) | set(schema.get("dispatch_only_cols", []))`），并加断言核验全部 20 列均被路由且 Dispatch-Time 5 折 CV ROC-AUC `> 0.80`。

---

## 5. 验收标准（DoD — 对应 Issues `#9–#12`）
- [ ] `#9`：在 32k 5 折内完成 ≥2 模型的 Random + Optuna 调参，及 Pipeline 内 Filter(MI)/Wrapper-Embedded/PCA 对比，产出 `m2_feature_selection_vs_score.png`。
- [ ] `#10`：完成 RF/LGBM/XGB/Voting-Stacking 对比、效率表（`m2_efficiency_table.csv`）、OOF 阈值图（`m2_threshold_tuning.png`）、≥10–12 组实验日志（`m2_experiment_log.csv`，含负结果）与改进路径图（`m2_improvement_path.png`）。
- [ ] `#11`：在 8k Test Set 仅评估 1 次；导出通过加载自测的 `models/final_model.joblib`、`models/model_metadata.json`、`m2_test_predictions.csv`、`m2_shap_summary.csv` 及 2 张 TreeSHAP 图。
- [ ] `#12`：`notebooks/02b_ch7_experiments_shap.ipynb` 在 Google Colab 点击 **Runtime → Run all** 全绿跑通；完成原创草稿 `docs/report_drafts/s04b_ch7.md`；PR 正文包含 `Closes #9`, `Closes #10`, `Closes #11`, `Closes #12`。

---

## 6. 完整 Git 操作命令
```bash
git clone https://github.com/228163-Leo/CCS4600-Mini-Project-Group7-LFB.git
cd CCS4600-Mini-Project-Group7-LFB
git config user.name "LI MINGZHU"
git config user.email "226820@student.upm.edu.my"
git checkout -b feat/m2-ch7-experiments

# 验证 models/final_model.joblib 与 outputs/*/m2_* 完整生成后：
git status
git add notebooks/02b_ch7_experiments_shap.ipynb models/final_model.joblib models/model_metadata.json outputs/tables/m2_* outputs/figures/m2_* docs/report_drafts/s04b_ch7.md
git commit -m "feat(m2): complete Ch7 4-area experiments, efficiency audit, 8k test & TreeSHAP (#9-#12)"
git push -u origin feat/m2-ch7-experiments
# 在 GitHub 提 PR 到 main，正文写明：Closes #9, Closes #10, Closes #11, Closes #12
```

---

## 7. 答辩 Q&A 预测题（提前准备）
1. **PCA 实验（E7）让 AUC 下降了，为什么还把它写进实验日志？**  
   （答：树模型擅长在原始轴对齐特征上做条件分裂，PCA 线性组合反而破坏了空间网格、小时与跨站标记的清晰语义并牺牲可解释性；任务书明确要求诚实记录负结果，它恰恰证明保留筛选后的原始特征优于 PCA。）
2. **如果 Stacking 比 Tuned LightGBM 高 0.002 AUC，为什么最终选 LightGBM？**  
   （答：遵循 Ch 7 Slide 30 的 Occam's Razor：0.002 差异小于折间标准差，但 LightGBM 单条推理仅需毫秒级、体积更小、且支持精确快速的 TreeSHAP，更适配 999 实时调度与 Streamlit Cloud 轻量化部署。）
3. **怎么保证你们的 Optuna 调参和阈值选择没有泄露 8,000 行测试集？**  
   （答：调参目标函数只看 `split_indices.json` 中 32k 训练集的 5 折交叉验证均值，决策阈值仅在 32k OOF 预测概率上扫描；8k Test Set 在整个研发过程中被完全隔离，直到定型后在 Issue `#11` 仅调用 1 次。）
4. **TreeSHAP 单案瀑布图对 LFB 指挥官有什么实际用途？**  
   （答：不仅告诉调度台“该通 999 电话有 78% 超时风险”，还能实时解释“跨站派车贡献 +0.28、外城 Hillingdon 位置贡献 +0.12、晚高峰贡献 +0.06”，让指挥官信任模型并果断采取前置增援。）

---

## 8. 可直接复制的完整 AI 辅助开发 Prompt
```text
You are implementing Module M3 (feat/m2-ch7-experiments, GitHub Issues #9, #10, #11, #12) for the UPM CCS4600 Data Mining Mini Project (Group 07 — London Fire Brigade SLA-Breach Prediction).
Strictly follow `docs/handoffs/03_li_mingzhu_ch7_experiments.md` and `docs/coding_standards.md` (V2 SSOT).
ONLY create/edit M3-owned files:
- notebooks/02b_ch7_experiments_shap.ipynb
- models/final_model.joblib, models/model_metadata.json
- outputs/tables/m2_experiment_log.csv, m2_efficiency_table.csv, m2_test_predictions.csv, m2_shap_summary.csv
- outputs/figures/m2_improvement_path.png, m2_feature_selection_vs_score.png, m2_threshold_tuning.png, m2_shap_beeswarm.png, m2_shap_waterfall_case.png
- docs/report_drafts/s04b_ch7.md
Do NOT modify `data/processed/*`, `src/*`, `dashboard/*`, or other members' notebooks/outputs.
Requirements:
1. Load frozen `lfb_modeling_40k.csv`, `split_indices.json`, `schema_config.json`, and merged `outputs/tables/m1_ch6_metrics.csv` (`RANDOM_STATE = 42`). Run ALL Ch 7 experiments strictly on `train_idx` (32,000 rows) using the exact 5 folds in `split_indices.json["cv_folds"]`. NEVER touch `test_idx` until final single-touch evaluation in Issue #11.
   - CRITICAL SCHEMA GUARDRAIL: `is_cross_station` is stored in `schema["dispatch_only_cols"]` (NOT `schema["numeric_cols"]`). When building `ColumnTransformer`, ALWAYS union `numeric_pool = set(schema["numeric_cols"]) | set(schema.get("dispatch_only_cols", []))` and assert `set(num_cols + low_cols + high_cols) == set(schema["dispatch_time_features"])` (all 20 columns routed, Dispatch CV ROC-AUC > 0.80) so `is_cross_station` is never silently dropped!
2. Cover all 4 Chapter 7 areas one change at a time (10–12 logged runs in `m2_experiment_log.csv`, aligned with #6 E0/E1 baseline and including honest negative results such as PCA):
   - Area 1 (Tuning): `RandomizedSearchCV` AND `Optuna` Bayesian optimization inside 32k 5-fold CV on >=2 models (LightGBM & RandomForest/XGBoost).
   - Area 2 (Feature Selection & Extraction inside Pipeline): Filter (`mutual_info_classif`), Wrapper/Embedded (`RFE` or `SelectFromModel`), and Extraction (`PCA`), plotting feature count vs CV score.
   - Area 3 (Ensembles): Bagging (RF), Boosting (LightGBM & XGBoost), and Soft Voting / Stacking compared on identical 5 folds (mean ± std).
   - Area 4 (Efficiency & Threshold): benchmark train time (s), single-call latency (ms/record), and `.joblib` size (MB) in `m2_efficiency_table.csv`; apply Occam's Razor and OOF threshold tuning (`m2_threshold_tuning.png`).
3. Retrain the selected end-to-end Pipeline on full 32k `train_idx` (no custom lambdas so `joblib.load` works cleanly in Streamlit), evaluate ONCE on 8k `test_idx`, export `models/final_model.joblib`, `models/model_metadata.json`, `m2_test_predictions.csv`, and generate global + single-case TreeSHAP plots (`m2_shap_beeswarm.png`, `m2_shap_waterfall_case.png`, `m2_shap_summary.csv`).
4. Ensure `02b_ch7_experiments_shap.ipynb` runs top-to-bottom cleanly on Google Colab with all outputs visible.
```

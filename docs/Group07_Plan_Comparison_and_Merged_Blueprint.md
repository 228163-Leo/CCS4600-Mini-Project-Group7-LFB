# CCS4600 Mini Project（Group 07）方案梳理、两版对比与融合建议

> **文档用途**：面向 Group 07 全员同步我方规划方案（下称 **方案 A**）、整理与组员实测方案（下称 **方案 B**：`CSC4600_Group07_Project_Plan.md` 及 3 页实测 Proposal PDF）的逐项对比，并提出一套结合双方优势的 **25/25 满分融合执行蓝图**，方便全组快速对齐并拍板。  
> **对齐依据**：`CCS4600 Mini Project.docx` 评分细则、课程 Chapter 4–8 课件、Lab/Exercise 代码习惯及课堂纪要（注意：12 月 24 日纪要已明确 Mini Project 展示自 **1 月 7 日** 开始）。

---

## 一、核心共识与总评（先看结论）

1. **大方向 100% 一致**：两版均锁定 **London Fire Brigade (LFB): 6-Min SLA-Breach Prediction & Monthly Incident Demand Projection**，目标决策者（LFB 运营与资源规划指挥官）、预测标签（`FirstPumpArriving_AttendanceTime > 360s`）、时间序列展望 + What-if 情景以及 Streamlit + Plotly 3 视图看板高度吻合。
2. **两版不是替代关系，而是强互补关系**：
   - **方案 B（组员版）的压倒性优势**：已完成官方原始 Excel 全量实测体检（649,409 行 / 57 个完整月 / GDPR 100% 脱敏验证 / 实测 Preview AUC 0.817）、发现了更严密的防泄漏边界（`IncidentGroup`、`NumCalls` 及 `is_cross_station` 双口径），并串起了极具说服力的 **£87M 误报 → 跨站派车 → SLA 超时** 商业故事线。
   - **方案 A（我方版）的核心护城河**：补齐了 **80% Train（5-Fold CV）+ 20% 独立 Hold-out Test Set 严格隔离**、完整覆盖 **Ch 4 / Ch 6 课堂原版考点**（`Naïve Bayes`、`export_text()` IF-THEN 规则、泄漏对照实验、Pipeline 内 `SMOTE` 对照、`TargetEncoder`、`MCC/Brier`），并搭建了 **Colab 一键复现模板、文件前缀防冲突规范与 AI Agent 开发交接说明书体系**。
3. **最终建议**：**以方案 B 的实测数据口径、防泄漏黑名单和业务故事线为底座，叠加方案 A 的 80/20 测试集隔离、课堂细化实验与工程协作脚手架**，合成为最终执行版。

---

## 二、方案 A（我方方案）整体计划与工程设计摘要

### 1. 问题定义与课程评分映射（25 分全覆盖）
- **Stakeholder**：Operations & Resource Planning Commander, London Fire Brigade (LFB)。
- **Prediction（二分类）**：在 999 接警瞬间预测首车是否超过 6 分钟（360s）法定标准（`sla_breach = 1`）。结合应急救援中 **FN（漏报真实超时火灾）代价远高于 FP（提前预警）** 的不对称成本原则，主看 `ROC-AUC`、`Recall`、`F1`、`PR-AUC`、`MCC` 与 `Brier Score`。
- **Projection（时间序列）**：全量月度聚合刻画趋势与季节性，最近 12 个月时间留出验证对比 Seasonal Naïve 与 2 种正式方法（Damped Holt-Winters ETS vs SARIMA / Seasonal Ridge），输出未来 6–12 个月预测值 + 80%/95% 区间 + 2 个 What-if 情景。
- **Dashboard & Ethics**：Streamlit + Plotly 3 视图实时看板（Overview / Prediction 实时打分器 / Projection 情景选择器）+ Ch 8 负责任数据挖掘清单与 **Inner vs Outer London** 空间公平性审计。

### 2. 严格对齐课程 `Lab` / `Exercise` / `Slides` 的技术路线
- **Ch 4 无泄漏预处理与验证（对齐 `Act3-Chapter4-Part2` & `Ch4 Slides`）**：
  - 冻结公共清洗表与切分索引，但**严禁**在切分前做全局填充/缩放/编码/SMOTE；
  - 所有统计步骤封装于 `ColumnTransformer + Pipeline`：数值列（中位数填充 + `StandardScaler`）、低基数类别（`OneHotEncoder(handle_unknown="ignore")`）、高基数类别（`sklearn >= 1.3` 交叉拟合 `TargetEncoder`）、周期时间特征（`sin/cos` hour & month）；
  - 保留 IQR + `IsolationForest` 异常诊断（遵循 Ch 5 *"Anomaly ≠ Error"*），并专门做 **有泄漏 vs 无泄漏对照** 与 **Default vs `class_weight="balanced"` vs `SMOTE`（Pipeline 内）对照**。
- **Ch 6 基础建模与规则解释（对齐 `Ch5 Lab` & `Ch6 Slides`）**：
  - 在固定 5-Fold CV 上对比 `DummyClassifier`（`E0`）+ **Decision Tree**（附深度 3 浅树 `export_text()` 人类可读 IF-THEN 规则）+ **Naïve Bayes（GaussianNB）** + **k-NN** + **Logistic Regression**。
- **Ch 7 四大类改进实验（对齐任务书 4 分核心细则）**：
  - 在**完全相同的 5 折**上、**每次只改 1 个变量**，跑满 **10–12 组实验日志（含诚实负结果，如树模型加 PCA 降分）** 并绘制 **Baseline → Final 改进路径图**：
    1. **Tuning**：`RandomizedSearchCV` + `Optuna` 贝叶斯优化（CV 内部调参，≥2 模型，绝不碰 Test Set）；
    2. **Feature Selection & Extraction**：Pipeline 内对比 `mutual_info_classif`（Filter）、`RFE / SelectFromModel`（Wrapper/Embedded）与 `PCA`（Extraction）；
    3. **Combination**：Bagging（RF）、Boosting（LightGBM & XGBoost）、Soft Voting / Stacking；
    4. **Efficiency & XAI**：实测训练耗时、单条 999 推理毫秒延迟（`ms/record`）、`.joblib` 体积，结合实时调度场景按 Occam's Razor 选型，配合 OOF 阈值调优与 **TreeSHAP**（全局 + 单案瀑布图）。
- **Ch 8 伦理与分群公平性**：
  - 在全程封存的 **20% 留出测试集** 上按 `Inner London` vs `Outer London` 及各 Borough 输出 `Recall / FNR / FPR / Precision / F1`，并逐条核验 Ch 8 Checklist 与局限性。

### 3. 仓库脚手架、数据契约与并行执行路线
- **统一目录规范与防冲突边界**：
  ```text
  ├── data/raw/                 # 本地原始大文件（.gitignore 屏蔽，绝不误传）
  ├── data/processed/           # 唯一冻结契约层：建模集 + 月度序列 + split_indices.json + schema_config.json
  ├── notebooks/                # 00_colab_template.ipynb（双模式一键读取）+ 按模块拆分的独立 Notebook
  ├── models/                   # 冻结端到端 Pipeline（final_model.joblib）+ model_metadata.json
  ├── outputs/figures|tables/   # 按模块前缀隔离命名（防多人合并覆盖）
  ├── dashboard/app.py          # Streamlit + Plotly 3 视图看板
  └── docs/                     # coding_standards.md、data_card.md、逐人 AI Agent 交接说明书、报告草稿
  ```
- **四阶段推进计划**：
  - **Phase 0（数据与契约冻结）**：跑通原始数据清洗、冻结数据集/折号/Schema 并推送 `main`。
  - **Phase 1（独立分支并行冲刺）**：Ch 6 建模、Ch 7 实验、时间序列展望、看板基础视图在独立分支并行推进，零合并冲突。
  - **Phase 2（模型与看板联调）**：合入冻结 `.joblib` 模型、测试集预测表与展望情景表，上线 Streamlit Cloud 并跑通 Ch 8 公平性审计。
  - **Phase 3（复现验收与交付）**：全部 Notebook 在 Google Colab `Runtime -> Run all` 校验、人工原创撰写 ≤12 页报告（Turnitin Similarity & AI 均 `< 20%`）、10–12 页 PPT 及 10 分钟全员演练。

---

## 三、方案 A（我方）vs 方案 B（组员）核心差异逐项对比

*(暂不讨论 4 人 vs 5 人分工，纯从技术方案、课程贴合度与满分标准对比)*

| 对比维度 | 方案 A（我方方案） | 方案 B（组员方案） | 差异点评与取舍建议 |
| :--- | :--- | :--- | :--- |
| **1. 数据体检现状** | 停留在下载前的理论设计与脚本模板（预估 48 个月、预期 AUC ≥ 0.75） | **已完成官方 Excel 全量实测**：649,409 行×39 列；发现 `2026-10` 缺 10/31 截断为 **57 个完整月**（637,028 条）；实测超时率 33.5%、误报 45.7%（£87M）、夏冬峰谷比 1.30×、内/外城 25.7% vs 40.6% | **采纳方案 B**：真实数据远胜预估值，直接锁定 57 个完整月与全部实测数字 |
| **2. GDPR 与脏数据细节** | 涵盖缺失、重复、`>3600s` 异常值过滤与 Isolation Forest 诊断 | 实测出**住宅（61.3%）的 `Postcode_full` / `Lat/Lon` 100% 官方脱敏缺失**（非住宅 0.8%）、50m 粗坐标 100% 完整，并提示核查 `UPRN` 占位值；5.23% 缺失到达时间，最大 1200s | **采纳方案 B + 保留方案 A 的 Isolation Forest 诊断**：GDPR 结构性缺失发现极具学术含金量 |
| **3. 目标泄漏黑名单（Ch 4 核心）** | 剔除了 `StopCodeDescription`、`SecondPump*`、`NumPumps*`、`Cost` 等，但**初版误保留了 `IncidentGroup`**，且未加入 `NumCalls` | **更严格**：额外识别并剔除了 **`IncidentGroup`**（到场后确认类别）、`SpecialServiceType` 与 **`NumCalls`**（事后累计报警数） | **必须采纳方案 B**：`IncidentGroup` 仅用于 Overview 统计与 AFA 成本测算，绝不进入预测模型特征！ |
| **4. `is_cross_station` 派单信号** | 未构造跨站派车特征 | 实测发现 **28.6% 跨站派车将超时率从 21.7% 拉高至 61.0%（+39.4 pp）**；提出**“纯接警（0.714 AUC）vs 派单瞬间含跨站（0.817 AUC）”双口径透明报告** | **必须采纳方案 B**：既把 AUC 稳稳拉过 0.82，又以双口径消除了全部泄漏争议 |
| **5. Train / Test 隔离严谨度（Ch 7 红线）** | 冻结 **`80% Train（含 5-Fold CV）+ 20% 独立 Hold-out Test Set`**，调参/选特征严禁碰测试集，测试集仅最终评估 1 次 + 做公平性审计 | 建模契约表仅写了 40k 表带 `fold_id`（5 折 CV），**未显式划分独立于 CV 之外的 Hold-out Test Set** | **必须保留方案 A**：100% 契合 Ch 7 Slide 24 与任务书 *"test set is never used for tuning"* 铁律 |
| **6. Ch 6 算法与 Ch 4 Lab 考点覆盖** | 完整覆盖 **`Naïve Bayes`**、**浅层决策树 `export_text()` IF-THEN 规则**、**有/无泄漏对照**、**Default / `class_weight` / Pipeline 内 `SMOTE` 对照**、`TargetEncoder`、`MCC` & `Brier` | 含 LogReg / DT / kNN / RF / LGBM / XGB，但**缺少 `Naïve Bayes`、IF-THEN 规则导出、泄漏对照实验、SMOTE 对比与 `MCC/Brier`** | **必须保留方案 A**：这些都是 Dr. Raihani 在课堂 Slides 和 Lab 中反复点名的得分点 |
| **7. What-if 情景与业务故事线** | Scenario 1：夏季热浪 +20%；Scenario 2：基于分类模型的前置备勤将超时率降低 20%（强模型闭环，但缺财务冲击力） | Scenario 1：夏季热浪 +20%；Scenario 2：**AFA 自动误报筛查 −25%**（串起 £87M 误报 → 挤占车辆 → 跨站超时，财务说服力极强） | **双赢融合**：以方案 B 的 £87M 故事线为主轴，并把 `AFA −25%` 带来的跨站率下降定量代回 SLA 模型测算“净减少超时起数” |
| **8. Proposal 看板草图设计** | 嵌入式迷你 SVG 图表线框，视觉紧凑 | 独立半页大宽屏设计，配**左侧全局联动 Sidebar 筛选器** + **带实测数字的结论型标题** | **采纳方案 B 布局 + 融入方案 A 的实时概率仪表盘与自定义滑块** |
| **9. 工程协作与 Colab 落地颗粒度** | 规划了 16 条 GitHub Issues 和 7 个产出文件表，适合项目宏观追踪 | 提供可直接运行的 `.gitignore`、`00_colab_template.ipynb`（GitHub Raw / 本地双模式）、`coding_standards.md`、文件前缀防冲突规则、逐人 AI Agent 交接说明书与 Q&A 备答 | **融合两者**：用方案 B 的 GitHub Issues 管进度，用方案 A 的 Colab 模板与交接说明书落代码 |

---

## 四、25/25 满分融合方案（Recommended V-Final）关键口径清单

如果全组同意走融合路线，只需把以下 **6 条统一口径** 锁定，就能集齐两版全部优点、补齐全部扣分隐患：

1. **数据集与时间窗（取 B）**：
   - `data/processed/lfb_monthly_57m.csv`：2022-01 至 2026-09 共 **57 个完整月**（637,028 条，截断缺月末的 2026-10），保留 `total_calls, sla_breach_cnt, sla_rate, false_alarm_cnt, afa_cnt, total_cost_gbp, fa_cost_gbp`。
   - `data/processed/lfb_modeling_40k.csv`：2024-01 至 2026-09 分层抽样 **40,000 行**（`< 10 MB`），同步核查 `UPRN` 占位值并记录住宅 100% GDPR 脱敏审计。
2. **严格防泄漏边界（取 B + A）**：
   - 严禁入模：`FirstPumpArriving_AttendanceTime`（仅作标签）、`StopCodeDescription`、`IncidentGroup`、`SpecialServiceType`、`SecondPump*`、`NumStations*`、`NumPumps*`、`PumpCount`、`PumpMinutesRounded`、`Notional Cost`、`NumCalls`。
   - 保留 `is_cross_station` 并**双口径透明对比**：纯接警模型（无跨站，基线 ~0.714 AUC）vs 派单瞬间模型（含跨站，目标 ≥ 0.82 AUC）。
   - 额外保留一个受控演示实验：复刻 Ch 4 Lab C2（误加事后列 vs 零泄漏对比），作为报告防泄漏铁证。
3. **数据集切分与防过拟合纪律（取 A）**：
   - 40,000 行冻结为 **`split_indices.json`**：**80% Train（32,000 行，内含固定 5-Fold Stratified CV `fold_id`）+ 20% 独立 Hold-out Test Set（8,000 行）**。
   - 所有 Ch 6 对比、Ch 7 调参（Random + Optuna）、特征选择（MI / RFE / PCA）、集成对比与阈值优化**全部只在 32,000 行 Train 的 5 折内完成**；8,000 行 Test Set 仅在最终模型定型后评估 1 次，并用于 Ch 8 分群公平性审计。
4. **模型与实验完整清单（取 A + B）**：
   - Ch 6：`DummyClassifier` + `LogisticRegression` + `DecisionTree`（附深度 3 浅树 `export_text()` IF-THEN 规则）+ `GaussianNB`（补齐 Naïve Bayes）+ `kNN`；附 `Default` vs `class_weight="balanced"` vs Pipeline 内 `SMOTE` 对照；指标齐全（`ROC-AUC, PR-AUC, F1, Recall, Precision, MCC, Brier`）。
   - Ch 7：覆盖全部 4 大类，10–12 组同折单变量实验日志（含诚实负结果如 PCA），输出改进路径图、效率权衡表（训练时长 / 单条 ms 延迟 / `.joblib` 体积）、TreeSHAP 全局 + 单案瀑布图，并导出端到端 `final_model.joblib` + `model_metadata.json`。
5. **展望与闭环 What-if（取 B + A）**：
   - 57 月分解（1.30× 夏季季节性）+ 最近 12 月留出验证（2025-10..2026-09），对比 Seasonal Naïve vs Damped Holt-Winters（ETS）vs SARIMA/Seasonal Ridge（目标 `MAPE < 8%`），预测未来 6–12 月（80%/95% 区间）。
   - 2 个联动 What-if：① **Summer Heatwave (+20%)**；② **AFA Screening (−25%)** —— 同步测算释放车次、节省 £ 成本，以及降载降低跨站率后对 SLA 超时的缓解效应。
6. **看板与工程协作（取 B + A）**：
   - Streamlit + Plotly 3 视图看板采用方案 B 的左侧全局 Sidebar + 结论型标题，并接入方案 A 的缓存推理（`@st.cache_resource`）、实时 999 风险仪表盘、自定义降幅滑块与 Ch 8 内/外伦敦（25.7% vs 40.6%）公平性面板。
   - 仓库采用 Colab/本地双模式读取模板、独立分支 + PR 合并审核，配合 GitHub Issues 追踪进度。

---

## 五、待全组快速确认的 4 个问题（发群对齐用）

1. **Proposal 提交底稿**：是否同意直接以 **方案 B 的实测 3 页 Proposal PDF** 为基础，仅微调补入 `80/20 独立 Test Set`、`Naïve Bayes`、`SMOTE 对比` 与确认后的成员名单后提交？
2. **最终成员人数与角色归属**：请全组统一确认最终是 **4 人组** 还是 **5 人组**，以及每位成员最终认领的模块与官方角色名（确保 Proposal、GitHub、报告封面与 W14 互评表口径 100% 一致）。
3. **唯一主 GitHub 仓库**：统一确认最终大家一起 push 的主仓库地址（避免建两个仓库导致 commits 分散），并确认是否由数据负责人将跑好的 `lfb_modeling_40k.csv`、`lfb_monthly_57m.csv` 和 `split_indices.json` 推送至 `main`。
4. **倒计时排期确认（距 1 月 7 日展示仅约 11 天）**：建议明确 3 个硬节点——① 数据与切分冻结完成时间；② 模型 `.joblib` 与展望 CSV 合并进 `main` 的截止日；③ 报告定稿查重（Turnitin Similarity & AI `< 20%`）与全员彩排时间。

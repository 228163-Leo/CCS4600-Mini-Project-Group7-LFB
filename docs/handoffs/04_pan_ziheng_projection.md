# CCS4600 Mini Project (Group 07) 开发交接说明书 — 04 Projection & Scenario Analyst (M4)

## 1. 任务基本信息与硬红线
- **负责人：** PAN ZIHENG（Matric: `226922` · GitHub: `@pannnnn-cyber` · Email: `226922@student.upm.edu.my`）
- **角色定位：** M4 — Projection & Scenario Analyst（对应官方 Role 3: *Projection analyst*）
- **绑定 GitHub Issues（全量 4 条）：**
  - `#13` 57-month time-series EDA: trend, 1.30× seasonality & incident breakdown（`M2: Modelling & Projection` · Deps: `#3`）
  - `#14` Compare Damped Holt-Winters vs SARIMA/Ridge on 12-mo hold-out（`M2: Modelling & Projection` · Deps: `#13`）
  - `#15` 6–12 mo forecast (80%/95% bounds) & 2 What-if scenarios w/ sensitivity（`M2: Modelling & Projection` · Deps: `#14`）
  - `#16` Export `ts_` CSVs, verify Colab Run-All & draft Report Section 5（`M3: Dashboard, Report & Final` · Deps: `#15`）
- **绑定课程评分点：** Marking Rubric #4 **Projection（3 分）** + Dashboard View 3 数据与情景底座
- **目标分支：** `feat/ts-projection`
- **输出文件前缀：** `ts_*`

### 允许新建 / 修改的文件（零跨分支冲突）
- `notebooks/03_projection_whatif.ipynb`
- `outputs/tables/ts_validation_12m.csv`
- `outputs/tables/ts_forecast_whatif.csv`
- `outputs/tables/ts_error_summary.csv`
- `outputs/figures/ts_57m_decomposition.png`
- `outputs/figures/ts_holdout_validation_12m.png`
- `outputs/figures/ts_forecast_and_whatif.png`
- `docs/report_drafts/s05_projection.md`

### 严禁修改的冻结文件
- `data/processed/*`、`src/*`（只读！）
- `notebooks/00_*`、`01_*`、`02a_*`、`02b_*`、`04_*`
- `models/*`、`dashboard/*`、`README.md`、`requirements.txt`、`docs/coding_standards.md`
- 其他成员的输出文件（`p0_*`、`m1_*`、`m2_*`、`db_*`）

---

## 2. `main` 现有冻结契约速查 & 下游交付契约
- **唯一上游输入（Issue `#3` 冻结后即可零阻塞独立开工！）**：
  - `data/processed/lfb_monthly_57m.csv`（57 个完整连续月 `2022-01..2026-09`，共 `637,028` 条，0 断月）：
    - `ym`（`YYYY-MM`）、`total_calls`（月度总出警量 — 主展望目标）、`valid_att_cnt`、`sla_breach_cnt`、`sla_rate`、`median_sec`、`fire_cnt`、`outdoor_cnt`、`false_alarm_cnt`、`afa_cnt`、`total_cost_gbp`、`fa_cost_gbp`。
- **下游消费契约（供 M5 SHENG 在 Issue `#18` Dashboard View 3 直接消费）**：
  1. **`outputs/tables/ts_validation_12m.csv`**：最近 12 个月（`2025-10..2026-09`）留出验证逐月结果：`ym, actual, seasonal_naive, ets_hw, sarima_or_ridge`。
  2. **`outputs/tables/ts_error_summary.csv`**：列 `method, mae, rmse, mape_pct, beats_naive`。
  3. **`outputs/tables/ts_forecast_whatif.csv`**：覆盖历史 57 月 + 未来 12 月（`record_type` 为 `historical` 或 `forecast`）：
     `ym, record_type, actual, baseline, lower_80, upper_80, lower_95, upper_95, heatwave_plus20, afa_screen_minus25, saved_dispatches, saved_gbp, sla_relief_low, sla_relief_high, best_method`。

---

## 3. 逐文件详细技术规格与教学/Lab 对齐指引

### 3.1 `notebooks/03_projection_whatif.ipynb`（覆盖 Issues `#13–#16`）
严格对齐 [CCS4600 Mini Project.docx](file:///Users/leo/Desktop/UPM/Sem%201%202026:2027/CCS4600/Mini%20Project/CCS4600%20Mini%20Project.docx) Rubric #4（*"Trend and season described; two methods validated on recent periods; range shown; meaningful what-if scenario"*）与 `Chapter7_Session1`（Slide 21 回归指标 MAE/RMSE/MAPE + Slide 27 & 35 Time-Series Split 原则）：

1. **Cell 1–2（Colab Setup & 57 月序列完整性核验 — Issue `#13`）**
   - 继承 `00_colab_template.ipynb` 双模式加载器，将 `ym` 转为月频 `DatetimeIndex`（`freq="MS"`），断言 `len == 57` 且无断月。
   - 使用 `statsmodels.tsa.seasonal.seasonal_decompose(..., model="additive", period=12)` 分解 `total_calls`，量化打印：2 月低谷（~9,484/月）vs 7–8 月夏季高峰（~12,322/月，**`1.30×` 季节峰谷比**）、11 月烟花节小高峰、年度趋势，以及 Fire / Outdoor / False Alarm / AFA（占 35.3%）子序列占比。
   - 保存 4 联分解图 `outputs/figures/ts_57m_decomposition.png`（300 DPI，Okabe-Ito 配色）。
2. **Cell 3（Issue `#14` — 最近 12 月严格时间留出验证，绝不随机打乱！）**
   - 训练集：前 45 个月（`2022-01..2025-09`）；留出验证集：最近 12 个月（`2025-10..2026-09`）。
   - 对比 **1 基线 + 2 种正式方法**：
     1. **`Seasonal_Naive`**：去年同月值 `y[t-12]`
     2. **`Method 1 — Damped Holt-Winters (ETS)`**：`ExponentialSmoothing(train, trend="add", damped_trend=True, seasonal="add", seasonal_periods=12).fit(optimized=True)`
     3. **`Method 2 — SARIMA`（或带线性趋势 + Fourier/月度哑变量的 `Seasonal Ridge` 回归）**：如 `SARIMAX(train, order=(1,0,1), seasonal_order=(1,1,0,12), enforce_stationarity=False, enforce_invertibility=False)`（若小样本上 SARIMA 残差不稳，透明对比并启用 `Seasonal Ridge` 保证稳健性）。
   - 计算并输出 `MAE`、`RMSE`、`MAPE (%)`（检验目标 **`MAPE < 8%` 且击败 Seasonal Naïve**）+ 残差自相关/分布检查，导出 `ts_validation_12m.csv`、`ts_error_summary.csv` 与验证对比图 `outputs/figures/ts_holdout_validation_12m.png`。
3. **Cell 4（Issue `#15` — 全量 57 期重拟合 → 未来 6–12 月预测 + 80%/95% 区间）**
   - 用验证最优方法在全量 57 个月上重拟合，输出未来 **12 个月（`2026-10..2027-09`）** 预测值及 **80% 与 95% 预测区间**（SARIMA 用 `get_forecast(12).conf_int(alpha=0.20/0.05)`；ETS 用 `simulate(nsimulations=1000, repetitions=1000)` 分位数或步长残差法，确保区间随步长合理展宽）。
4. **Cell 5（Issue `#15` — 2 个高价值联动 What-if 情景，严防因果夸大！）**
   - **Scenario 1 — `Summer Heatwave (+20%)`**：在 7–8 月（及 6 月）模拟极端热浪驱动的户外火警激增 `+20%`（可对总出警按户外/季节权重或总需求 +20% 清晰标明假设），测算高峰月额外出警量与消防站承载压力。
   - **Scenario 2 — `AFA Screening (−25%)`（带透明负荷–跨站率灵敏度区间！）**：
     - 基于历史实测 `afa_share`（~35.3%）与单次误报名义成本（~£478/次，总计 £87M）：将自动火警误报（AFA）筛查降低 `25%` → 直接精确算出每月释放的消防车出动次数 `saved_dispatches` 与节省的名义英镑成本 `saved_gbp`；
     - **透明灵敏度区间（防答辩被批拍脑袋）**：不强行编造固定因果系数，而是结合实测“本辖区超时率 `21.7%` vs 跨站超时率 `61.0%`（差值 `+39.4 pp`）”，透明报告当总出警负荷下降 `~8.8%` 使跨站派车率保守/乐观分别下降 `2 pp` 与 `5 pp` 时，预计每月可减少的 6 分钟超时事件区间（`sla_relief_low` ~ `sla_relief_high`）！
   - 导出 `outputs/tables/ts_forecast_whatif.csv` 与主图 `outputs/figures/ts_forecast_and_whatif.png`（300 DPI）。

### 3.2 `docs/report_drafts/s05_projection.md`（Issue `#16`）
- 本人原创英文撰写 500–700 词草稿（Turnitin AI `<20%`），涵盖：57 月趋势与 1.30× 季节特征、12 月留出验证误差表与选型理由、未来 6–12 月区间解读、两个 What-if 情景与透明灵敏度假设边界，以及 ≥1 条诚实局限性（如极端气候突变未纳入纯单变量时序）。

---

## 4. 避坑清单（时间序列常见雷区）
1. **严禁对 57 期数据随机打乱切分**：必须按时间先后前 45 训、后 12 验（Ch 7 Slide 27 & 35）。
2. **禁止在 What-if 里拍脑袋夸大因果**：务必把 `AFA −25% → 释放车次 & £ 节省`（直接算术恒等）与 `负荷下降 → 跨站率降 2–5 pp → SLA 超时缓解区间`（灵敏度假设）清楚分开写。
3. **确保 `ts_forecast_whatif.csv` 拼接完整 57 历史 + 12 未来共 69 行**：M5 SHENG 的 Streamlit View 3 会直接读这张表画连续折线、置信扇形带和情景对比卡片。
4. **验证预测值与置信下界均 `> 0`** 且区间宽度随预测步长递增。

---

## 5. 验收标准（DoD — 对应 Issues `#13–#16`）
- [ ] `#13`：完成 57 月分解、1.30× 夏季季节性及子序列拆解，产出 `ts_57m_decomposition.png`。
- [ ] `#14`：在 `2025-10..2026-09` 12 月留出期对比 Seasonal Naïve、Damped ETS 与 SARIMA/Ridge，产出 `ts_validation_12m.csv`、`ts_error_summary.csv`（验证 MAPE `<8%`）与 `ts_holdout_validation_12m.png`。
- [ ] `#15`：产出未来 12 月预测及 80%/95% 区间 + 2 个带灵敏度边界的 What-if 情景，导出 `ts_forecast_whatif.csv` 与 `ts_forecast_and_whatif.png`。
- [ ] `#16`：`notebooks/03_projection_whatif.ipynb` 在 Google Colab 点击 **Runtime → Run all** 全绿跑通；完成原创草稿 `docs/report_drafts/s05_projection.md`；PR 正文包含 `Closes #13`, `Closes #14`, `Closes #15`, `Closes #16`。

---

## 6. 完整 Git 操作命令
```bash
git clone https://github.com/228163-Leo/CCS4600-Mini-Project-Group7-LFB.git
cd CCS4600-Mini-Project-Group7-LFB
git config user.name "PAN ZIHENG"
git config user.email "226922@student.upm.edu.my"
git checkout -b feat/ts-projection

git status
git add notebooks/03_projection_whatif.ipynb outputs/tables/ts_* outputs/figures/ts_* docs/report_drafts/s05_projection.md
git commit -m "feat(ts): complete 57-month projection, 12m holdout validation, and what-if sensitivity (#13-#16)"
git push -u origin feat/ts-projection
# 在 GitHub 提 PR 到 main，正文写明：Closes #13, Closes #14, Closes #15, Closes #16
```

---

## 7. 答辩 Q&A 预测题（提前准备）
1. **为什么验证只留最近 12 个月，而不用随机 K-Fold？**  
   （答：时间序列存在顺序依赖与季节趋势，随机打乱会用未来月份预测过去月份，构成 Ch 7 Slide 29 严禁的未来信息泄漏；留出最近 12 个月恰好覆盖完整四季周期，真实模拟部署后的年度预测精度。）
2. **为什么选 Damped Holt-Winters 和 SARIMA/Ridge，两种方法差异在哪里？**  
   （答：阻尼 ETS 通过指数平滑对近期观测赋予更高权重并防止长期趋势无限发散；SARIMA 显式建模自回归与 12 期季节差分，Ridge 回归则通过时间与季节项线性建模——两者在 12 月留出期公平比拼 MAE/MAPE，择优重拟合。）
3. **凭什么说 AFA 减少 25% 就能缓解 SLA 超时？这是因果还是假设？**  
   （答：减少 25% 自动误报直接释放约 8.8% 全城出警车次与 £21M+ 名义成本是直接算术结果；而“运力释放如何降低跨站派车率”存在非线性排队效应，因此我们刻意避免单一假设，而是报告了跨站率下降 2–5 pp 对应的透明灵敏度缓解区间。）
4. **80% 和 95% 预测区间在消防排班中怎么用？**  
   （答：点预测用于常规月度班表排布，80% 上界对应高发预警准备，95% 上界对应极端热浪下的跨区增援与加班预算上限。）

---

## 8. 可直接复制的完整 AI 辅助开发 Prompt
```text
You are implementing Module M4 (feat/ts-projection, GitHub Issues #13, #14, #15, #16) for the UPM CCS4600 Data Mining Mini Project (Group 07 — London Fire Brigade 57-Month Demand Projection & What-if Analysis).
Strictly follow `docs/handoffs/04_pan_ziheng_projection.md` and `docs/coding_standards.md` (V2 SSOT).
ONLY create/edit M4-owned files:
- notebooks/03_projection_whatif.ipynb
- outputs/tables/ts_validation_12m.csv, ts_error_summary.csv, ts_forecast_whatif.csv
- outputs/figures/ts_57m_decomposition.png, ts_holdout_validation_12m.png, ts_forecast_and_whatif.png
- docs/report_drafts/s05_projection.md
Do NOT modify `data/processed/*`, `src/*`, `models/*`, `dashboard/*`, or other members' notebooks/outputs.
Requirements:
1. Load frozen `data/processed/lfb_monthly_57m.csv` (57 complete months, 2022-01..2026-09) via the dual-mode Colab/local loader.
2. Issue #13: Perform additive seasonal decomposition (period=12), quantify trend, 1.30x Jul-Aug vs Feb seasonality, Nov fireworks bump, and Fire/Outdoor/False Alarm/AFA breakdown (`ts_57m_decomposition.png`, 300 DPI).
3. Issue #14: Strict chronological hold-out (first 45 months train, last 12 months `2025-10..2026-09` test — NEVER shuffle!). Compare `Seasonal_Naive` vs `Damped Holt-Winters (ETS)` vs `SARIMA` (or `Seasonal Ridge` if SARIMA fails convergence). Export MAE, RMSE, MAPE (`ts_error_summary.csv`), monthly holdout series (`ts_validation_12m.csv`), residual diagnostics, and `ts_holdout_validation_12m.png`.
4. Issue #15: Refit the best method on all 57 months to forecast the next 12 months with 80% and 95% uncertainty bands. Build 2 linked scenarios: (a) `Summer_Heatwave_Plus20` (+20% Jul-Aug surge), and (b) `AFA_Screening_Minus25` (-25% AFA calls -> exact freed dispatches, £ notional savings, plus transparent load-to-cross-station SLA relief sensitivity band `sla_relief_low`..`sla_relief_high`). Export 69-row `ts_forecast_whatif.csv` (57 historical + 12 forecast) and `ts_forecast_and_whatif.png`.
5. Ensure `03_projection_whatif.ipynb` passes Google Colab Run-All cleanly with all outputs visible.
```

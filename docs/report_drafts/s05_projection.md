## 5.1 57-Month Demand Trend, Seasonality, and Incident Mix

To project citywide workload for the LFB Operations and Resource Planning Commander, we aggregated all 637,028 recorded incidents over 57 complete months from January 2022 to September 2026 (`lfb_monthly_57m.csv`, after dropping the incomplete October 2026 tail). Additive decomposition with a 12-month period (`ts_57m_decomposition.png`) separates a steady upward drift from a consistent annual cycle. The centred 12-month trend climbs from 10,476 calls/month in July 2022 to 12,330 in March 2026 (+17.7%). Apples-to-apples January–September totals confirm accelerating recent demand: flat across 2022 (92,282) and 2023 (92,220), rising to 100,464 in 2024 (+8.9%) and 102,801 in 2025 (+2.3%), then jumping to 113,418 in 2026 (+10.3%).

Seasonality is sharp. July–August volume averages 12,322 calls/month against 9,484 in February—a 1.30× peak-to-trough ratio (seasonal component +1,050 in July vs −1,702 in February). Outdoor incidents drive much of that summer surge, rising 2.62× from 853/month in February to 2,233 in July–August. Autumn activity also stays elevated, averaging 11,513 calls in October and 11,100 in November around Bonfire Night. Over all 57 months, false alarms represent 46.8% of attendance volume (298,153 calls) versus 13.9% for fires (88,657). Under the recent 2024–2026 regime, Automatic Fire Alarms (AFA) alone make up 35.2% of incidents (135,813 of 385,522) at a mean notional cost of £476.90 per false alarm.

## 5.2 Twelve-Month Chronological Hold-Out Validation

To prevent future-information leakage, we split the 57 months strictly chronologically: the first 45 months (`2022-01` to `2025-09`) for training and the final 12 months (`2025-10` to `2026-09`) as an untouched hold-out cycle. We compared Seasonal Naïve (`y[t−12]`) against Damped Holt-Winters exponential smoothing (`trend="add"`, `damped_trend=True`, `seasonal="add"`) and parsimonious `SARIMA(1,0,0)(0,1,0,12)+c`. A higher-order `SARIMA(1,0,1)(1,1,0,12)+c` candidate failed MLE convergence on the 33 seasonally differenced training observations and was discarded; a regularized Seasonal Ridge check (linear trend plus month dummies, α = 1.0) returned 5.68% MAPE (MAE 741.1), corroborating the error range.

| Method | Hold-Out MAE | Hold-Out RMSE | Hold-Out MAPE (%) | Beats Naïve? |
| :--- | :---: | :---: | :---: | :---: |
| `SARIMA(1,0,0)(0,1,0,12)+c` | **726.13** | **909.33** | **5.56%** | **Yes** |
| Damped Holt-Winters (ETS) | 824.35 | 1,019.76 | 6.34% | Yes |
| Seasonal Naïve (`y[t−12]`) | 1,011.50 | 1,169.22 | 7.88% | Baseline |

Both formal methods beat Seasonal Naïve and clear our `< 8%` MAPE target (`ts_error_summary.csv`, `ts_validation_12m.csv`). `SARIMA(1,0,0)(0,1,0,12)+c` led on every metric, cutting MAPE by 2.32 percentage points below naïve. Training residuals behaved like white noise (Ljung-Box lag-6 p = 0.876, lag-12 p = 0.894; Shapiro-Wilk p = 0.338; `ts_holdout_validation_12m.png`). Positive hold-out bias (+703 calls/month) came mainly from the unusually hot May–August 2026 summer, when monthly calls peaked at 14,570.

## 5.3 Next 6–12 Month Forecast, What-If Scenarios, and Limitations

Refitting `SARIMA(1,0,0)(0,1,0,12)+c` on all 57 months (`intercept = 411.0`, `ar.L1 = 0.171`) projects 71,878 calls over the next 6 months (`2026-10` to `2027-03`; 95% range 62,788–80,967) and 154,710 over 12 months (`2026-10` to `2027-09`, averaging 12,892/month; within 2.2% of a 57-month Damped ETS refit at 158,127). Volume dips to 10,502 in February 2027 (95% CI: 8,983–12,021) and peaks at 15,066 in July 2027 (80% CI: 14,073–16,059; 95% CI: 13,547–16,585). Because year-over-year changes follow a stationary AR(1), bands widen over the first quarter and stabilize near ±993 (80%) and ±1,519 (95%) calls (`ts_forecast_and_whatif.png`, `ts_forecast_whatif.csv`). Commanders can staff base rosters to the point forecast, trigger summer stand-by near the 80% upper bound, and cap overtime budgets at the 95% ceiling.

Two operational scenarios stress-test extremes outside the baseline:

1. **Summer Heatwave (+20% in Jun–Aug 2027):** A 20% summer demand surge adds 8,666 incidents across June–August and lifts July 2027 to 18,079 calls—1,494 above the 95% upper bound—showing that severe weather can breach statistical intervals quickly.
2. **AFA Call-Screening (−25% AFA calls):** Anchored to the 2024–2026 AFA share (35.23%) and unit false-alarm cost (£476.90), cutting AFA calls by 25% lowers total volume by 8.81%. By direct arithmetic, this frees **13,625 dispatches/year** (1,135/month; 6,330 in six months) and saves **£6.50M** in notional annual cost (£3.02M over six months). Rather than assuming fixed causality on response times, we report a transparent SLA sensitivity band: pairing the observed +39.37 pp cross-station breach penalty (61.03% vs 21.66% home-station) with a conservative 2 pp to optimistic 5 pp drop in cross-station dispatch share yields **1,053–2,632 avoided 6-minute SLA breaches/year** (88–219/month).

**Limitations.** Univariate monthly series cannot foresee abrupt heatwaves, major public events, or call-challenge policy changes, as seen in summer 2026. Citywide aggregates also hide station-level congestion in outer boroughs, so forecasts should be paired with Section 4's dispatch risk model and refit quarterly.

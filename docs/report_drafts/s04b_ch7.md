## 4.3 Model Improvement Experiments

The depth-6 decision tree in Section 4.2 achieved a mean ROC-AUC of 0.8093, below our target of 0.82. Could combining trees help a duty commander identify calls where the first engine would take more than six minutes to arrive? We used the same five stratified folds across 32,000 training records. The [experiment log](../../outputs/tables/m2_experiment_log.csv) records each control and the change from the previous best. Seven of the 25 entries reused predictions to compare thresholds.

We used scikit-learn pipelines (Pedregosa et al., 2011) to evaluate bagging and boosting. Random forest averaged predictions from trees fitted to bootstrap samples, raising ROC-AUC to 0.8272. Boosting adds trees sequentially to correct earlier errors. Untuned LightGBM (Ke et al., 2017) scored 0.8316 and XGBoost (Chen & Guestrin, 2016) scored 0.8263. `RandomizedSearchCV` tested 10 random forest settings and 20 LightGBM settings. For Bayesian optimisation of LightGBM and XGBoost, we used the tree-structured Parzen estimator (TPE) in Optuna (Akiba et al., 2019). Tuning raised random forest to 0.8300 and XGBoost to 0.8329.

To limit Colab CPU time, we set the Optuna budget in advance at 20 trials per model (planned range 20–25). Both LightGBM searches shared a baseline, folds and search space. Random search tested 20 distinct settings and peaked at 0.83298. TPE tested 18 and reused two results. It scored 0.83371 with 140 trees, up to 63 leaves per tree and a learning rate of 0.1. The small difference gives little evidence of a general advantage for TPE. Reusing folds for tuning may also inflate the winning score. The appendix lists the grids and best settings.

We expected that removing weak inputs might improve generalisation. We fitted each selector and principal component analysis (PCA) inside the training folds, keeping untuned LightGBM fixed. LightGBM scored 0.83156 with all 42 encoded features. The best mutual information subset retained 30 and scored 0.83116. Embedded selection by forest importance retained 21 and scored 0.83059. PCA retained at least 95% of the variance in 16 components, yet ROC-AUC fell to 0.80905. High variance need not preserve information about delays, and rotating the feature axes may make useful tree splits harder to find. Features that appear weak individually may also contribute in combination. We retained all 20 original dispatch-time inputs.

**Candidate performance and cost on Windows**

| Model | Five-fold ROC-AUC ± SD | Fit (s) | ms per call | MB |
|---|---:|---:|---:|---:|
| Decision tree | 0.80934 ± 0.00217 | 0.263 | 6.351 | 0.033 |
| Tuned random forest | 0.83000 ± 0.00253 | 4.855 | 14.820 | 78.678 |
| Tuned LightGBM | 0.83371 ± 0.00345 | 0.777 | 8.094 | 0.993 |
| Tuned XGBoost | 0.83290 ± 0.00285 | 0.913 | 7.188 | 0.490 |
| Soft voting | 0.83531 ± 0.00292 | 7.258 | 28.196 | 80.173 |
| Stacking | 0.83530 ± 0.00289 | 21.016 | 29.297 | 80.174 |

*Source: [Windows efficiency measurements](../../outputs/tables/m2_efficiency_table.csv). Fit time covers one fit on 32,000 rows. Latency averages 1,000 single-record predictions including preprocessing.*

Soft voting averaged the three tuned models’ probabilities. Stacking used logistic regression to combine predictions from three inner folds within each training fold. Voting gained 0.00160 over LightGBM but took over three times as long per call and required maintaining three models. XGBoost was smaller and 0.906 ms faster than LightGBM. We chose LightGBM (E9-LGBM) for its leading single-model score, size below 1 MB and ease of explanation. It improved on the Chapter 6 tree by 0.02437.

![Five-fold ROC-AUC from the Chapter 6 baseline to tuned LightGBM, with voting and stacking shown separately.](../../outputs/figures/m2_improvement_path.png)

## 4.4 Final Evaluation and Explainability

A missed delay could cost a commander the chance to review support options. Too many false alerts could erode trust. We therefore maximised the Matthews correlation coefficient (MCC) subject to recall of at least 75% on pooled out-of-fold (OOF) predictions for the 32,000 training calls. We screened 201 cutoffs in steps of 0.005. Recall met the target at both 0.500 (75.19%) and 0.495 (75.62%). Lowering the cutoff raised MCC only from 0.49482 to 0.49493, with 46 fewer misses and 74 more false alerts. We would accept that trade-off for a quick vehicle availability check. Automatic dispatch of another engine would require evidence on resource costs.

We locked LightGBM and the strict rule `p > 0.495` before evaluating the 8,000 held-out calls once. ROC-AUC reached 0.8405 and recall was 76.58%, meeting both targets. Average precision was 0.7234, precision 62.75%, F1 0.6898, MCC 0.5161 and Brier score 0.1597. The model missed 626 breaches and issued 1,215 false alerts. These results support human review of high-risk calls, with the commander retaining responsibility for dispatch decisions.

| Actual response time | No alert | Alert |
|---|---:|---:|
| At most six minutes | 4,112 | 1,215 |
| Over six minutes | 626 | 2,047 |

We used TreeSHAP (Lundberg et al., 2020) to explain predictions for 2,000 sampled test calls. Cross-station dispatch outranked estimated distance by mean absolute contribution (0.857 versus 0.488 log-odds). For [call 36873](../../outputs/figures/m2_shap_waterfall_case.png), the highest-scoring correctly flagged breach with a predicted risk of 98.43%, cross-station dispatch contributed +1.993 log-odds. Local engines may already have been busy. We would investigate vehicle availability in areas with frequent cross-station responses. SHAP alone cannot establish that dispatching from another station caused a delay.

![Global TreeSHAP contributions to predicted breach risk across 2,000 sampled calls.](../../outputs/figures/m2_shap_beeswarm.png)

The strongest predictor also presents the main obstacle to live use. The historical flag depends on which engine actually arrives first. A commander may not know that when assigning vehicles. Omitting it reduced validation ROC-AUC from 0.8337 to 0.7289. We would derive the flag from the planned dispatch and record which engines were available at that moment. We would then test on later months, logging alerts without influencing dispatch. Road travel times could replace straight-line distances to station-area centroids. We estimated these from the full training split, including validation locations, so future validation should recalculate them within each fold.

The Colab CPU run took 27 minutes 19 seconds, exceeding our target of 5–8 minutes. PCA, XGBoost and ensemble scores varied slightly across platforms. LightGBM reproduced all 32,000 OOF decisions. Colab displayed archived test results without repeating the evaluation.

---

**References for Sections 4.3–4.4**

Akiba, T., Sano, S., Yanase, T., Ohta, T., & Koyama, M. (2019). Optuna: A next-generation hyperparameter optimization framework. In *Proceedings of the 25th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining* (pp. 2623–2631). Association for Computing Machinery. https://doi.org/10.1145/3292500.3330701

Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining* (pp. 785–794). Association for Computing Machinery. https://doi.org/10.1145/2939672.2939785

Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. In I. Guyon, U. von Luxburg, S. Bengio, H. Wallach, R. Fergus, S. Vishwanathan, & R. Garnett (Eds.), *Advances in neural information processing systems* (Vol. 30, pp. 3146–3154). Curran Associates. https://proceedings.neurips.cc/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html

Lundberg, S. M., Erion, G., Chen, H., DeGrave, A., Prutkin, J. M., Nair, B., Katz, R., Himmelfarb, J., Bansal, N., & Lee, S.-I. (2020). From local explanations to global understanding with explainable AI for trees. *Nature Machine Intelligence, 2*(1), 56–67. https://doi.org/10.1038/s42256-019-0138-9

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*(85), 2825–2830. https://www.jmlr.org/papers/v12/pedregosa11a.html

**Appendix – Experiment log (Windows)**

Each row names the control for the change. The delta compares mean ROC-AUC with the previous running best. MI denotes mutual information and RF denotes random forest. “Yes” marks an increase in the best mean CV ROC-AUC so far. Soft voting (E10-Vote) achieved the highest score. We selected E9-LGBM for deployment. The call-time check and threshold changes were outside the ranking.

| ID | Change (control) | CV AUC ± SD | Δ vs best | Train (s) | Improved running best |
|---|---|---:|---:|---:|---|
| E0 | Majority class | 0.50000 ± 0.00000 | — | 1.011 | Baseline |
| E1 | Depth-6 tree (E0) | 0.80934 ± 0.00217 | +0.30934 | 1.601 | Yes |
| E1-LR | Logistic regression (E0) | 0.80770 ± 0.00323 | -0.00164 | 1.591 | No |
| E2 | Random forest (E1) | 0.82718 ± 0.00260 | +0.01783 | 12.542 | Yes |
| E3 | LightGBM (E1) | 0.83156 ± 0.00263 | +0.00438 | 1.642 | Yes |
| E4 | XGBoost (E1) | 0.82626 ± 0.00169 | -0.00530 | 2.434 | No |
| E5-10 | MI, 10 features (E3) | 0.82960 ± 0.00324 | -0.00196 | 5.905 | No |
| E5-20 | MI, 20 features (E3) | 0.83096 ± 0.00260 | -0.00060 | 5.440 | No |
| E5-30 | MI, 30 features (E3) | 0.83116 ± 0.00234 | -0.00040 | 5.912 | No |
| E6 | Forest importance, 21 features (E3) | 0.83059 ± 0.00277 | -0.00096 | 5.383 | No |
| E7 | PCA, 16 components (E3) | 0.80905 ± 0.00387 | -0.02250 | 1.893 | No |
| E8-RF | Random search, RF (E2) | 0.83000 ± 0.00253 | -0.00156 | 30.850 | No |
| E8-LGBM | Random search, LightGBM (E3) | 0.83298 ± 0.00244 | +0.00142 | 2.561 | Yes |
| E9-LGBM | TPE, LightGBM (E3) | 0.83371 ± 0.00345 | +0.00074 | 3.368 | Yes |
| E9-XGB | TPE, XGBoost (E4) | 0.83290 ± 0.00285 | -0.00081 | 3.969 | No |
| E9-Call | Omit cross-station flag (E9-LGBM) | 0.72893 ± 0.00470 | — | 2.533 | No |
| E10-Vote | Equal-weight voting (E9-LGBM) | 0.83531 ± 0.00292 | +0.00160 | 31.793 | Yes |
| E10-Stack | Logistic stacking (E10-Vote) | 0.83530 ± 0.00289 | -0.00002 | 98.858 | No |
| T-LogReg | Cutoff 0.455 (E1-LR) | 0.80770 ± 0.00323 | — | 0.000 | No |
| T-Tree | Cutoff 0.515 (E1) | 0.80934 ± 0.00217 | — | 0.000 | No |
| T-RF | Cutoff 0.415 (E8-RF) | 0.83000 ± 0.00253 | — | 0.000 | No |
| T-LGBM | Cutoff 0.495 (E9-LGBM) | 0.83371 ± 0.00345 | — | 0.000 | No |
| T-XGB | Cutoff 0.515 (E9-XGB) | 0.83290 ± 0.00285 | — | 0.000 | No |
| T-Voting | Cutoff 0.480 (E10-Vote) | 0.83531 ± 0.00292 | — | 0.000 | No |
| T-Stacking | Cutoff 0.355 (E10-Stack) | 0.83530 ± 0.00289 | — | 0.000 | No |

*Timing.* Chapter 6 times cover the CV loop. E2–E9 times cover five fits per configuration, excluding search overhead. Voting sums shared base fits. Stacking includes its inner folds. These costs overlap. The seven T rows reuse OOF probabilities and require no new fit.

**Appendix – Chapter 7 search settings**

E8 used random search and E9 used Optuna TPE. Four of the 20 XGBoost trials repeated earlier settings, leaving 16 distinct configurations. A dash indicates that the method was not applied. See the [Chapter 7 notebook](../../notebooks/02b_ch7_experiments_shap.ipynb), Sections 7–9 and 15.

| Model | Hyperparameter | Candidate values | Best E8 | Best E9 |
|---|---|---|---:|---:|
| Random forest | `n_estimators` | 64, 96, 128, 160 | 160 | — |
|  | `max_depth` | 10, 14, 18, None | None | — |
|  | `min_samples_leaf` | 1, 3, 6, 12 | 3 | — |
|  | `max_features` | sqrt, 0.4 | 0.4 | — |
|  | `max_samples` | 0.65, 0.85, 1.0 | 1.0 | — |
| LightGBM | `n_estimators` | 60, 100, 140, 180 | 140 | 140 |
|  | `learning_rate` | 0.03, 0.05, 0.08, 0.1 | 0.1 | 0.1 |
|  | `num_leaves` | 15, 31, 47, 63 | 31 | 63 |
|  | `min_child_samples` | 20, 40, 80, 120 | 40 | 20 |
|  | `colsample_bytree` | 0.7, 0.85, 1.0 | 1.0 | 0.7 |
|  | `reg_lambda` | 0.0, 1.0, 5.0, 10.0 | 10.0 | 10.0 |
| XGBoost | `n_estimators` | 60, 100, 140, 180 | — | 140 |
|  | `learning_rate` | 0.03, 0.05, 0.08, 0.1 | — | 0.1 |
|  | `max_depth` | 3, 4, 5, 6 | — | 6 |
|  | `min_child_weight` | 1, 3, 6, 10 | — | 10 |
|  | `subsample` | 0.75, 0.9, 1.0 | — | 0.9 |
|  | `colsample_bytree` | 0.7, 0.85, 1.0 | — | 1.0 |
|  | `reg_lambda` | 1.0, 5.0, 10.0 | — | 10.0 |

**Appendix – AI tools statement (LI MINGZHU, M3)**

I used OpenAI Codex to help develop the Chapter 7 pipeline, generate and debug experiment code, and check the exported model and saved results. Codex also helped resolve dependency and figure-loading issues, run the notebook in a fresh Google Colab CPU session and compare the results with the Windows run. I used ChatGPT and Codex to analyse model performance, interpret out-of-fold metrics and TreeSHAP results, and check my reasoning. I chose LightGBM and assessed the trade-off between missed delays and false alerts using the recorded results. ChatGPT also helped me draft the English text from my own explanations.

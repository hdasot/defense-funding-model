# Comparison plan | 3a.1

[Feature configuration](../configs/features.json) defines the active families, delays and 16-field baseline. [Research allowlist](../configs/research_allowlist.json) fixes the broader panel. [Experiment configuration](../configs/experiments.json) declares candidate comparisons. These are plans only.

|Group|Fields|Question|
|---|---:|---|
|F0|7|How much does timing, current volume and previous II experience explain?|
|F1|26|Does historical scale or funding mix add information?|
|F2|37|Does activity timing or momentum improve on totals?|
|F3|8|Does variability add information beyond phase mix?|
|F4|11|Does component concentration matter?|
|F5|0|Defer specialization pending stable categories.|
|F6|0|Reserve for government funding and policy.|
|F7|0|Reserve for macroeconomic releases.|
|F8|0|Reserve for geopolitical and supply chain measures.|

## Protocol for later approval

1. Lock the [2C temporal design](temporal_evaluation_design.md). Compare training-only prevalence overall and by visible experience, the compact baseline, then cumulative configured panels and leave-one-family-out variants. Keep identical IDs, dates, target horizon, weighting, seed and delay within each comparison. Treat the four delay scenarios separately. Do not drop sparse firms to favor a panel.
2. Use expanding folds with outcome maturity plus six months strictly before assessment. Keep the final chronological test sealed through feature, tuning and calibration decisions. Report emerging, established, unknown, unseen-company, equal-firm and nonoverlapping-window results. Cluster uncertainty by company and inspect common calendar shocks.
3. Within training folds handle missing values and missingness indicators, transformations, collinearity and regularization. Avoid redundant totals and parts in unpenalized designs. In Phase 4, any smoothed peer rates require earlier fully matured labels, time-ordered out-of-fold training values and smoothing estimated on past rows only.
4. Compare regularized logistic, elastic net logistic, random forest, XGBoost, LightGBM and GAM against historical baselines. Report Brier, log loss, ROC-AUC, PR-AUC, calibration curves, precision and lift at prespecified K. Select on development evidence with uncertainty and computational cost. No performance gates have been set.
5. Record versions, source digest, feature order, split IDs, hardware, thread count and batch size. Separate cold startup from warmed single-row latency p50/p95/p99 and batch throughput. Measure training, feature and end-to-end time, peak RAM, CPU utilization and serialized bytes under identical loads. No inference benchmarks exist yet.

## 3B.1 extension

[Macro config](../configs/macro.json) expands F7 into A-D. Use the original 16 alone, then add matched nominal dollars, real dollars, inflation, rates or the five compact variables in separate experiments. Seventh panel explores all eligible research features after resolving exact dependencies inside folds. Repeat with and without month sine/cosine and trend, plus calendar-only controls. Hold IDs, as-of scenarios, maturity, preprocessing budget and folds fixed within each comparison. Report coverage losses, calendar-block uncertainty, equal-month and company-weighted metrics. Never infer thousands of independent national conditions from repeated firms. Keep the existing model and cost protocol.

## Phase 4B

[Configuration](../configs/research.json) and SPECS in src/models/content.py record the panels. M7 = A+B+L, M8 = masked TF-IDF, M9 = latent text, M10 = M7 plus masked text, M11 = 4A baseline plus A+L+C+F+G, M12 = baseline plus A+L and masked text on emerging recipients, M13 = A+L and masked text on first eligible emerging recipients. Phase 4A models remain frozen. All new panels are research-only. Component, calendar, reported amount, strict versus lighter scrubbing, blanket phase removal, specialist, no-text and three-month company delay variants use the same fixed dates. Peer adds I to M11. See [results](../reports/phase_4b_tables.md).

## Phase 4C.1

The [frozen plan](../configs/phase4c.md) and CORE/CHECK dictionaries in src/models/phase4c.py define 25 fixed and seven expanding specifications per year. No tuning. M14 and M15 extend 26 history terms with the fixed row-weighted Elastic Net C=1, L1 ratio .5. Annual fits follow the existing equal-company C=.1, ratio .5. Other fits use inverse company-frequency weights and L2 C=.1. M16 updates M11. M17 refines M10. M18 combines dynamic position, research similarity, density, refined words, award structure, component and timing. M19 restricts training to emerging or emerging first appearances. Specialist predictions outside the training cohort are stress tests only.

E and H denote expanded and baseline histories. A, B, C and L retain structured calendar and award, frozen amount block, style and branch. P replaces B with dynamic position. X keeps only log amount. W and V are refined words and their 25 latent components. D joins updated similarity and density. S is fiscal elapsed days. T is event timing. N, N2 and NR designate revised national growth under one year, two years and CPI adjustment. Named exposure terms use the corresponding differential. National, DeptBudget, M15, Lag2, Real, Count, Value, Recent and WithBudget are retrospective Track B only. Dept adds branch indicators alone. Position, NoTiming, NoText, NoPeers and Delay variants isolate the blocks shown in the code. [Results](../reports/phase_4c_tables.md).

## Phase 5A

[Protocol](../configs/phase5a.md) and [configuration registry](nonlinear_modeling_methodology.md) specify M20 through M25. The [tables](../reports/phase_5a_tables.md) include all 63 fits and prediction-only sensitivities. Raw probabilities are preserved locally for review.

## Phase 5B.1

[Frozen protocol](../configs/phase5b1.md), [strategy registry](temporal_training_strategies.md) and [results](../reports/phase_5b1_tables.md). Domain labels and retrospective shifts are diagnostic only. The supplementary equal-row baseline isolates company weighting from recency.

## Phase 5B.2

The [frozen protocol](../configs/phase5b2.md) compares 36 and 84 prior months on shared development observations and varies the training start separately. The [results](../reports/phase_5b2_historical_expansion.md) retain the three-year population for sensitivity analysis only. Neither rolling window replaces the canonical history rules. No calibration or promotion.

## Phase 5B.3

[Probability calibration](../reports/phase_5b3_probability_calibration.md) uses a single frozen training vintage in the experimental three-year population. Retain rankings for research. No calibrated probabilities promoted. The seven-year framework remains canonical.

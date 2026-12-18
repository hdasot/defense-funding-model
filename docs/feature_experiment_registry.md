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

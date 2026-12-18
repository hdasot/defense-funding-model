# Phase 4A | Retrospective research only

No operational approval. Use the [company outcome](company_outcome_methodology.md), [history rules](feature_methodology.md) and [economic calendar](macroeconomic_methodology.md). The outcome is any recorded standard II start at the same firm during the next 24 months. A negative assumes public coverage. Timing, backfilled identities, later revisions and retrospective trigger selection remain limitations.

## Population firewall

prepare.py verifies the processed and feature Parquet digests against their manifests, configuration, column allowlists, aligned IDs, dates, scenario metadata, eligibility and maturity. It constructs the union of permitted training and assessment IDs before requesting only those 24-month binary states from Parquet. It counts 1,795 reserved IDs from administrative metadata. It makes no predictions for those rows. Whole-file integrity hashing does not interpret their outcomes. The runner has only 8,120 distinct development origin rows. Raw identifiers are confined to local grouping and ordinal joins. Neither identifiers nor administrative dates, retrospective cohorts, financial outcomes or maturity enter X.

|Assessment|Training from Jan 2011 through|Train|Assessment rows|
|---|---|---:|---:|
|Fixed Jan 2017 through Dec 2018|Jun 2014|4081|2235|
|2016|Jun 2013|3091|1060|
|2017|Jun 2014|4081|1117|
|2018|Jun 2015|4825|1118|

Training month-end plus 30 calendar months must precede assessment start. The fixed split omits 6,609 purged eligible rows and the reserved set. Only approved rolling windows reuse gaps. Fixed and rolling results overlap. No random splitting or pooling. First eligible sensitivity checks earlier eligible keys including gaps without reading those labels.

## Estimators

M0 is mature training prevalence. M1 estimates unsmoothed rates by delay-visible emerging, established or unknown status. M1freq crosses status with previous II counts 0, 1, 2-4, 5-9 and 10+, shrinking toward training prevalence with 20 pseudo-observations. Missing counts fall into the lowest bin within their status. Unobserved cells fall back to training prevalence. New firms use their available histories.

M2 and M3 use the [16 inputs](../configs/features.json). M2 uses infinite C, M3 finite L2. M4 adds the five [compact economic fields](../configs/macro.json). M5 adds i_n, usd, usd_12, mean_usd, decay_ii_12, decay_usd_12, gap_median, sd_usd, inactive_q_share and active_fy to M3. This samples scale, timing and variability without every overlapping window. M6 adds compact economics to M5. Real alternatives replace monetary summaries using 2004 dollars. The separate M6real variant also drops nominal SD because no corresponding real SD was registered. Use the matched four-field experiments for direct comparison.

Fixed log1p applies to last-event age, decay, nonnegative money, II, I, direct, trigger and trailing annual counts, and median gaps. Signed deltas remain linear. Preserve extremes. Training-only median imputation adds indicators for columns missing during fit. StandardScaler uses unweighted training moments even for weighted objectives. All subsequent rows use frozen order and scale. Missing indicators can coincide. Log rank, constant and duplicate counts, condition number, convergence and iterations. Rank deficiency makes M2 coefficients nonunique. No formal proof excluding separation. Favor shrinkage. Coefficients and exp(beta) refer to a one-standard-deviation change in transformed inputs, conditional on others. They lack causal or significance interpretations.

Fit logistic losses with unit weights or inverse training firm frequency normalized to mean one. No class balancing. L-BFGS uses C 0.001, 0.01, 0.1, 1, 10, 100 for L2. SAGA compares C 0.01 and 0.1 crossed with L1 fractions 0.1, 0.5, 0.9 plus 1 and 10 at 0.5. Larger C weakens shrinkage. Seed 416, 2500 iterations, tolerances 1e-8 and 1e-4 respectively. Reject convergence warnings from selection. Constrained rolling runs use firm weights and C 0.1 with elastic fraction 0.5 where applicable. These check family stability rather than independently testing the winning configuration.

Choose the lowest equal-firm Brier within each primary family across both weightings and converged settings. A nested assessment before the first validation would leave very little history after the 30-month embargo. Reuse of fixed validation for selection makes results optimistic. Keep the test sealed. Secondary experiments explore separate cohorts and interactions between prior II status and trigger count, annual count, I recency, count momentum and component breadth. Do not choose a final deployment policy here.

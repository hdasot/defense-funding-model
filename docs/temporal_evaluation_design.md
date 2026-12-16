# Proposed evaluation | no model fitted

Use expanding calendar folds and a final forward test. Fit only on observations with inclusive horizon end plus the configured buffer strictly before the next forecast period. A longer horizon or lag requires rebuilding partitions. All preprocessing, encodings, missing-value rules, company maps, text vocabularies and calibration must use permitted past information only.

|Fixed block|Origin dates|Eligible rows|Companies|
|---|---|---:|---:|
|Initial training|Jan 2011–Jun 2014|4,081|1,565|
|Validation|Jan 2017–Dec 2018|2,235|1,185|
|Final test|Jul 2021–Mar 2023|1,795|1,163|
|Purged gaps|Jul 2014–Dec 2016 and Jan 2019–Jun 2021|6,609|3,092|

The latest initial training window is ready June 2014 plus 30 months, before January 2017. Validation is ready by June 2021. Freeze choices and calibration before opening the final test for model evaluation. The test has been counted for population QA and is unused for model fitting or scoring. Keep its outcome breakdown out of model selection. The retrospective source is still a revised snapshot.

|Expanding assessment year|Mature prior training|Assessment rows|Rows at firms unseen in training|
|---|---:|---:|---:|
|2016|3,091|1,060|344|
|2017|4,081|1,117|365|
|2018|4,825|1,118|424|

Use 2016 as the earliest diagnostic fold, with 30 months of training origins, and check sensitivity to requiring a longer history. Annual rolling validation and fixed validation overlap. Do not pool them as independent replications. Allow quarterly refits only with mature history. Recompute historical state at each origin, including any interim events already available, without adding labels still in flight.

Compare past-only overall prevalence, smoothed component rates, experience-stratified prevalence, prior observed II frequency and regularized logistic regression with experience interactions. Require incremental performance over recipient history before considering more complex models. Unknown history gets its own stratum. Compare pooled against separately calibrated emerging and established models only if fold sizes support it.

Report log loss, Brier score, calibration plots, PR-AUC and ROC-AUC by cohort, repeated and unseen companies, component and time. Resample entire companies for uncertainty and use calendar blocks to assess shared shocks. Show both row and equal-firm weights, with training weights computed only from that fold. Compare 24-month disjoint origins, first observations and removal of the most prolific recipients defined on past counts. Do not use random row splits. Estimates from historical performance dates and actual live forecasts must remain separate.

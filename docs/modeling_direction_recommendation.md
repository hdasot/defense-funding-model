# Modeling direction

**B • Narrow the next feasibility experiment to Air Force and Navy.** Preserve Army research and the full DoD objective pending approval. No training authorization follows from this recommendation.

|Option|Development scale and usefulness|Identification and bias|Methods and operating cost|
|---|---|---|---|
|Full Defense project|16,515 FY2011–22 eligible starts. Most generalizable project question.|Uneven anchors and incomplete negatives. Branch artifacts can dominate. Historical public feature timing unknown.|Hierarchical logistic after validation. Multiple branch-specific review paths are expensive to maintain even with free compute.|
|Air Force and Navy project|10,517 starts. Retains individual research decision value.|High tracking continuity conditional on Screen A. No established recall or negatives. Selected branches cannot represent Defense. Prospective frozen features possible.|Most interpretable project pilot. Historical baseline then regularized logistic with branch effects. Local batch feasible.|
|Company event|14,091 proposed entity/start-month units across Defense. Useful for account monitoring.|No need for parent award, but incomplete identity and company survival bias persist. Any new standard II can be unrelated. Freeze historical identity.|Use one observation per company-month, consider nonoverlapping origin cohorts, firm weights, clustered uncertainty and unseen-firm tests. Less review, local compute.|
|Quarterly activity|49 distinct performance-start quarter buckets among eligible I records, not 49 complete target observations. Portfolio planning only.|Fewer linkage errors. Missing dates, fiscal changes, publication lags and revisions distort totals. Need complete as-of target counts.|Seasonal naive then count regression with exposure and overdispersion checks. Few periods for evaluation. Lowest ongoing burden.|

No design has a verified historical public feature panel. Prospective observation improves provenance at the cost of waiting for follow-up. If branch-specific evidence fails, seek approval for a company-level **recorded** award event before pursuing aggregate forecasting.

## Statistical gates

A mature window alone does not prove absence. Supported positives need the earliest corresponding standard instrument. Supported negatives need audit evidence of exhaustive capture and resolved identity for the complete interval, or authoritative closure excluding other paths. Missing or conflicting links stay unknown. Insufficient follow-up is censoring, and unreliable dates require separate review. Excluding hard cases can select on outcomes. No valid binary training population was established.

Positive-unlabeled learning under random positive labeling is implausible given branch and recipient workload differences. Conditional selection correction would require externally identified detection propensities and support across strata. Survival analysis estimates time to a correctly ascertained event under defensible censoring. It cannot recover silent misses. Before fitting, vary missed transitions and false links by branch, cohort and workload. Report bounds from verified positives through positives plus all unknowns. Narrow scenarios only with external evidence.

First working model, if authorized after gates, should compare mature past-only branch rates with regularized logistic regression on a small approved feature set. Use rolling time splits with label maturity gaps, firm-cluster uncertainty and separate unseen-company evaluation. Compare Brier score, log loss, calibration and precision-recall against prevalence. Fit any recalibration on a later validation fold only.

Later options include partially pooled branch intercepts when enough branches have comparable outcomes, XGBoost for nonlinear interactions if it improves out-of-time probability quality, and discrete-time hazards for reliable event timing. Use conditional amount regression only with verified initial dollars, inspect inflation and outliers, and multiply conditional mean by event probability for expected value. Explain calibrated predictions with coefficient effects or SHAP after checking correlated features and missingness artifacts. No causal interpretation.

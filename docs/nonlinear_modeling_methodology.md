# Phase 5A | Nonlinear research design

The [pre-fit plan](../configs/phase5a.md) fixes the primary C comparisons. All 63 fits use CPU. Only development ordinals enter fitting. The 4A development digest covers the fold indices, identities, origin dates, features and outcomes. A strict check requires every training deadline (24 calendar months plus six for reporting) to precede assessment. Fixed training covers January 2011 through June 2014, validation January 2017 through December 2018. Expanding assessments score 2016, 2017 and 2018. They overlap the fixed assessment. Reserved July 2021 through March 2023 is excluded. No validation stopping or probability correction.

## Inputs

A takes 16 original M3 variables and B adds the ten M5 terms. Both reuse log transforms. C adds log median Phase I amount, number of awards, topics, components and solicitations, fiscal month, three component amount percentiles, 24-month reference size, count and dollar growth, area position, technology count and dollar growth, and one indicator per training component. Unseen categories yield zeros. D adds 25 training-only latent components from 4B, six historical similarity and density variables and five document style measures. E adds pending, enacted and prior delay mean to C. No revised budget amounts or company identifiers enter the models. See [peer timing](dynamic_peer_methodology.md). Reported dimensions count scalar inputs then transformed columns, before tree splits or GAM basis expansion.

Training medians and indicators for training missingness apply except primary histogram boosting, which handles missing values natively. GAM also uses training standardization. C has 55 fixed inputs, expanding to 73 with indicators. Missing award and peer stresses blank columns 26 through 31 or 32 through 40 (zero based) at prediction. Component and company history remain available. D missing text removes all 36 additional columns but retains C activity proxies. Delays age the peer bank, leaving the same 465 cases and other features unchanged.

## Capacity and weighting

Each family ran A/B/C, one C alternative, one C observation-weighted variant and one C seed replay. Three expanding C fits per family, D/E for each boosting algorithm and three consistently delayed HGB fits complete the budget. Seed 416 changes to 417 in the replay. Deterministic GAM and HGB without subsampling can coincide. No selection by the final test. Default training mass per observation is N divided by the product of the number of firms and that firm's count in the training fold. The row variant uses unit weights.

|Family|Primary configuration|Alternative|
|---|---|---|
|M20 RF and M21 Extra Trees|200 trees, depth 6, leaf 20, square-root features, bootstrap RF only|300 trees, depth 9, leaf 10, half features|
|M22 HGB|100 rounds, rate .04, depth 3, seven leaves, minimum 45, L2 8, native missing|150 rounds, .05, depth 4, 15 leaves, minimum 25, L2 3, imputed|
|M23 XGB|Binary logistic histogram, 100 rounds, .04, depth 3, child weight 12, gamma .1|150 rounds, .05, depth 4, child weight 6, gamma zero|
|M24 LGB|Binary, 100 rounds, .04, depth 3, seven leaves, minimum 45|150 rounds, .05, depth 4, 13 leaves, minimum 25|
|M25 logistic GAM|Five spline bases, penalty 12|Six bases, penalty 3|

XGB and LGB use .8 row and feature sampling, L1 .3 and L2 6, changing to .9, .1 and 3. LGB resamples every round. GAM smooths previous II count, I and II recency, annual activity, activity change, concentration, amount, 24-month position and peer count where present. Remaining nonconstant columns enter linearly. Alternative settings bundle several changes, so they cannot identify individual hyperparameter effects.

## Interpretation

Tables use 0 for fixed, bare M numbers for primary C, letters for feature changes, alt for capacity, row for weights, seed for replay, digits for delay refits, score plus digits for prediction-only delays. First eligible means earliest eligible since January 2011. The company can obtain a recorded standard Phase II on any project. Unobserved outcomes remain recording assumptions. Monthly top tenth rounds up, using fractional ties at the boundary. Precision and lift are averaged across months. Pooled precision counts selected positives over all slots. Capture uses all positives. The separate five-policy tables report 100 seeded simulations. Events counts all distinct subsequent awards, FirstEvents counts distinct earliest awards. Coverage divides distinct picks by full group firms. No individual scores are published.

Firm resampling preserves paired scores and aggregates repeated rows within firm. Calendar resampling uses eight circular three-month blocks for fixed assessment or four annually, retaining entire monthly decisions. Each uses 2,000 draws. Intervals condition on predictions and omit retraining, selection, vintage errors and regime uncertainty. Calibration intercept and slope are diagnostic logistic regressions on logits. ECE uses ten fixed probability bands. Extreme counts use below .05 or above .95. Unknown history has only 15 rows. Reported inactive means zero prior I, II and direct activity. Infrequent removes the top 1% by training frequency. OtherTopic excludes AF183-005 after observing concentration and is exploratory.

Permutation shuffles each family jointly five times on the primary cohort. Correlated terms can substitute across blocks. Missing patterns move with their raw values. Native importances describe original columns only and use different estimator scales. ICE curves vary 24-month position on the training 5th to 95th percentile grid, holding other fields fixed. Only their aggregate envelope is published. The GAM interval is an approximate pointwise model interval without clustered inference or smoothing-selection correction. Counterfactual combinations can be implausible. No causal inference.

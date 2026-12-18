# Phase 5A | Can nonlinear models improve early discovery?

**No dependable incremental gain yet.** Random Forest is a credible probability challenger. Histogram boosting merits monitoring research. None of the six primary nonlinear models beat the existing discovery references on fixed monthly lift, and every one fell below random ranking in the 2018 expanding assessment. Retain M5, M10 and the dynamic Position comparison. No deployment or calibration. The July 2021 to March 2023 reserved test remains sealed.

## Fixed development comparison

The outcome is a publicly recorded standard Defense SBIR Phase II within 24 calendar months of a company Phase I origin, across any project. From 2,235 validation observations at 1,185 companies, 465 emerging companies appeared for the first eligible time since 2011. Of these, 219 had recorded events (47.1%). Monthly rounding created 56 slots in 24 months. Brier gives each company equal weight. Precision and lift average monthly results. A small number of selections can shift both materially.

|Model|Brier|ROC area|Average precision|Monthly precision|Lift|Emerging once precision / lift|
|---|---:|---:|---:|---:|---:|---:|
|M0 prevalence|.26268|.500|.471|44.3%|1.000|See tables|
|M1freq|.24967|.500|.471|44.3%|1.000|See tables|
|M3 ridge|.24744|.499|.495|48.3%|1.066|83.7% / 1.678|
|M5 Elastic Net|.24678|.515|.496|48.5%|1.071|83.9% / 1.662|
|M9 latent|.25371|.590|.550|55.0%|1.271|58.3% / 1.113|
|M10 research|.28154|.568|.600|63.4%|1.460|73.2% / 1.381|
|Position|.26619|.601|.633|66.5%|1.497|75.5% / 1.508|
|M20 Random Forest|.24430|.570|.574|49.5%|1.048|82.2% / 1.677|
|M21 Extra Trees|.24690|.547|.527|45.7%|.912|79.1% / 1.571|
|M22 histogram boosting|.25214|.579|.599|60.1%|1.312|84.6% / 1.703|
|M23 XGBoost|.25237|.567|.585|54.0%|1.128|81.5% / 1.620|
|M24 LightGBM|.25030|.566|.592|55.0%|1.160|81.7% / 1.625|
|M25 logistic GAM|.28636|.585|.591|64.1%|1.438|76.9% / 1.483|

![Brier and loss](figures/5a_brier.svg)
![Precision and lift](figures/5a_screen.svg)
![ROC and precision recall](figures/5a_roc.svg)

M20 minus M5 Brier was −.00248 (paired 95% firm interval −.0110 to +.0068, calendar interval −.0234 to +.0133). Across all firms, .20251 versus .20556 yielded −.00305 (−.00778 to +.00189). M25 minus M10 lift was −.0225 (−.4972 to +.5194). M25 had worse probability accuracy than M5 by .0396 (+.0184 to +.0606). An exploratory row-weighted GAM reached 1.511 lift but .27373 Brier. Treating this sensitivity as the winning model would exploit repeated use of the same validation population. Intervals are conditional, unadjusted for multiple experiments and do not include training or temporal uncertainty.

## What the feature comparisons show

M20 A/B/C scored .25117/.25166/.24430. History-only A and B both trailed the corresponding regularized references. The C result combines a new estimator with more information. It cannot be attributed to nonlinearity alone. The higher-capacity forest deteriorated to .25214. Seed 417 produced .24381 and 1.086 lift. Each alternative capacity bundle worsened primary Brier relative to its own C baseline. M22 row weighting improved Brier to .25010 and slope from .368 to .434 but reduced lift to 1.083. M20 scored .23259 among unseen firms and .20524 after excluding the most frequent 1% by training activity. Different subgroup prevalence prevents interpreting raw score differences as isolated effects.

D compact text moved M22/M23/M24 to .25019/.24896/.24806 and lift 1.082/1.165/1.123. E timing worsened each Brier. No revised budgets were used. XGBoost between 10 and 100 rounds reduced whole-population training Brier from .2188 to .1780 and validation Brier from .2193 to .2030. The widening gap and small last 25-round gain argue against simply extending boosting.

## Temporal failure

![Annual results](figures/5a_annual.svg)

|Assessment|First firms|Prevalence|Air Force|Median dollars|Median abstract words|Distinct topics|Position available|
|---|---:|---:|---:|---:|---:|---:|---:|
|2016|164|43.9%|28|148,644|179.5|144|161|
|2017|208|45.2%|40|149,505|152.5|169|207|
|2018|257|48.6%|114|122,438|178|154|255|

All three cohorts lacked topic overlap with their training banks under the exact code comparison, including empty sets. Mean previous I counts fell from .07 to .01. Position coverage stayed high. The 2018 cohort included 60 companies under AF183-005, versus eight under the largest 2017 topic. Excluding those 60 left 197 companies and 92 events. M10 lift recovered from .887 to 1.009 but M20 only rose from .527 to .568 and M22 from .573 to .614. No primary nonlinear model exceeded .773 even then. The composition change warrants investigation and leaves most of the failure unexplained.

M20 annual lift was 1.825, 1.625 and .527. Its worst Brier was .2650. M22 fell to .573 and .2799. M21 had the lowest 2018 nonlinear Brier at .2591, still worse than M5 at .2524 and 1.091 lift. Fixed and expanding results use different training histories. They cannot be pooled as independent tests. Calibration alone cannot repair ranking reversals.

## Earlier M18 instability and raw reliability

Before fitting, replay verified the previous M18 probabilities. Training and fixed validation median origin amounts were $100,000 and $148,174. Training had 75 unusable documents in 4,081 rows. Fixed validation had 21 in 2,235. Training medians and fitted indicators were retained. The maximum absolute transformed position-block value reached 8.95. Every primary trend value exceeded the training range, with a mean standardized trend of 5.245 and a coefficient of .221. Trend alone contributed about +1.16 log-odds relative to training. The entire calendar and structure block shifted +.921, versus −.217 for the timing terms themselves. Median logits rose from .477 to 1.517. Adding timing can change fitted coefficients elsewhere. Extrapolation and composition drift are plausible contributors. No replay discrepancy or direct evidence of a preprocessing bug was found.

![Calibration](figures/5a_reliability.svg)

M20 averaged 46.7% with a slope of .805 and ECE .059. M21 averaged 47.5% and ECE .015 despite weak discrimination. Boosting slopes of .367 to .437 show probabilities too widely spread even with roughly correct means. GAM slope .058 and ECE .222 are particularly concerning. M20 through M24 had no primary probabilities outside .05 to .95. GAM had three. Reliability counts and both weighting schemes are in the [tables](phase_5a_tables.md).

## Monitoring and information delays

![Population differences](figures/5a_groups.svg)

M22 monthly emerging precision was 90.6%, with 62 hits in 70 slots, 52 distinct firms and 45 distinct earliest events. Repeated slots accounted for 25.7%. Once-only selection reached 70 of 529 firms, with 57 hits, 81.4% pooled precision, 84.6% equal-month precision, 22.9% mean recall and 1.703 lift. M5 once-only had 83.9% monthly but 84.6% pooled precision. The ordering depends on weighting. There is no decisive monitoring winner.

Under 1/3/6-month extra peer delays, M22 score-only lift fell to 1.215/.993/.872. Consistent retraining yielded 1.178/1.109/1.146 and Brier .2466/.2452/.2450. M20 score-only lift fell to .910 by six months. Masking the current award block reduced M22 lift to 1.106, while masking peers increased lift to 1.448 but worsened Brier to .2546. Removing added D document information at scoring yielded .2492 and 1.144. All stress tests preserve the 465 firms. They cannot establish true publication dates.

## Interpretation and operating cost

![Grouped importance](figures/5a_importance.svg)
![Partial effects](figures/5a_effects.svg)

Permuting the peer block raised M20 Brier .0059, more than component (.0025) or award (.0022). M22 was most sensitive to the award block (.0034). Calendar permutations improved every primary model slightly. M20 native split importance favored amount, activity and recency. First appearances contain little company history, so these whole-training signals need not rank new firms. The GAM term increased across the award-position grid, but its poor calibration limits interpretation. Individual responses remain local. Neither associations nor permutation changes establish causality.

![Cost versus accuracy](figures/5a_cost.svg)

M22 had the lowest measured C pipeline median at 1.25 ms and approximately 169,000 rows/s in batches of 1,000. M20 took 25.69 ms and about 18,500 rows/s. All 63 pipelines reproduced their cached probabilities. [Benchmark scope](../docs/phase_5a_benchmarking.md) and [methodology](../docs/nonlinear_modeling_methodology.md) detail shared preprocessing, latency and limitations.

## Decision for review

Retain M5 and M3 as probability controls. Consider M20 for probability research and M22 for monitoring, with M10 and Position as discovery controls. First investigate temporal changes using existing development data and prespecify disjoint, fully mature calibration folds. Do not use the reserved period for selection. Evidence is insufficient for a nonlinear replacement or public predictions. No Phase 5B calibration has been performed.

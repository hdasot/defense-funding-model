# Phase 5B.3 | Probability calibration under historical shift

**Prioritize emerging-company rankings. Withhold absolute probabilities.** The best pooled probability result failed the prespecified temporal and uncertainty checks. These findings concern only the experimental three-year population. The seven-year framework remains canonical.

[Protocol](../configs/phase5b3.md) | [Methods](../docs/probability_calibration_methodology.md) | [Tables](phase_5b3_tables.md) | [Reliability](../docs/probability_reliability.md) | [Decisions](../docs/model_selection_readiness.md)

## Monitoring

The training vintage ended in June 2009. Maps fitted to 990 observations at 800 companies during 2012-14 were frozen through July 2017-December 2018. The evaluation contains 664 company-months at 583 firms. Each firm receives equal probability-metric weight. Observed prevalence was 53.69%. Monthly precision averages top-decile lists.

|Model|Raw mean|Raw Brier|Offset Brier|Platt Brier|Monthly precision|Lift|
|---|---:|---:|---:|---:|---:|---:|
|M1|62.7%|.2567|.2486|Unavailable|54.0%|.97|
|M3|25.3%|.3132|.2663|.2590|92.0%|1.70|
|M5|25.4%|.3103|.2632|.2602|93.1%|1.74|
|M20|62.1%|.2456|.2380|.2369|96.7%|1.82|
|M22|75.5%|.3231|.2772|.2504|85.7%|1.62|

M3 and M5 substantially underpredicted events while the other families overpredicted. Mean bias alone cannot diagnose excessive score spread. M20 Platt still had evaluation slope .770 and intercept .137. Its Brier gain over raw was .00870 (3.54%) and log loss fell from .6810 to .6649. The extra Brier gain over offset was only .00119. M22 gained more from estimating slope but remained weaker than the offset frequency control.

![Monitoring performance](figures/5b3_comparison.svg)

## Transport and sensitivity

M20 Platt reduced second-half 2017 Brier from .2333 to .2145. In 2018 it increased Brier from .2426 to .2441 and log loss from .6750 to .6802. Offset was worse still at .2463 and .6850. Prevalence moved from 54.5% to 56.1% under period-specific weights. Worst-period losses increased. The refitted M20 Platt minus raw Brier interval spans [-.0175, .0019] by company and [-.0243, .0139] by calendar block. Neither supports a dependable gain. These years informed prior development. The intervals are exploratory.

Of 583 monitored companies, 64 repeated and 88 appeared in earlier monitoring stages. Equal row weighting raised prevalence to 57.7% and reduced M20 Platt's advantage from .0087 to .0027. On 505 observations unseen across all earlier groups, Brier moved from .2567 to .2452. Removing Air Force left 412 rows and changed Brier from .2250 to .2105. These gains survive those exclusions but do not establish stability across years.

The historical builder already removes dated identity conflicts and unresolved outcomes. Unknown histories account for three later observations outside emerging and established populations. Missing early identifiers cannot be restored from the fitted sample. Phase I missing or invalid UEIs fell from 27.1% in 2004 to 10.8% in 2010. Unseen and component exclusions do not identify that selection effect. The experimental cache has one adjudicated target and no alternative release vintages or per-row dispute history. Canonical reporting scenarios use different histories and origins. No compatible reporting-delay or retrospective identifier counterfactual was available. No labels were altered.

## Screening and readiness

M20 ranked best here (AUC .631, average precision .727), but its monthly lists used 73 slots for 59 firms. The 70 positive slots give 95.9% pooled precision. Once-only and twelve-month cooldown both reached 73 firms and 85.8% mean monthly precision. Repeated outcome windows can reward repeated picks. First-appearance M20 AUC was only .530. No monotone adjustment changes any of these rankings.

![Reliability](figures/5b3_reliability.svg)

The highest M20 Platt bin covers only 15 firms. See the reliability note for observed frequencies and threshold tradeoffs. Retain M20, M5 and the M1 control for future comparison. Keep M22 as a sensitivity. Do not transfer coefficients or claim operational readiness.

## Computation

M20 monitoring Platt fit took 1.49 ms. Its coefficient pair used 42 bytes with exact JSON replay. Raw P50/P95/P99 were 21.34/24.73/26.71 ms. The additional mapping on cached scores took .0082/.0089/.0090 ms with about 3.16 million scores per second in batches. End-to-end calibrated tail latency was not directly measured. Peak working sets were 460.90 MiB for frozen scoring and 517.58 MiB for evaluation. All 203 automated tests passed. No reserved evaluation, deployment or production training occurred.

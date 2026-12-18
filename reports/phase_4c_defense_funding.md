# Phase 4C | Can fresher research histories or Defense funding improve discovery?

**Conditional go for controlled nonlinear research. Retain M5 for probability comparisons and M10 for discovery.** Dynamic position is worth carrying forward. No reliable first-appearance winner emerged. Revised Defense budgets should stay out of the operational feature set. The July 2021–March 2023 final test remains sealed.

## Decision and evidence

We estimate any recorded standard DoD SBIR Phase II within 24 calendar months of a company’s Phase I origin. A positive can concern another project. Non-events remain recording assumptions. First appearance means earliest eligible since January 2011. The primary fixed assessment contains 465 emerging companies, 219 positives (47.1%) and 56 slots across 24 months. A monthly screen rounds up, so 56/465 or 12.0% were selected. Each company contributes once to Brier. Precision averages months equally, and lift divides monthly precision by that month's prevalence before averaging. Fractional boundary ties supply primary estimates. The separate simulation averages 100 seeded tie allocations.

The [protocol](../configs/phase4c.md) preceded fitting. [Full tables](phase_4c_tables.md) include the reference and diagnostic runs, annual results, interval estimates, cohort sensitivity, costs and all five policies for emerging, established and pooled recipients. All comparisons are development estimates.

|Model|First Brier|ROC area|Monthly precision|Lift|Emerging once precision / lift|
|---|---:|---:|---:|---:|---:|
|M3 history|.24744|.499|48.3%|1.066|83.7% / 1.678|
|M5 expanded history|.24678|.515|48.5%|1.071|83.9% / 1.662|
|M9 latent|.25371|.590|55.0%|1.271|58.3% / 1.113|
|M10 research|.28154|.568|63.4%|1.460|73.2% / 1.381|
|M11 context|.25435|.562|58.5%|1.382|78.8% / 1.618|
|M14 timing|.24652|.556|49.0%|1.079|83.9% / 1.662|
|M15 revised budgets|.24914|.468|44.0%|.987|85.4% / 1.683|
|M16 current peers|.25377|.566|52.8%|1.151|76.7% / 1.560|
|M17 refined text|.28191|.564|58.2%|1.267|75.3% / 1.454|
|M18 combined|.36149|.587|60.8%|1.367|71.9% / 1.414|
|M19 emerging|.31125|.564|57.3%|1.289|65.8% / 1.280|
|M19 first only|.30730|.557|55.9%|1.265|64.7% / 1.262|
|Position diagnostic|.26619|.601|66.5%|1.497|75.5% / 1.508|

![First appearance performance](figures/4c_first.svg)

## What changed

**Research history.** The [dynamic bank](../docs/dynamic_peer_methodology.md) raised 12/24/36-month position coverage from 0/0/224 to 2,167/2,203/2,203 out of 2,235. Technology growth was estimable on only 615 rows. Position replaces the frozen percentiles in M17. Its Brier difference was −.01572 (paired 95% interval −.0225 to −.0087). The calendar interval also excluded zero. This supports staleness as one explanation for the earlier weakness. The score still trailed M5. Position selected 36 positives in 56 slots (64.3% pooled), and the lift gain over M10 was only .036 (−.461 to .560). Its annual stability is untested because the frozen plan limited diagnostics to fixed assessment. Refreshing M11 similarity and density alone gave M16 a Brier change of −.00058 (−.0018 to .0006) and lift change of −.231 (−.556 to .084). Coverage gains alone cannot justify adding every peer feature.

![Reference availability](figures/4c_coverage.svg)

**Text.** Fixed masking and training-derived frequency filters removed generic stopwords. Among leading refined latent terms were antenna, composite, imaging, RF, fiber and laser, alongside generic data and systems. The 25-component diagnostic reached .592 ROC and 1.351 lift versus M9 at .590 and 1.271, but Brier worsened to .2589. M17 retained mean within-month rank correlation .952 with M10. Its Brier difference was +.00037 (−.0006 to .0013), and lift fell .193 (−.527 to zero). This is qualitative interpretability evidence only. No independent relevance judgments establish semantic improvement. Removing the direct text vector from M18 yielded .3664 Brier and 1.354 lift. Peer similarity still used documents.

**Timing and funding.** The [validation and use rules](../docs/defense_funding_methodology.md) separate enactment information from retrospective proxies. M14 changed Brier by −.00025 (−.00084 to +.00030) versus M5 and showed no clear edge over ordinary fiscal timing. Within-month rank correlation with M5 was .990. National-only revised growth scored .2463 but lift stayed at 1.070. M15 lost .0029 Brier against that control. Component indicators alone scored .2500 versus .3060 with national and component growth. Two-year lag, CPI-adjusted, prior count, amount and recent variants scored .2683, .2491, .2473, .2469 and .2466. Historical exposures were unavailable on the primary cohort. Any changes there reflect fitted coefficients or missingness. Adding origin exposure to M18 reduced Brier .0063 but left .3552, far worse than M5. Do not infer fiscal causation.

![Funding comparisons](figures/4c_defense.svg)

**Calibration.** M5 predicted 50.1% on average and compressed the range (slope 2.29). M14 slope was 2.66. M10 had .207 ECE and .099 slope. M18 predicted 73.2% with .336 ECE and .094 slope. Removing timing reduced mean probability to 48.1%, Brier to .26484 and increased lift to 1.455. Adding timing raised Brier .09665 (calendar interval .04692 to .15508). This architecture is sensitive to shared period shifts. Its ranking is unusable as evidence of reliable probabilities. Specialists trained on 790 emerging and 617 first rows did not resolve this problem.

![Calibration by model](figures/4c_calibration.svg)

## Screening and stability

One-selection monitoring starts with 529 emerging companies and 608 observations, including 333 positives. Firms may accumulate evidence before selection. M5 selected approximately 70 distinct firms (13.2% coverage), with 84.6% pooled precision and 21.6% mean recall. M15 selected 70 with 61 hits, but uses revised data. M3 and M5 remain credible monitoring controls. Once-only lift denominators depend on earlier removals. The policy tables use full group coverage, so Position first-ever reach there is 56/529. Prior monthly M5 precision of 87.8% for emerging firms allowed repeats. It cannot be used to describe discovery at entry.

![One selection reach](figures/4c_reach.svg)

Delaying historical peers by 0/1/3/6 additional months produced M18 Brier .3615/.3381/.3332/.3388 and lift 1.367/1.466/1.412/1.141. NoPeers scored .3884. Excluding the most frequent 1% of training companies left 2,000 validation rows with M5/M14 Brier .2084/.2083. On 452 primary cases without prior recorded I, II or direct activity these were .2486/.2482. Dropping each validation FY left M14 narrowly ahead of M5, but M15 changed direction. These are evaluation deletions, not training jackknifes.

Fixed training spans January 2011–June 2014 (four FYs), validation January 2017–December 2018 (three FYs including partial boundaries). Expanding assessments in 2016/17/18 have 164/208/257 first appearances, three/four/five training FYs and two FYs each for scoring. M10 annual lift fell from 2.01 to 1.60 to .89 and M18 from 1.94 to 2.01 to .73. M14 Brier differences from M5 were +.00008, −.00163 and −.00323. These folds overlap fixed validation and cannot serve as independent confirmations.

We resampled 2,000 paired firm draws for primary losses and 2,000 circular three-month block draws for losses, precision and lift. Intervals condition on fitted scores. They exclude training uncertainty, model selection, retrospective revisions and future regimes. There are at most three distinct fixed validation fiscal periods, with serial dependence and overlapping outcome windows. Even block intervals can understate uncertainty. No adjustment makes this reused validation set a final test.

## Cost and handoff

The index and numeric metadata take 2.44 MB. Source loading, hashing and feature generation took 3.53, 5.60 and 36.11 seconds respectively, including integrity checks in loading. Peak bank process memory was 3,493 MiB. The 46 models used 29.14 seconds fitting, 112.16 seconds summed experiment time and 97.55 CPU seconds including shared preparation and benchmarking. The observed span from source checkpoint through analysis was about 232 seconds including overlap and idle gaps. Independent replay took another 13.37 seconds. Raw M18 median latency was 4.19 ms versus .215 ms with prepared inputs. Full [benchmark notes](../docs/model_benchmarking_protocol.md) describe scope. The existing machine supports monthly research workloads. Measure memory on any proposed free runner first.

![Performance and cost](figures/4c_cost.svg)

**Recommendation.** Keep M5 as the probability and monitoring reference. M3 is the economical fallback (16 inputs, prior measured 14 ms fit, 2.67 KiB). Keep M10 as ranking reference and Position as a challenger. Neither first appearance nor monitoring has a decisive new winner. Proceed only after review with a small nonlinear comparison of history, structure and dynamic position. Add text as a controlled comparison, test calibration on disjoint mature historical folds and keep national timing optional. Require dated release evidence before operational use. Exclude Track B, keep the final test sealed and avoid deployment.

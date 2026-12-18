# Phase 5B.2 | Historical expansion

**Keep the seven-year framework canonical.** Earlier records support four additional annual assessments, but a three-year lookback changes who qualifies as emerging. Retain the expansion for sensitivity research only.

[Development tables](phase_5b2_tables.md) | [Coverage and methods](../docs/historical_coverage_methodology.md) | [Lookback comparison](../docs/lookback_comparability.md) | [Calibration design](../docs/calibration_readiness_5b2.md)

## Historical evidence

The target remains any publicly recorded standard DoD SBIR Phase II award within 24 months after the company's Phase I month. Direct awards do not qualify. Training requires a further six months for reporting. The earliest three years, 2004-06, supply prior history only.

|Experimental origins|Company-months|Distinct companies|Positive outcomes|
|---|---:|---:|---:|
|2007-10|5,593|1,680|4,621|
|2011-18|8,829|2,621|6,713|
|Combined|14,422|3,231|11,334|

Only 610 firms occur exclusively in the early period. Recurring recipients contribute multiple observations. The additional 2012-15 assessments contribute 642 first appearances with 305 hits. All seven years together yield 1,285 first appearances and 608 hits.

![Annual historical coverage](figures/5b2_coverage.svg)

Of 14,201 early Phase I rows, 2,573 lack usable UEIs. The fraction falls from 564/2,079 in 2004 to 223/2,063 in 2010. Retrospective identifiers may favor surviving firms. Changes in solicitation mix, date completeness and reporting can mimic predictive relationships. Historical publication dates remain unverified. Non-events depend on assumed reporting completeness.

## What a shorter history changes

All 8,804 canonical eligible 2011-18 observations matched with identical outcomes. The reconstruction adds 25 modern rows outside this paired comparison. The canonical engine requires seven years of coverage and uses cumulative history for some measures. The rolling 84-month experiment is a separate comparator.

Among 2,969 short-history emerging observations, 858 at 557 firms were established canonically (28.9%). Even using rolling 84 months, 711 disagree (23.9%). A gap in recent activity cannot establish that a recipient is new. The experimental first-appearance clock also starts in 2007, before outcome exclusions.

![Lookback sensitivity](figures/5b2_lookback.svg)

## Annual development results

The following means give each assessment year equal weight. Discovery covers first emerging appearances. Monitoring includes returning emerging companies. Monitoring selections here are limited to one per firm per year. Annual resets make a twelve-month cooldown equivalent within each panel. Continuous multiyear behavior remains untested.

|Model|Discovery Brier|Worst Brier|Discovery lift|Years below 1x|Monitoring precision|Monitoring lift|Lowest monitoring lift|
|---|---:|---:|---:|---:|---:|---:|---:|
|M1 frequency|.2573|.2703|1.000|0|57.5%|1.008|.992|
|M3 Ridge|.2596|.2780|1.051|1|78.4%|1.422|1.164|
|M5 Elastic Net|.2588|.2759|1.060|1|80.6%|1.467|1.273|
|M20 Random Forest|.2374|.2666|1.306|2|80.3%|1.475|1.133|
|M22 Histogram Gradient Boosting|.2559|.3414|1.430|1|80.6%|1.470|1.076|

![Annual performance](figures/5b2_annual.svg)

M20 had the lowest mean and worst-year discovery Brier. M22 led average discovery lift but reached .3414 Brier in 2013. M5 had the strongest worst-year monitoring lift. The preferred model depends on whether the task prioritizes probability accuracy or reliable screening.

## Did earlier training help?

Holding the three-year definition fixed in 2016-18, adding pre-2011 training changed mean discovery Brier from .23656 to .23300 for M20 and .23964 to .23036 for M22. Lift rose from 1.223 to 1.335 and 1.283 to 1.527 respectively. Only three common assessment years support this comparison.

Among 262 short-history discoveries in 2018, M20 lift rose from .477 to .592 and M22 from .543 to .828. Paired 95% month-block intervals for the changes were [-.167, .466] and [.043, .535]. Firm-cluster intervals for Brier differences were [-.00921, .00216] and [-.01540, .00461]. Overlapping outcomes and long shocks limit inference. These intervals condition on the fitted models.

On the original 257-company 2018 discovery cohort, comparing canonical to extended changes both training and history. M20 lift moved from .527 to .642, M22 from .573 to .898 and M5 from 1.091 to 1.087. The nonlinear deterioration persisted.

## Calibration readiness and cost

A frozen January 2007-June 2009 fit leaves 487 first appearances for 2012-14 calibration and 385 for July 2017-December 2018 evaluation after maturity gaps. These development years have already informed research. Consider intercept-only and conditional Platt experiments for the experimental population only. Defer beta and isotonic. Calibration cannot repair ranking failures. No calibrator was fitted. Origins end in December 2018 and outcome evidence stops by June 2021, before the sealed period.

Construction took about 56 seconds including peer features. The 65 fits totaled 32.34 seconds within 47.70 seconds including prediction and checks. Annual evaluation took 66.70 seconds. Construction peaked at 561.39 MiB and local artifacts occupied approximately 90.72 MB. Median 2018 extended single-row prediction times were 0.0036 ms (M1), 4.63 ms (M3), 4.98 ms (M5), 20.72 ms (M20) and 0.975 ms (M22). The full suite passed all 187 tests.

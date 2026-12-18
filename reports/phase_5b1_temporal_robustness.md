# Phase 5B.1 | Why did screening weaken in 2018?

**Partially explained.** Award size, component mix and program structure changed. Most prediction error growth remained within broad components. Earlier relationships failed to transfer, including when the estimator was held fixed. No tested training strategy credibly repaired nonlinear discovery. Preserve expanding history, retain simple controls and defer independent probability calibration claims.

This study uses development data only. Its outcome is any publicly recorded standard DoD SBIR Phase II at the same company within 24 months. A six-month reporting allowance applies. The July 2021 through March 2023 test was excluded. No calibration or deployment occurred. See the [full tables](phase_5b1_tables.md), [methods](../docs/distribution_shift_methodology.md) and [frozen plan](../configs/phase5b1.md).

## Verified deterioration

The fixed pool has 465 first eligible emerging companies, 219 positives and 56 rounded monthly slots. Annual expanding assessments have 164, 208 and 257 first appearances and 24, 25 and 31 slots. The last two cohorts are also the fixed validation rows. Do not count them twice.

|Monthly lift|2016|2017|2018|Frozen fit on 2018|
|---|---:|---:|---:|---:|
|M3 ridge|1.051|1.043|1.091|1.098|
|M5 Elastic Net|1.172|.999|1.091|1.098|
|M10 structured research|2.011|1.601|.887|1.320|
|Dynamic Position|Unavailable|Unavailable|Unavailable|.986|
|M20 Random Forest|1.825|1.625|.527|.472|
|M22 histogram boosting|1.461|1.704|.573|.920|
|M25 additive|1.555|2.007|.630|.869|

Historical M18 lifts also reconcile to 1.944, 2.007 and .728. Dynamic Position uses only the earlier fixed fit, falling from 2.007 in 2017. The fixed M10 comparison suggests refitting contributed to deterioration for that model. Freezing M20 did not rescue it. Removing any one 2018 month leaves expanding M20 at .416 to .575 and M22 at .466 to .625. Sparse monthly decisions create substantial uncertainty, but a single month cannot account for the entire pattern.

![First appearance lift](figures/5b1_lift.svg)
![Annual Brier](figures/5b1_annual.svg)

## Observed changes

First-appearance prevalence rose from 43.9% to 45.2% to 48.6%. Whole-firm bootstrap limits were 37.2–51.8%, 38.0–51.9% and 42.4–54.5%. Shared program shocks could widen uncertainty. Prior history was scarce. DUNS absence fell from 3.0% to 1.2%. Selected origins show no missing UEI, which says little about excluded firms or when identifiers were entered. The generic or unavailable description proxy stayed near 2%. Fixed-vocabulary coverage stayed near 64%. Annual public release logs are unavailable, so reporting or retrospective identity changes cannot be ruled out.

|2017 to 2018 first appearances|PSI|KS|Wasserstein|Reference SD units|
|---|---:|---:|---:|---:|
|Nominal median origin amount|.899|.432|$35,672|1.118|
|FY2018 dollars|2.291|.540|$39,200|1.201|
|Contract duration|.979|.326|67 days|.439|
|24-month reference count|1.369|.474|112.4 rows|.577|
|24-month award percentile|.523|.306|.191|.589|
|Abstract length|.333|.184|29.3 words|.318|

Median origin amount fell from $149,505 to $122,438. Five-bin nominal PSI falls to .613, illustrating sensitivity to bins and mass near award caps. Reference counts changed persistently as the bank grew. Their PSI exceeded .78 in each train-to-annual comparison. Recency KS .750 is unreliable as a cohort description because only eight and three observations had usable recency. Nominal award KS remained .603 among positives and .311 among assumed negatives. The stable class-conditional distributions required by strict label shift are doubtful.

Jensen-Shannon divergence in natural units reached .693 for exact topic sets and .605 for solicitation sets, compared with .061 for components and .027 for the stable semantic proxy. Administrative turnover can dominate topic codes. The small semantic divergence does not prove technological stability.

![Numeric shifts](figures/5b1_shift.svg)
![Feature drift](figures/5b1_heat.svg)

Grouped adversarial validation distinguished 2017 from 2018 with combined ROC area .756 for the constrained forest and .656 for ridge. Balanced accuracies were .678 and .588. Awards alone reached .754 and .731. Forest history alone was .495, component .669 and text .627. Permuting the award block lowered combined forest AUC by about .13. Explicit calendar alone gave 1.000 as expected. Fixed training versus validation reached .808 for the combined forest. This supports covariate shift. No domain classifier supplied a funding feature.

![Domain classification](figures/5b1_domain.svg)

## Air Force special topic

The [official SBIR award record](https://www.sbir.gov/awards/179638) names AF183-005 “Open Call for Innovative Defense-Related Dual-Purpose Technologies/Solutions with a Clear Air Force Stakeholder Need.” The [archived topic text](https://govtribe.com/file/government-file/af183005-af183-005-dot-pdf) describes an Air Force special topic with AFWERX, commercial adaptation across areas outside narrower calls, a three-month Phase I capped at $75,000 and possible 15-month Phase II up to $750,000. The [Air Force account of process changes](https://www.travis.af.mil/Portals/30/documents/Tailwind%20Archive/150.%20Tailwind%2031%20Jan%202020.pdf?ver=2020-01-31-112015-707#page=10) describes reduced submission burden and faster contracting in the broader initiative. The full 18.3 special instructions and amendments would be needed to verify topic-specific application formats or eligibility changes. No evidence here establishes changed legal eligibility.

Through December 2018, 82 recorded Phase I rows had 82 company names and 80 distinct nonempty UEIs. There were 80 eligible firms and 60 first emerging appearances associated with the topic. The latter arrived in a single month. Company-month medians can include additional awards.

|2018 primary group|N|Event rate|Median award|Median days|Median words|M20 mean|M20 picks|
|---|---:|---:|---:|---:|---:|---:|---:|
|AF183-005|60|55.0%|$63,225|80|169|36.8%|0|
|Other Air Force|54|46.3%|$60,893|365|186|44.2%|7|
|Other DoD|143|46.9%|$124,969|212|178|44.6%|24|

Earlier Air Force medians were about $150,000 and 273 days. Other Air Force amounts also fell. The unusual duration and concentration are clearer distinctions than amount alone. Median similarity was .299 versus .314 for other Air Force. The 60 origins included three exact topic codes across all simultaneous awards. M22 predicted 25.6% on average and selected none. Of these companies, 33 recorded later events. M20 also missed all seven picks among other Air Force firms.

Reranking after removing the topic raised M10 to 1.009, M20 to .568 and M22 to .614. Removing all solicitation sets accounting for at least one fifth of the annual population left 82 firms and M20 lift .438. This aggressive stress changes the evaluated population. Neither exclusion informs operational eligibility.

![Population mix](figures/5b1_mix.svg)

## Composition versus within-group deterioration

Air Force representation rose from 40/208 to 114/257. Applying 2017 broad-component shares to 2018 losses required weight ratios .434 to 2.150. All four groups were represented.

|Model|2017 Brier|2018 Brier|2018 standardized|Mix change|Within change|
|---|---:|---:|---:|---:|---:|
|M5|.26078|.25241|.25347|−.00107|−.00731|
|M10|.26506|.29373|.28536|+.00837|+.02030|
|M20|.22150|.26503|.25850|+.00653|+.03700|
|M22|.22052|.27993|.26123|+.01869|+.04071|

The mix term represents about 15% of M20 and 31% of M22 deterioration. These fractions are descriptive and specific to the reference composition. M20 ROC area fell from .747 to .466 and its diagnostic slope from 2.861 to −.367. M22 fell from .762 to .480 and 2.650 to −.151. In 2018 M20 and M22 averaged 42.7% and 39.9% against 48.6% observed. Ranking and probability reliability both weakened. This is consistent with changing predictor utility, but unobserved mix, support gaps, refitting, shared shocks and measurement changes prevent identifying concept drift independently.

![Observed and predicted](figures/5b1_rates.svg)

## Training decision

The [strategy registry](../docs/temporal_training_strategies.md) describes 104 new fits and 16 reused comparisons, including the supplementary equal-row control. Average annual results give each year equal weight.

|Strategy|Mean Brier|Mean lift|Worst lift|
|---|---:|---:|---:|
|M5 expanding firm|.25565|1.088|.999|
|M5 expanding row|.24770|1.093|1.033|
|M5 24-month half-life|.24793|1.093|1.033|
|M5 balanced decay|.25392|1.078|1.033|
|M20 expanding|.23260|1.326|.527|
|M20 rolling 24|.2365|1.133|.472|
|M20 component balance|.23256|1.381|.539|
|M22 expanding|.23902|1.246|.573|
|M22 component balance|.23729|1.310|.740|
|M22 60-month half-life|.23665|1.352|.514|

Rolling 24 months worsened average Brier for all four families. Only two folds support 36 months, one supports 48 and none supports 60. M20 rolling 36 yielded .2228 and .2670 versus .2215 and .2650 expanding. M22 rolling 36 yielded .2195 and .2743, yet 2018 lift remained .553. No defensible rolling winner emerged.

Expanding company-balanced ESS was 1,846, 2,261 and 2,544. Rolling 24 reduced it to 1,464, 1,290 and 1,223. Pure 24-month decay yielded 2,882, 3,578 and 3,982 while balanced decay yielded 1,721, 1,954 and 2,086. The apparent benefit for M5 disappears against equal rows without decay. M3 equal-row mean Brier was .24714. Neither decay nor a particular half-life warrants promotion.

M22 component balancing improved 2018 Brier by .00437. Its paired difference interval was −.0078 to −.0008 by firm but −.00939 to +.00430 by calendar. Lift rose .167 with limits zero to .500 and remained below one. M20 component balancing changed Brier by −.0001 (−.0017 to +.0014). Neither is a reliable repair.

![Rolling comparison](figures/5b1_rolling.svg)
![Effective observations](figures/5b1_ess.svg)

In annual one-selection monitoring, M22 expanding monthly precision fell from about 94% in 2017 to 77% in 2018, with lift 1.46 in 2018. M5 held about 90% and 1.79 in 2018. Keep M5 as a monitoring control. Do not transfer these figures to first contact. Monitoring pools change as firms accumulate information.

## Earlier records and readiness

The 2004–10 award-year audit found 14,201 Phase I rows, 14,095 reliable dates, 11,628 nonempty UEIs, 13,995 DUNS and 14,201 nonempty abstracts. Topic and branch were populated in 14,172 and 14,185. The early-only identity policy rejected 2,253 for ID policy and 206 unresolved. Current identifiers may reflect backfill. Calendar-start aggregation after date and identity checks produced 8,921 candidate company-months at 2,091 firms. These counts precede outcome and seven-year history requirements. They are not net-new unique companies or verified eligible rows. Median nominal awards stayed near $100,000. Caps, reporting and component structure may differ.

With the existing seven-year history rule and 2004 start, zero extra full years qualify. A separate three-year lookback sensitivity could start in 2007 with up to 5,409 candidate rows at 1,658 firms through 2010. With two years of training through December 2008 and 30 months to maturity, January 2012 is the first possible full assessment year. This could add 2012–15 as four overlapping annual assessments, not four independent regimes. At most two year-long blocks in that span can have nonoverlapping 24-month event windows. Rebuild as-of identity maps, audit early follow-on capture and revision flags, compare the same short lookback on modern origins and redefine earliest appearance only inside a separate sensitivity namespace. No early rows were admitted.

By October 2018, only 18 cached first appearances had matured, three positive. December offers 44 with 15 positives but only six later evaluation cases. [Calibration readiness](../docs/calibration_readiness.md) recommends deferring an independent performance claim. No recalibration can substitute for ranking stability.

![Maturity frontier](figures/5b1_timeline.svg)

## Cost and decision

Measured stages totaled 120.87 wall seconds and 110.63 CPU seconds with peak working set 680.66 MiB and about 7.90 MB of local JSON. Domain classification used 46.06 seconds, profile distances 3.73, rolling fits 7.39, pure recency 20.37 and balanced recency 5.82. Costs support local CPU research.

Retain expanding history. Carry M3 and M5 row controls alongside company-balanced references, M20 as a probability challenger, M22 for monitoring sensitivity, and M10 and Position for discovery comparison. No new training strategy meets the joint stability criteria. Review temporal cohort construction and isolated early coverage before authorizing any Phase 5B.2 calibration experiment.

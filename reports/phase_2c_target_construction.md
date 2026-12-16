# Phase 2C | Company-level target construction

**GO for retrospective exploratory feature engineering. NO-GO for genuine prospective forecasting today.** The company-level question is measurable under explicit historical assumptions. We have one observed release and no mature prospective cohort. No predictive features have been approved for deployment, and no model has been fitted.

## What the proxy measures

Given one or more eligible Phase I performance starts in a company-month, estimate the probability of at least one recorded standard Defense SBIR Phase II start after month-end through the end of month 24. All components qualify. Phase II can support a different project. See the [formal definition and event rules](../docs/company_outcome_methodology.md).

The original [SBA CSV](https://www.sbir.gov/awards) retrieved December 16, 2026 has SHA-256 6d764c4c0193ca9a557de600571695f8290a771bad8582db1e838827d642161a. [SBA's dictionary](https://www.sbir.gov/data-resources/data-dictionary) defines the proxy as the first day of contract performance. The database is revised and the bulk download refreshes monthly. No public release chronology can be reconstructed from this single file. The ledger captures 167,085 uniquely keyed source rows and 52,699 with missing or nonunique keys. The latter are not necessarily unusable retrospectively.

## Main result and concentration

From 61,871 Phase I rows, the primary rules yield 26,989 monthly origins. January 2011 through March 2023 contributes 14,772 mature company-months. After reserving 52 unknown outcomes, **14,720 observations across 4,656 proposed entities** remain. There are 10,300 observed positives and 4,420 assumed-coverage negatives. Without that coverage assumption, 4,472 mature observations would be unknown and no negative class would remain. All 14,720 have production permission disabled.

|Prior history|Usable company-months|Firms|Positive|Negative|Recorded rate|Median days if positive|
|---|---:|---:|---:|---:|---:|---:|
|Emerging|4,608|3,465|2,167|2,441|47.03%|348|
|Established|9,981|1,737|8,064|1,917|80.79%|162|
|Unknown|131|98|69|62|52.67%|412|

The overall company-month rate is 69.97%. Giving each company equal weight yields 46.43%. This difference matters more to investment screening than small buffer changes. Companies contribute a median of one usable month, a 90th percentile of six and a maximum of 102. The top 1% supply 17.11% of usable observations. Inverse squared firm-share concentration is 876.8 equivalent equally represented firms. It is not a statistical independence guarantee.

The windows contain 46,006 event attributions to 9,694 distinct II records. Of those records, 6,574 appear in multiple windows. Among 6,342 distinct first events, 2,375 are first for multiple origins, up to ten. Use company-clustered uncertainty and compare nonoverlapping windows, whose observed prevalence is 53.53%. Do not count repeated events as independent evidence.

## Horizon comparison

Across the same 13,825 mature origins at 4,428 firms, the outcome can be uncertain at one horizon and known at another. The last column additionally restricts to 13,743 origins resolved at all five horizons.

|Months|Positive|Negative|Unknown|Rate %|Days P25 / P50 / P75|Fixed resolved rate %|
|---|---:|---:|---:|---:|---:|---:|
|12|6,842|6,936|47|49.66|45 / 116 / 231|49.79|
|18|8,843|4,941|41|64.15|62 / 172 / 354|64.19|
|24|9,684|4,099|42|70.26|70 / 208 / 397|70.26|
|30|10,125|3,658|42|73.46|74 / 226 / 421|73.43|
|36|10,393|3,386|46|75.43|76 / 235 / 440|75.36|

Use 24 months as a practical compromise and retain 36 for sensitivity. On the fixed resolved panel the extra year adds 701 positive observations. These are company-level increments. The earlier project transition timing does not determine this choice.

All 17,870 post-2010 candidate months at 5,605 firms, including incomplete windows:

|Months|Positive incl. partial|Negative|Unknown|Censored|Excluded|Mature|Mature firms|Mature rate %|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|12|8,329|8,159|64|1,231|87|15,991|5,044|48.77|
|18|10,707|5,636|58|1,382|87|15,467|4,865|63.42|
|24|11,675|4,420|52|1,636|87|14,772|4,665|69.97|
|30|12,159|3,774|44|1,806|87|14,284|4,510|73.5|
|36|12,440|3,386|46|1,911|87|13,825|4,428|75.43|

Each horizon excludes 87 post-cap origins. Incomplete windows with observed hits appear positive for tracing only. Computing prevalence from those hits while excluding censored observations would bias it upward. The local summary includes common-window counts and distributions for every horizon by year, originating component and experience. See [annual, component and cohort tables](../docs/modeling_population.md).

## Funding and timing

Among the 10,300 positive origins the interval from cutoff to earliest accepted event has quartiles 72, 213 and 397 days, with 90th percentile 531 days. Reported first awards have quartiles $749,551, $986,877 and $1,347,784.85. The median window total is $2,049,965.71 and the 90th percentile is $11,949,959.07. There are 6,201 positive windows with multiple accepted awards, 185 same-day first ties and 590 with additional unresolved event evidence. Treat the latter as incomplete for amount and time research even though a positive hit exists.

None of the 9,694 distinct accepted events in these windows had a zero amount. The largest first amount was $55.8 million on Air Force FA8650-19-9-9331, followed among distinct events by $34.9 million on FA8649-19-9-9028. Retain the tail and audit financial scope before amount modeling. SBA award dollars are nominal reported values. They do not establish original obligations, ceiling, payment, revisions or revenue.

## Coverage and other data

The full Defense standard II file has 125 starts in September 2025, then 13, five and one over the next three months. Use September 30 as a provisional boundary with six months held back. It is not guaranteed complete. Buffer scenarios from zero to twelve months yield 69.60–70.30% on changing samples. Dual ID and broader ID policies give 70.27% and 68.70%. Delaying origin and information by six months yields 68.97%. Sensitivity to these choices cannot bound errors from unobserved awards or backfilled identifiers.

[USAspending's archive](https://www.usaspending.gov/download_center/award_data_archive) and [transaction guide](https://www.usaspending.gov/data/Federal-Spending-Guide.pdf) offer a later audit path. Compare normalized contract IDs, original action dates, recipients and subsequent transaction obligations. Distinguish original actions from modifications. Transactions do not automatically establish SBIR phase, public visibility at signing or project linkage. Procurement systems share lineage. The [SBA export](https://www.sbir.gov/awards) remains the source of the defined recorded event. No authoritative sequence of historical SBA release vintages was verified. No manual download is required for this phase.

## Next decision

Proceed to bounded feature engineering only after approval. Begin with cohort, past-only counts and recency, component mix and seasonality under lag scenarios. Compare a pooled model with cohort interactions against simple history baselines before considering separate models. Established history is concentrated in fewer firms and unknown history is small. Before fitting, audit high-impact events, historical identity availability, leakage tests, coverage assumptions and overlapping windows. Keep the [evaluation design](../docs/temporal_evaluation_design.md) locked. See [prospective product requirements](../docs/prediction_product_definition.md) and [data dictionary](../docs/company_level_data_dictionary.md).

Two saved builds produced identical seven Parquet hashes. The measured local build took 16.44 seconds and 871.5 MiB peak working set. Tables total 3,186,312 bytes. No new dependencies, workflows, frontend, deployment or paid services.

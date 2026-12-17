# Phase 3B.1 | Economic conditions and real funding

**Conditional GO for retrospective comparisons only.** The 6,316 development rows represent 66 national monthly observations in two blocks, January 2011 to June 2014 and January 2017 to December 2018. Serial dependence further limits independent information. No models were trained or final test outcomes consulted.

## Release and alignment

[Two supplied exports](../docs/economic_data_provenance.md) passed validation, including preservation of one blank CPI value. Confirmed 3A artifact checksums and retained all 26,989 distinct company-month keys across each of five configurations, with 14,720 eligible research rows in the original frame. Development selection used eligibility and train/validation partitions only. No 3A rebuild. The [method](../docs/macroeconomic_methodology.md) distinguishes release evidence from assumptions.

## Results

F7A adds 12 inflation measures, F7B 17 financing measures, F7C two real-rate proxies and F7D ten real-dollar features. This gives 41 candidates and 130 including the 89 existing fields. See [definitions](../docs/feature_dictionary.md). Start with the following five in small blocks before combining them.

|Variable|Development month min to max|Interpretation|
|---|---:|---|
|inflation_yoy|0.964 to 3.868%|Price pressure|
|inflation_delta_6|-1.690 to 2.425 pp|Inflation momentum|
|inflation_sd_12|0.219 to 1.084 pp|Inflation variability|
|rate_month|0.066 to 2.198%|Financing level|
|rate_delta_6|-0.100 to 0.543 pp|Financing movement|

No missing national inputs in either development scenario. Primary real means and medians each lack 1,024 observations with no awards. The slower CPI schedule makes 1,422 primary cumulative totals unavailable. It changes annual inflation in all 6,316 rows. Seven versus fourteen days changes the latest rate in 3,218 rows but leaves completed monthly rates unchanged. Additional company delays of 1, 3 and 6 months change cumulative real dollars in 1,422, 2,519 and 3,293 rows respectively.

Development quality tables include mean, sample SD, minimum, lower-rank percentiles, maximum, missingness, distinct counts and observed dominance. No exact duplicate or 99%-dominant features in the primary comparison. Absolute Pearson correlation >= 0.95 flags 54 pairs across national features and calendar controls at month level and 108 in the expanded company comparison including nominal funding. Real-rate versions correlate at 0.999932 by month. Real and nominal cumulative dollars correlate at 0.999496 by company observation. Compare substitutes on common rows. The arithmetic real rate is a linear combination of aligned components. Calendar trend and seasonal controls cannot by themselves isolate economic effects.

## Verification and performance

95 tests passed, including the 85 prior tests. Changing all post-March 2023 values left 66 development months unchanged under both schedules. Synthetic perturbations also changed future and earlier unreleased observations at two cutoffs under both schedules. Passing these tests does not verify historical vintages.

Local Windows Python 3.12 run in seconds — ingestion 0.19, monthly aggregation including upstream verification 0.47, join 0.50, award indexing 3.56, event adjustment across five panels 14.36. Generation 19.09 seconds or 1,414 distinct origins per second, 19.84 including diagnostics through manifest preparation. Peak process working set 216.95 MiB. Twelve Parquet files plus manifest occupied 8,355,215 bytes. Adding the earlier 26.28-second 3A benchmark gives a planning estimate of 45.37 seconds for generation, not a measured combined run or inference benchmark. Cache event month indices and invalidate affected firms when source revisions arrive before considering incremental processing.

## Next decision

Use the [registered comparisons](../docs/feature_experiment_registry.md), report month-weighted and company-weighted uncertainty and preserve dates across variants. Require actual vintage evidence before operational use. No further inputs required for retrospective experiments.

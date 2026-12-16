# Phase 3A | Company-level mathematical features

**Conditional GO for external data integration research.** The pipeline can generate histories without outcome labels. A single revised SBA snapshot cannot establish what was publicly knowable at each month-end. No feature is approved for operational use. No model, external predictor, deployment or schedule was introduced.

## Population and provenance

The [2C release](phase_2c_target_construction.md) at ee95664 passed source, schema, key, split and outcome checks for seven tables and 134,945 horizon rows. Its 14,720 eligible company-months cover 4,656 proposed companies, with 10,300 observed positives and 4,420 assumed negatives. Emerging, established and unknown counts are 4,608, 9,981 and 131. The 69.97% event rate falls to 46.43% under equal company weights. These are integrity totals only.

Build all 26,989 origins independently of eligibility, then restrict diagnostics to 4,081 training and 2,235 validation rows. Exclude 6,609 purged and 1,795 final test rows. Use no target-driven selection. The source index flagged 22,539 rows without screened UEIs, 17,346 date exclusions, 99 uncertain II rows and 108 repeats across the historical source. These are index counters, not additional exclusions from the eligible population.

## Feature choices

The [dictionary](../docs/feature_dictionary.md) and [methodology](../docs/feature_methodology.md) define 89 features across F0-F4. Start with the following 16 for interpretability, avoiding revised dollars and highly correlated variants.

* Season and experience — month_sin, month_cos, trend_month, prior_ii, trigger_n
* Volume and mix — ii_n, direct_n, n_12, ii_share
* Timing and momentum — last_i_days, last_ii_days, delta_n, delta_ii
* Component breadth and dependence — branch_n, origin_share, count_hhi

The baseline still depends on timely triggers and historical identity quality. Remove trigger-dependent measures in a separate sensitivity comparison. Test monetary, decay and variability additions through the [registry](../docs/feature_experiment_registry.md).

Among 25,815 indexed standard events through each development company's latest zero-delay cutoff, 9,595 distinct topic codes appeared, 3,528 in only one calendar year. No blank codes appeared in that subset. Completeness cannot establish comparable categories. Defer F5 including entropy until a dated taxonomy exists.

## Development diagnostics

At zero delay, 37 features had missing values. II amount SD had 2,090 missing, IQR and CV each 1,807 and origin_new 1,608. Time since I and II was unavailable for 1,050 and 1,501 rows respectively. Prior II was unknown for 103. Historical n was zero for 1,024, with quartiles 2, 13 and 41 and maximum 1,020. Only 129 rows showed direct II history. Sine and cosine can have floating point residuals at theoretical zeros.

Median n was 0 for emerging and 23 for established recipients. Training and validation medians were both 13 but P99 rose from 351 to 501. Investigate heavy tails within folds. Local quality profiles give type, counts, literal zeros, distinct values, observed dominance and lower order statistics at 0/1/25/50/75/99/100 percent by year, partition, cohort and delay.

No nonfinite observed values, constant columns or columns with at least 99% observed mass at one value appeared across scenarios. Zero-delay exact duplicate columns numbered zero. Pairwise complete Pearson screening flagged 312 pairs at absolute r >= 0.95, none within the compact baseline. annual_n equals n_60 divided by five. Decayed dollars at 24 and 36 months correlate around 0.999. Total dollars also equal the sum of phase amounts. Pairwise checks cannot rule out higher-order dependencies. Keep alternatives for ablation, check design rank within training folds and avoid fitting all redundant features together.

## History delay sensitivity

|Extra months|Emerging|Established|Unknown|Cohort changed vs 0|Count changed vs 0|Mean n|
|---:|---:|---:|---:|---:|---:|---:|
|0|1,398|4,815|103|0|0|45.58|
|1|1,370|4,805|141|47|1,422|45.15|
|3|1,360|4,770|186|126|2,519|44.37|
|6|1,331|4,723|262|239|3,293|43.24|

All scenarios exclude the entire trigger month from history. At six months 52.1% of counts change. Keep delays separate. These estimates hold the trigger fixed and cannot measure actual reporting lag.

## Verification and cost

85 tests passed including 22 new feature tests. Removing post-cutoff activity for every hundredth development origin across four scenarios left all 256 comparisons unchanged. Synthetic tests also added future dollar changes, II activity, repeated contracts and later identifier links. These checks protect event-time computation conditional on fixed origins. They cannot detect revisions to earlier rows or selection induced by a retrospective firm map.

Windows 11, Intel Core Ultra 7 258V, eight visible CPUs, Python 3.12.10. One local run took 26.28 seconds wall, 24.61 CPU seconds and 297.49 MiB peak process working set for 107,956 scenario rows, about 4,108 per second. Source and trigger indexing took 4.00 seconds. Scenario times were 5.68, 5.57, 5.41 and 5.55 seconds. F0 through F4 timed sections used 0.89, 4.30, 7.48, 2.61 and 2.26 seconds, excluding shared work and I/O. Diagnostics added 8.57 seconds. Four compressed matrices occupy 29,594,031 bytes. The full local output directory occupied 30,334,994 bytes.

Sorted firm histories and binary search avoid all-company comparisons. F2 repeatedly weights historical events. If future scale warrants, multiply cached sums by the decay factor since the last cutoff and add newly visible events weighted at current age. Rebuild affected histories on corrections or identity changes. At current scale full recomputation is practical. Throughput describes feature generation only.

## Decision

Preserve a release ledger, audit original trigger availability and compare cohort-specific results before prospective use. Follow the [two-file checklist](../docs/phase_3b_download_checklist.md) only after approval. External inputs need documented release dates and revision handling. Shared macro observations reduce the effective time sample. Evaluate incremental information against seasonality and trend on identical temporal folds.

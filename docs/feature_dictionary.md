# Research feature dictionary | 3a.1

All 89 fields are nullable float64, permitted for retrospective research only. The [allowlist](../configs/research_allowlist.json) enumerates names in storage order. Each row inherits these source, risk and missingness rules and the [methodology](feature_methodology.md).

* T is Phase I origin month-end from Proposal Award Date. C is the end of the previous month minus the scenario delay. Calendar features use T. Trigger fields use only the assumed current Phase I feed at T. This includes the set B of distinct nonblank triggering Branch values.
* H is dated standard Defense SBIR I and II history from January 2004 through C for the screened UEI. Program, Agency, Phase, Contract, Award Title, Award Year, Proposal Award Date, UEI and Duns control inclusion and identity. Counts measure observed activity. Every history feature risks backfilled dates, identifiers and missed awards. The retrospective selection of origins affects all fields.
* USD adds Award Amount in nominal reported dollars, subject to later revisions. Branch fields risk missing or renamed components. Trigger-dependent measures risk unavailable current reports. Calendar features are mechanically knowable given T.
* Empty observed sums and counts are zero except where specified. Unsupported windows, nonpositive denominators, absent required dates and undefined statistics are null. Conflicting identity or pre-2004 cutoff makes F1-F4 and prior_ii null. Zero history does not establish a company's actual inactivity.

## F0 | Calendar and experience (7)

|Names|Calculation and meaning|
|---|---|
|month_sin, month_cos|Sine and cosine of 2 pi times calendar month / 12. Paired seasonal coordinates.|
|trend_month|12 times (year minus 2004) plus month minus one. Secular drift.|
|fiscal_q, fiscal_remaining|US federal quarter starting October and (9 minus month) modulo 12 months to September. Calendar timing only.|
|trigger_n|Number of eligible Phase I awards for this firm in T's month. Current activity, excluded from H.|
|prior_ii|1 for any standard II in H, 0 for adequately covered emerging history, null for unknown. See uncertainty rules.|

## F1 | Scale and mix (26)

|Names|Calculation and meaning|
|---|---|
|i_n, ii_n, n|Phase I, standard II and combined counts in H.|
|direct_n|Separately dated direct-to-II count over the same interval, outside H.|
|usd, i_usd, ii_usd|Sum across H and respective phase subsets.|
|mean_usd, median_usd, min_usd, max_usd|Arithmetic mean, median and range endpoints of individual amounts in H. Null if empty.|
|ii_share, ii_usd_share|II count / n and II dollars / usd. Historical mix, with no predecessor inference.|
|active_fy, active_months, active_quarters|Distinct occupied October-based fiscal years, calendar year-months and year-quarters in H.|
|n_W, usd_W|Count and sum for W = 6, 12, 24, 36, 60 complete months ending C. Measures recent volume.|

## F2 | Timing and momentum (37)

|Names|Calculation and meaning|
|---|---|
|tenure_days|Last minus first date in H. Null if empty, zero for one event. Observed span only.|
|gap_mean, gap_median, gap_sd, gap_max|Mean, median, sample SD and maximum of successive sorted date differences in days. Same-day gaps are zero. Require one gap, two for SD.|
|last_i_days, last_ii_days, last_any_days|T minus latest observed I, II or combined date in days.|
|first_ii_days, first_any_days|T minus earliest II or combined date in days.|
|decay_n_L, decay_i_L, decay_ii_L, decay_usd_L|For L = 6, 12, 24, 36 months, sum the methodology's age weights across H, I or II, or multiply each weight by its amount and sum across H. Recent activity receives more weight.|
|decay_origin_usd_12|12-month half-life sum restricted to H events with Branch in B. Null if B empty. Unassigned branches contribute nothing.|
|delta_n, delta_ii, delta_usd|Most recent 12 months A minus preceding 12 months P through C, using total counts, II counts or dollars respectively.|
|delta_log_usd|ln(1 + A dollars) minus ln(1 + P dollars). Compressed movement including zeros.|
|recent_usd_share|A dollars / H dollars. Requires 24 months of source exposure like the other comparisons.|
|annual_ratio|A count / mean annual count over preceding 48 months. Requires 60 months.|
|accel_n, accel_usd|A minus twice P plus the year before P in counts or dollars. Change in annual momentum, requires 36 months.|
|annual_n, annual_ii|Trailing 60-month combined or II count divided by five. Annual activity including quiet years.|

## F3 | Variation (8)

|Names|Calculation and meaning|
|---|---|
|sd_usd, i_sd_usd, ii_sd_usd|Sample SD of individual H amounts pooled and by phase. Require two in the relevant set.|
|mad_usd|Median absolute deviation from H median, unscaled. Require two.|
|iqr_usd, cv_usd|Inclusive interpolated P75 minus P25 and sample SD / mean. Require four to span quartiles and limit sparse ratios. CV requires positive mean.|
|quarter_sd_usd, inactive_q_share|Sample SD of eight complete calendar-quarter dollar totals through C including zeros, and fraction of those quarters without events. Require eight covered quarters.|

## F4 | Component exposure (11)

Use only known Branch in H. No known exposure makes these measures null. Dollar shares require positive known dollars. A multi-component origin uses the union B once.

|Names|Calculation and meaning|
|---|---|
|branch_n|Distinct known historical components. Breadth.|
|count_hhi, usd_hhi|Sum of squared component shares by count or dollars. One indicates a single component.|
|count_maxshare, usd_maxshare|Largest component share by count or dollars. Dependence on leading component.|
|origin_share, origin_usd|Share of known historical counts and sum of known historical dollars in B. Null without B.|
|origin_new|One if any component in B has no prior exposure, zero otherwise. Null without B or if any historical branch missing. Partial B represents known triggers only.|
|count_hhi_24, usd_hhi_24|Same concentration measures over 24 complete months through C.|
|hhi_shift|24-month count HHI minus full H count HHI. Positive means more recent concentration. Requires both.|
## F7 | Economic extension 3B.1

[Ordered names and panels](../configs/macro.json) and [availability rules](macroeconomic_methodology.md) govern these 41 retrospective-only fields. Require every input in each formula. No centered windows. All SDs use sample denominators. Changes of rates are percentage points.

* F7A uses latest available unadjusted CPI period c. inflation_yoy and experimental inflation_mom are 100 times (index ratio minus one) over 12 and 1 months. growth_N repeats for 24/36/60 months. inflation_delta_N subtracts annual inflation N months earlier for 3/6/12. inflation_sd_N uses the last 6/12/24 annual readings. inflation_accel_3 subtracts the prior three-month delta from the latest three-month delta. Raw index remains source-only.
* F7B rate_latest is the last available effective daily percent. rate_days_N averages 30/90 calendar days ending there. rate_month averages all calendar days in the latest complete month, including weekend observations. rate_mean_N averages 3/6/12 complete monthly means equally. rate_delta_N subtracts the monthly mean 1/3/6/12 months earlier. rate_spread is mean 3 minus mean 12. rate_sd and rate_range use 12 monthly levels for SD and max minus min. rate_change_sd uses 12 successive monthly changes. rate_up and rate_down give fractions strictly positive and negative among those 12 changes. No target range or policy decision counts are inferred.
* F7C uses the complete DFF mean for CPI month c minus its annual inflation in percentage points (real_rate). real_fisher divides this difference by one plus inflation divided by 100. Both are backward-looking proxies.
* F7D uses January 2004 dollars per event. real_usd, real_mean and real_median aggregate all observed H amounts. real_i and real_ii sum by phase. real_usd_N sums trailing 12/24/60 months. real_delta subtracts prior from latest annual totals. real_decay_12 applies the F2 twelve-month weights. Empty means and medians remain null.

## Research content | 4B

All fields are conditional retrospective proxies. See [methodology](research_text_methodology.md). A–E assume receipt of Phase I information at origin. F–I use strictly earlier training-bank references. Numeric missing values use training medians and available missing flags. Text absence yields a zero vector.

|Family|Definition, units and source|Risk and computation|
|---|---|---|
|F5A|A contains month sine/cosine, trend, trigger count, distinct topic, component and solicitation counts, months to September. L is component one-hot.|Origin fields, unknown component encoding zero. Administrative drift. Linear pooling.|
|F5B|B contains log1p reported median dollars and 12/24/36 month weak component percentiles.|Revision risk and stale references. Requires ten peers.|
|F5C|C uses title and abstract word counts, abstract unique word fraction, numeric token fraction and absence flag.|Empty fractions zero. Style and reporting drift.|
|F5D|Title, abstract, concatenated or masked vectors with smoothed IDF and sublinear frequency.|Sparse fold vocabulary. Identity and boilerplate leakage possible.|
|F5E|SVD projections of F5D, 25 or 50 axes.|Low-rank fit on training rows only. Signs and topics can drift.|
|F5F|F contains maximum cosine, mean top ten positive cosine and maximum positive component cosine.|Earlier documents of other firms. Null without support. Sparse block search.|
|F5G|G0 and G1 count earlier documents and firms with similarity at least 0.2. Novelty is one minus maximum, omitted as redundant.|Unavailable index or query gives null. Funded activity only.|
|F5H|G2 counts similar prior 12-month rows less previous 12 months.|Frozen bank can mechanically suppress counts. Experimental only.|
|F5I|I gives smoothed mature top ten peer rate, supporting neighbor count and mature firm count.|30-month strict embargo and firm cap. Cold-start support is weak.|

## Phase 4C additions

See [fiscal and budget definitions](defense_funding_methodology.md) and [peer, activity and text definitions](dynamic_peer_methodology.md). The as-of calendar, growth panels, mapped fractions and peer features live in the versioned local features.json aligned to 4A development ordinals. Only explicitly registered columns enter models. There are no new target-derived predictors.

## Phase 5A

[Input sets A through E](nonlinear_modeling_methodology.md) reuse the 4A development histories, 4B training-only SVD25 and 4C historical reference bank. Feature order and training-only component levels are stored with each local pipeline.

## Phase 5B.1

[Diagnostic definitions](distribution_shift_methodology.md) include retrospective CPI adjustment, duration, reference support, measurement flags and domain features. No new production predictors were approved.

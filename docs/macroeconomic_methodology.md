# Macroeconomic method | 3B.1

## Dates and scenario design

Each economic_calendar row separates the export observation date, reference period end, documented publication when known, assumed availability, delayed availability, source hash, UTC ingestion time, missing status and unknown revision history. All values are retrospective proxies. Company cutoff T remains month-end. Backward binary search picks the latest scheduled reference with availability <= T, including missing rows. No search forward or interpolation.

Primary CPI availability uses the two [verified notices](economic_data_provenance.md) and otherwise the end of the following month. Slow CPI uses the end of the second following month. Daily rates enter after 7 calendar days or 14 in the slower case. These buffers span ordinary weekends and holidays without inferring a policy action or guaranteeing historical release. Exceptional closures and subsequent corrections remain risks. For CPI gaps the assumed date represents when the slot is evaluated, not a claim of publication.

The primary national panel pairs with each 0/1/3/6-month company history delay. Slow national conditions pair only with zero additional company delay. Trigger availability, identity screening and company cutoff rules inherit [3A](feature_methodology.md). The join_keys table aligns each 3A id with a month_index into the national and dates files. Real tables use that same id ordinal. Suffix 0 means primary and 1 means slow. Preserve the corresponding 3A cohort metadata, eligibility and chronological partitions separately. No outcomes enter generation.

## Real funding

For every prior standard I or II event, multiply reported nominal dollars by January 2004 CPI divided by the event calendar month's CPI. January 2004 starts the company history and precedes the first eligible cutoff. Require both indices available by T. Unavailable amounts invalidate aggregates that depend on them. No imputation. Use original company cutoff for rolling windows and T for decay. A zero observed sum remains zero for covered empty history. Invalid or conflicting histories are null. The index measures consumer purchasing power, an imperfect proxy for defense research costs. Reported dollars may have been revised and do not establish cash receipts.

## Missing data

A missing October 2025 index breaks October and November 2025 monthly changes, October 2025 and October 2026 annual changes, aligned real rates and affected event deflators. Momentum fails whenever either endpoint uses a missing annual change. Volatility fails while a missing annual change remains inside its trailing window. An absent event index can affect cumulative funding indefinitely. None of these dependencies reaches the 2011-2023 eligible observations.

The source missing flag distinguishes an absent index from a later scheduled slot. Dates tables identify the chosen periods, provisional releases, incomplete latest rate month and short CPI history. For an individual null compare the required window dates to source coverage and availability. Unreleased current periods are deliberately excluded. Dates flags are administrative evidence only.

# Phase 2C data dictionary

Local root is data/processed/2c.1/ followed by the source SHA-256. All tables are Parquet. Arrow schema strings, counts and checksums are recorded in summary.json. Keys and offsets are valid only for this release. All fields are research-only. No file is an approved predictor matrix.

|Table|Fields|Meaning and restrictions|
|---|---|---|
|origin_audit|offset, reason|Zero-based Phase 1 Parquet row and mutually exclusive retained or exclusion reason. Every Phase I appears once.|
|origin_audit|identity, method, ambiguous_name|Phase 2A supported, conflict or unresolved status, assignment route and shared normalized-name indicator. For QA only.|
|company_identifiers|id, firm, offsets|Local observation index, retrospective entity key and all originating award offsets. Restricted reconciliation only.|
|company_observations|id, origin, branch, awards|Month-end performance proxy date, sole component or Multiple or Unreported, and qualifying Phase I count. Not verified historical information.|
|company_cohorts|id, cohort|Emerging, established or unknown under the seven-year source coverage rule. Stratification only.|
|company_outcomes|id, horizon, end, mature|One row per id and horizon in calendar months, inclusive deadline and elapsed buffer flag.|
|company_outcomes|state, reason, issues|Five-state disposition, decisive reason and comma-separated doubtful overlap reasons. Empty issues cannot guarantee complete reporting.|
|company_outcomes|first_date, days, months|Earliest accepted performance start, elapsed days and approximate days divided by 30.436875. Only calendar arithmetic determines inclusion. Null without a hit.|
|company_outcomes|first_usd, count, total_usd, max_usd|Decimal reported dollars of first event, event count, sum and maximum. Same-day ties sort by contract then amount and offset. Zero count and sum indicate no accepted rows, even for unknown or incomplete windows. First and maximum are null without hits.|
|company_outcomes|event_offsets|Ordered Phase II source positions for reconciliation. Do not sum across overlapping observations.|
|modeling_eligibility|id, research, production|Primary 24-month retrospective binary permission and always-false production permission. Research includes purged months for descriptive analysis only.|
|temporal_splits|id, partition, ready|Nominal train, validation, test, purged or outside assignment and maturity date. Intersect with research eligibility.|
|summary.json|config, source, parquet_sha, tables, elapsed|Versioned rules, source and intermediate checksums, schemas and runtime in seconds.|
|summary.json|flow, quality, ambiguous_names, event_count, source_reasons, finance|Audit counts and financial flags. Doubt counts can be repeated across plausible entities.|
|summary.json|all, early, recent, incomplete, mature, valid, split, cohorts, year, year_cohort, branch, valid_cohorts, valid_cohorts_by_year|Descriptive slices. Recent starts in 2011. Valid means eligible binary proxy.|
|summary.json|design, period, identity, delay, buffers, lookback, horizons, strict_no_coverage, windows, firm_weighted|Alternative assumptions, rolling train/assessment/unseen counts and equal-company rate. Horizon common groups share maturity, with unknowns removed separately per horizon.|

Summary distributions follow minimum, quartiles, 90th, 99th and maximum using lower empirical order statistics. Prevalence is percent positive among resolved rows. Only use mature subsets for rates. Attributions count observation-event pairs. Repeated events appear in multiple windows. Effective firms is inverse squared firm-share concentration, not an independent sample size estimate. Top 1% rounds firm count up. A flagged first event may have an earlier unresolved candidate.

Prospective intake JSON is isolated under data/point_in_time/intake. key is the ledger natural-key hash, observed is UTC ingestion time, proxy_start the source performance start, phase the standard designation, screened_uei a preliminary format screen, branch and topic frozen release fields, and review_required is always true. Do not append this staging file to historical modeling tables.

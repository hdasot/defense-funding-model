# Phase 5B.2 | Historical coverage and data lineage

The [plan](../configs/phase5b2.md) retains the canonical pipeline. All new row-level outputs live under ignored artifacts/5b2, with separate versioned data and fit directories. Read the pinned raw CSV once to recover exact duplicates and direct activity previously removed from the Phase I/II table. Check its SHA-256 and the existing Parquet hash. Restrict Defense SBIR to award years 2004–21 and event dates through June 30, 2021. Undated 2021 records are excluded. No prediction origin after December 2018 enters. July 2021 through March 2023 reserved features, outcomes and scores are excluded.

## Quality definitions

Award year and calendar start can differ. Annual raw counts group by reported award year, while origin and training counts use start month. Phase II rows exclude direct awards. StandardII counts first retained keyed standard events after date, identity, title and contract checks, excluding contracts seen twice by reported year-end. This is a quality screen. Each outcome separately evaluates evidence available by its own deadline. Firms and months in the quality table count dated, screened identifiers and identifier-months before contract and historical exclusions. NoUEI and NoDuns include invalid or placeholder values. ExactDup counts extra identical stripped rows. Reused counts additional valid same-firm phase-contract occurrences. Bad dates include an earlier end or a year discrepancy above one. Amount percentiles are nominal USD. Blank checks field presence only. Composition lists the three largest categories and total category count.

For FY2004–10 the source has 14,201 distinct Phase I rows, 7,342 coded Phase II rows and 5,794 passing the standard event screen. Phase I has 29 missing and 77 other unreliable dates, three repeated contracts, no missing abstract fields and 29 missing topics. Phase II has 72 missing and 53 other unreliable dates, two exact duplicate copies and 1,249 absent or invalid UEIs. No dated conflicting UEI/DUNS links appeared in the early annual conflict counts. This cannot establish perfect identity continuity. No external predictive data were added.

The [SBA policy change summarized by NIH](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-10-079.html) raised guidelines in March 2010 to $150,000 and $1 million. Do not infer universal DoD caps or immediate implementation. Phase I medians stayed near $100,000 and Phase II near $750,000. The [GSA transition](https://www.gsa.gov/about-gsa/newsroom/news-releases/gsa-systems-switch-to-unique-entity-id-sam-on-april-4-2022-03162022) made SAM UEI authoritative in April 2022. Earlier rows carrying these IDs therefore reflect retrospective enrichment. The snapshot cannot date assignment or revision. Lower early linkage coverage may preferentially retain surviving recipients and omit follow-ons for others. Current descriptions, amounts and reported contract dates may also have been revised. No estimate here establishes real-time availability.

## Reconstruction

Use screened UEI only, without retroactive DUNS bridges. Mark inconsistent dated relationships from the second association onward. Distinct companies are distinct screened keys. Contract repeats contribute once to historical activity. Questionable standard Phase II dates, missing contracts, revision titles and reuse generate uncertainty. Unresolved names can flag possible missing outcomes but never produce a positive. Direct Phase II activity can enter the separate historical count only. Confirmed standard follow-ons anywhere in the firm count within (T, T + 24 calendar months]. Use only conflict and contract reuse evidence through T + 30 months to adjudicate. Exclude unresolved outcomes instead of turning them into negatives. The snapshot's coverage is an assumption for all non-events. Outcomes and retrospective completeness exclusions can select the analyzed population.

Require 36 complete prior months beginning January 2004. Combine same-firm Phase I awards at month end. Features stop at the end of the previous month, apart from assumed available originating characteristics. Same-month historical peers and the same firm are excluded. Reuse the 4C stateless hash and exact text exclusions on a trailing 36-month bank including 2004–06. Use the original structured 5A C predictors with freshly computed historical positions and momentum. The bank is built from observable triggers even where outcomes later prove uncertain. First appearance is the earliest coverage-qualified origin from January 2007 before label exclusions, avoiding a look-ahead reset after an ambiguous outcome. This differs from the canonical first eligible clock.

## Evaluation

The 2012 fit spans January 2007–June 2009. Each year adds twelve mature months. For year Y, fitting stops June of Y minus three. July of Y minus three through December of Y minus one is purged from training, with validation January 31 through December 31 of Y. For example, training through June 2015 matures December 31, 2017, before January 31, 2018. All years met the 24-month, 200-company and two-class gates. Consecutive validation periods share outcome windows. Seven years represent neither seven independent regimes nor a final test.

Use inverse within-training company frequency normalized to mean one. M1freq retains the 20-unit pooled prior. M3 and M5 use annual C=.1 with L1 ratios zero and .5. M20 and M22 use frozen primary 5A settings. Preprocessing and component levels fit on training only. No new tuning. Scores use equal total firm weight within population. CITL solves the intercept-only score equation at fixed slope one as a diagnostic, without changing predictions. Slope and ROC require identifiable variation. Precision and lift average monthly ceiling-decile results with expected fractional boundary ties. Capture is pooled positive recall. Policy rows separately use up to 100 deterministic seeded allocations, one if ties are impossible. Annual lists reset at January. Thus once and 12-month cooldown coincide within a single annual panel. Coverage uses distinct selected firms over all group firms. Repeat, top-five and HHI use selected-slot shares.

Paired contrasts use 2,000 firm-cluster draws for Brier and 2,000 circular three-month block draws for differences in monthly lift, preserving entire lists. Months without a defined lift are omitted. Conditional limits exclude refitting, model multiplicity, vintage uncertainty and longer shocks. Empty historical inputs remain missing. Latency measures 21 calls after three warmups on one assembled row, excluding bank construction. Windows peak working set includes shared modules. Earlier measurements should not be compared as a controlled hardware experiment.

## Reproduction

Use Phase 5A dependencies and existing trusted development caches. Run from the repository root with the virtual environment active.

```powershell
python -m src.features.early_history
python -m src.features.early_peers
python -m src.models.expansion
python -m src.models.expansion_eval
python -m src.models.expansion_compare
python -m src.models.expansion_report
python -m unittest discover -s tests
```

The data key covers source snapshot, plan and historical reconstruction code. The fit key includes the experiment digest, fitting script and nonlinear library module. Verify the manifest before reuse. Version the protocol if shared utilities change. Local predictions and aggregate diagnostics are checkpointed. No model binaries are needed for this sensitivity.

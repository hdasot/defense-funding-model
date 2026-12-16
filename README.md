# Defense Funding Model

Estimate the probability that an individual Defense SBIR Phase I project receives its first corresponding Phase II award within 24 calendar months. The prediction time is the Phase I award date. The [feasibility report](reports/data_feasibility_report.md) explains why performance dates are only provisional proxies.

**Phase 1 · Research only.** Historical ingestion, quality profiling and candidate diagnostics work locally. No validated outcome labels, trained models, scheduled jobs or public predictions exist.

## Reproduce on Windows with Python 3.12

Run from this directory in PowerShell.

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -m unittest discover -s tests -v
.venv/Scripts/python -m src.ingest
```

For offline ingestion, append a path to an original [SBA award CSV with abstracts](https://www.sbir.gov/awards) to the last command. Verify the logged SHA-256 against the desired snapshot. Use that digest below.

```powershell
$file = "data/interim/<digest>/awards.parquet"
.venv/Scripts/python -m src.audit $file
.venv/Scripts/python -m src.tracking $file
```

Paths, aliases, candidate cutoff and comparison horizons live in configs/source.json. The two diagnostics use 36 months for discovery. Raw bytes and derived Parquet stay under ignored data directories. Keep raw contact information private. Review schema changes and totals before accepting any new snapshot.

## Roadmap and session close

After linkage validation, add separate matching, point-in-time features, models and evaluation modules under src. Future outputs include event time, conditional amount, expected dollars, explanations and comparable cohorts. A static Next.js site could serve monthly precomputed estimates. Keep quarterly retraining separate from publishing.

At each session close run tests, inspect git status and staged diff, check ignored data and credentials, commit verified changes, push main and verify the remote SHA. Record any failed synchronization explicitly.

## Phase 2A

Read the [linkage findings](reports/phase_2a_linkage_report.md), [identity rules](docs/entity_resolution_methodology.md), [pair rules](docs/project_linkage_methodology.md), [temporal safeguards](docs/temporal_integrity.md), [feature registry](docs/feature_availability_registry.md) and [independent review plan](docs/independent_validation_plan.md).

Use the pinned December 2026 snapshot specified in configs/linkage.json. Run the following from the repository root after Phase 1 ingestion.

    .venv/Scripts/python -m src.run_linkage
    .venv/Scripts/python -m src.research
    .venv/Scripts/python -m src.diagnostics
    .venv/Scripts/python -m unittest discover -s tests

On Windows, src.benchmark runs all three research stages with process memory measurement. Rebuilding overwrites generated research files. Archive any separately completed reviewer work outside this tree. Keep data/linkage private, including keys. Only blinded packets go to reviewers. The data/point_in_time feature allowlist is empty. No independent validation has occurred.

## Phase 2B

See the [feasibility decision](reports/phase_2b_feasibility_report.md) and [pilot log](reports/validation_pilot_summary.md). Phase 2A outputs are frozen. Do not rebuild them over existing work. Use the pinned release and original data/linkage files.

    .venv/Scripts/python -m src.pilot
    .venv/Scripts/python -m src.check_pilot
    .venv/Scripts/python -m unittest discover -s tests

These commands rerun development comparisons and blinded selection only. The original search results and leads.json remain local. The workbook generator requires the optional requirements-review.txt dependency and local leads.json containing case, url, date and note entries from the pilot log. Run python -m src.review_book in that environment. It refuses to overwrite a review copy. Never publish keys, private working files or completed reviews.

See [local monthly refresh](docs/snapshot_versioning.md) for the manually executed snapshot commands. No scheduled work, trained models or production labels.

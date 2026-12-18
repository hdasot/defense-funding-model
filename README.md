# Defense Funding Model

Estimate the probability that a company receiving Defense SBIR Phase I funding has any subsequent publicly recorded standard Defense SBIR Phase II award within 24 calendar months. The company can receive the award through any component or project. A funding event does not establish commercial success.

**Phase 5B.3 | Retrospective research only.** The [target report](reports/phase_2c_target_construction.md) documents 14,720 exploratory company-months and the distinction between event proxies and true operational forecasts. Statistical models are restricted to development. No operational forecasts or schedules exist.

The original project-level extension required proving specific predecessor relationships that public documents rarely identified. Preserve the [original feasibility assessment](reports/data_feasibility_report.md) and earlier matching work for research. Those screens are not needed to build the current target.

## Research content and emerging firms

[Phase 4B report](reports/phase_4b_emerging_company_modeling.md) and [development tables](reports/phase_4b_tables.md). Among 465 first eligible emerging firms, adding text to the structured model improved Brier slightly but left it worse than company history alone. The 56 top-decile selections provide limited evidence for a ranking advantage.

![First-appearance results](reports/figures/first_appearance.svg)

Run after the existing Phase 4A artifacts are verified. Use the pinned environment and keep all local artifacts private. [Text processing](docs/research_text_methodology.md) and [evaluation definitions](docs/emerging_company_evaluation.md) describe the retrospective assumptions.

    .venv/Scripts/python -m src.models.check_cache
    .venv/Scripts/python -m src.features.research
    .venv/Scripts/python -m src.models.content
    .venv/Scripts/python -m src.models.content_eval
    .venv/Scripts/python -m src.models.content_report
    .venv/Scripts/python -m src.models.content_figures
    .venv/Scripts/python -m src.models.content_audit
    .venv/Scripts/python -m unittest discover -s tests

## Statistical modeling

[Phase 4A results](reports/phase_4a_statistical_modeling.md) compare historical rates, logistic, ridge and elastic net models. Company-weighted development Brier improved from 0.2204 for prior funding frequency to 0.2056 for elastic net. [Company screening](reports/company_screening.md) shows why emerging precision falls from 87.8% monthly to 48.4% on first eligible appearances. The reserved test remains sealed.

![Development comparisons](reports/figures/validation.svg)

From this repository with the pinned environment and verified earlier local releases, run these modules in order. The training runner reuses completed configurations. Skip already verified stages when resuming. Keep artifacts local. Never deserialize an external model.

    .venv/Scripts/python -m src.models.prepare
    .venv/Scripts/python -m src.models.fit
    .venv/Scripts/python -m src.models.evaluate
    .venv/Scripts/python -m src.models.secondary
    .venv/Scripts/python -m src.models.bench
    .venv/Scripts/python -m src.models.audit
    .venv/Scripts/python -m src.models.check_cache
    .venv/Scripts/python -m src.models.prefix_check
    .venv/Scripts/python -m src.models.screening
    .venv/Scripts/python -m src.models.publish
    .venv/Scripts/python -m src.models.appendix
    .venv/Scripts/python -m unittest discover -s tests

## Economic research extension

See the [3B.1 results](reports/phase_3b1_macroeconomic_features.md), [source register](docs/economic_data_provenance.md) and [timing assumptions](docs/macroeconomic_methodology.md). With verified 3A artifacts and full CPIAUCNS.csv and DFF.csv in data/external/phase_3b/ run these commands from the repository root.

    .venv/Scripts/python -m src.features.macro_pipeline
    .venv/Scripts/python -m unittest discover -s tests

Each run creates a timestamped directory under data/features/3b.1/<snapshot>/. Use only completed runs with manifest.json. Keep all local data out of Git. Research training only.

## Company features

The [3A report](reports/phase_3a_feature_engineering.md) covers 89 research features and a 16-field baseline. Review the [dictionary](docs/feature_dictionary.md), [cutoffs](docs/feature_methodology.md), [planned experiments](docs/feature_experiment_registry.md) and [external data checklist](docs/phase_3b_download_checklist.md). The original checklist is retained for provenance.

After verifying the local 2C release below, run from the repository root with the existing environment. Skip the pipeline if the current version is already built and verified. Running it replaces local feature artifacts for that version.

    .venv/Scripts/python -m src.features.pipeline
    .venv/Scripts/python -m src.features.validation
    .venv/Scripts/python -m unittest discover -s tests

Keep data/features/ local. The four delay matrices share a separate ordinal key table. Diagnostics use only eligible training and validation observations. No production predictors are enabled.

## Current company-level workflow

From this directory with the pinned Phase 1 files already present, verify the saved research release without rebuilding it.

    .venv/Scripts/python -m src.verify_company
    .venv/Scripts/python -m unittest discover -s tests

For a fresh build after pinned ingestion use python -m src.build_company. The build writes versioned local Parquet tables and summary.json under data/processed/2c.1/<snapshot hash>. It replaces derived tables for that version. Use a new version in configs/company.json before changing rules. The matching and pilot commands below are historical references only.

The [rules](docs/company_outcome_methodology.md), [population](docs/modeling_population.md), [dictionary](docs/company_level_data_dictionary.md), [evaluation plan](docs/temporal_evaluation_design.md) and [product definition](docs/prediction_product_definition.md) define scope. After each future manual release registration, run python -m src.forecast_origin before the next release. It stages review candidates from the current release only and ignores the seed. It never generates predictions.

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

See [local monthly refresh](docs/snapshot_versioning.md) for the manually executed snapshot commands. No scheduled work or production approval.

## Phase 4C | Dynamic historical references and Defense funding

Read the [decision report](reports/phase_4c_defense_funding.md), [aggregate tables](reports/phase_4c_tables.md) and [frozen plan](configs/phase4c.md). The evidence supports further controlled research. No model has been promoted.

Use the existing environment and verified 4A and 4B development caches, the same local award snapshot and CPIAUCNS vintage. Place the two supplied extracts under data/external/4c.1 using the names and hashes in the [input audit](docs/defense_funding_methodology.md). These inputs and prior caches are required for full reproduction. A fresh checkout alone lacks them. Run from the repository root in PowerShell using the activated virtual environment, without Python optimization. No new dependencies.

```powershell
python -m src.models.check_cache
python -m src.features.dynamic_peers
python -m src.models.phase4c
python -m src.models.phase4c_policy
python -m src.models.phase4c_stats
python -m src.models.phase4c_audit
python -m src.models.phase4c_report
python -m unittest discover -s tests
```

The replay reads only trusted, locally created model binaries. Retain the exact input versions and line endings for cache reuse. Do not import external pickle files. Keep artifacts/4c and data local. The reserved chronological test remains sealed.

## Phase 5A | Retrospective nonlinear comparisons

Read the [decision report](reports/phase_5a_nonlinear_modeling.md), [tables](reports/phase_5a_tables.md), [methodology](docs/nonlinear_modeling_methodology.md) and [benchmark scope](docs/phase_5a_benchmarking.md). No calibration or model promotion.

Use the existing verified 4A through 4C caches and trusted binaries. For a separate 5A environment use Python 3.12 and requirements-phase5a.txt instead of merging the earlier SciPy pin. From the repository root with the environment active run these commands in order.

```powershell
python -m src.models.nonlinear_data
python -m src.models.nonlinear
python -m src.models.nonlinear_eval policy
python -m src.models.nonlinear_eval
python -m src.models.nonlinear_audit
python -m src.models.nonlinear_report
python -m unittest discover -s tests
```

## Phase 5B.1 | Distribution shift and temporal robustness

See the [decision report](reports/phase_5b1_temporal_robustness.md), [tables](reports/phase_5b1_tables.md), [replay instructions](docs/temporal_training_strategies.md) and [calibration feasibility](docs/calibration_readiness.md). The 2018 failure is partially explained. No calibration, final test evaluation or deployment has been authorized.

## Phase 5B.2

The seven-year framework remains canonical. The [historical expansion study](reports/phase_5b2_historical_expansion.md) evaluates a separate three-year population. See the [annual tables](reports/phase_5b2_tables.md).

## Phase 5B.3

[Probability calibration](reports/phase_5b3_probability_calibration.md) uses a single frozen training vintage in the experimental three-year population. Retain rankings for research. No calibrated probabilities promoted. The seven-year framework remains canonical.

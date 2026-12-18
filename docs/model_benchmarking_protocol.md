# Local development benchmark

Windows 11, Intel Core Ultra 7 258V, 8 visible CPUs, Python 3.12.10 and [pinned packages](../requirements.txt). One BLAS/OpenMP thread requested. Use python -m for each module so thread variables precede imports. Time with perf_counter and process_time. Fit time includes training imputation, scaling and optimization after deterministic feature extraction. Search time sums fit durations across attempted primary configurations. Process peak working set is cumulative, shared with prior experiments in the same process. It cannot resolve incremental estimator memory.

Local artifacts/4a/current selects the run directory. Its digest covers the development extract with upstream manifest hashes, fit source and sklearn version. JSON completion markers follow serialized pipeline creation and predictions reloaded from immediately created bytes. Do not open external pickles. Use a new artifact root when changing secondary or scoring code. Retain train-only feature transformations alongside fitted parameters. Secondary models need the corresponding secondary.py design logic.

For selected fixed configurations reconstruct training-only transformations and restore coefficients in memory, verify predictions against cached scores, then time four warm-ups and 101 repetitions at 1, 10, 100 and 1,000 rows. Include feature selection from dictionaries, deterministic transforms, imputation, scaling and probability inference. Report whole-batch percentiles, median batch throughput and first full validation call separately. P99 rests on about two tail samples and is unstable. First call excludes disk, interpreter startup and training. No true cold-process service benchmark. Timing excludes upstream company and economic feature generation, which were benchmarked separately. Historical feature runtimes cannot establish online latency.

Main fit JSON stores training CPU and wall time, preprocessing time, peak, serialized size and iterations per attempt. Warm distributions cover selected configurations by primary and ablation family. Ancillary sensitivity runs have limited timing. A complete uncached command-to-command wall time was not instrumented. No deployment or inference service was started.

## Research text measurements

In 4B each principal fixed panel used three warmups and 101 timed repetitions at the last grid setting, C=1. The raw-text timer cleans the first validation trigger group, vectorizes and projects where applicable, assembles the sparse row and scores. Numeric blocks including historical retrieval are precomputed. The cached timer uses a prepared sparse row. A separate prepared 1,000-row batch measures throughput. Sizes include fitted feature objects and selected estimator. CPU time covers each model grid and uncached blocks and timing loops. Memory is cumulative. The 4A pipeline used different preprocessing and batch handling, so its raw timings cannot support direct speedup claims. Fixed comparison excludes model startup and disk access. Scikit-learn 1.10 warns that C is deprecated. Future migrations should verify alpha=1/C equivalence on these cached scores before replacing the pinned version.

## Phase 4C replay

The Windows run uses one math thread per fit and 101 timed calls after five warmups. Report cumulative peak working set in MiB. CSV read and validation measured 5.74 and 0.76 ms. Sparse index construction took 5.60 s after 3.53 s loading. Dynamic generation took 36.11 s across four delay variants. The bank used 36.47 CPU seconds. Cache keys incorporate the plan, input digests and feature and experiment code. Fold and delay names identify cutoffs. The manifest records inputs, mappings, package versions and output hashes. A change to shared evaluation utilities requires a protocol version bump and fresh audit.

Fixed pooled refined text fit and transform took 5.89 s. Shared blocks are charged on their first use. Fit excludes block construction. Prepared latency includes imputation and scaling for dense Elastic Net, whereas sparse models use transformed matrices. Text columns add refinement and vectorization from masked strings. Replay raw columns start with in-memory award fields and repeat aggregation and masking (median preprocessing alone 1.53 ms). Both reuse numeric and contextual features. Batch throughput uses a full validation call. Replay also measures 1,000-row batches. Pipeline bytes include fitted transforms, classifier and use notice, excluding source, index and matrices. Compare cautiously across stages and machines. The scikit-learn environment warns that C will be deprecated. Preserve the pinned setup until a separately validated migration.

The reported 232-second elapsed span is a filesystem timestamp estimate, from the successful source checkpoint to analysis completion. Screening and fitting overlapped. It excludes the earlier failed build, later audit, tests and report writing. Timing varies by machine. [Tables](../reports/phase_4c_tables.md).

## Phase 5A

The [nonlinear benchmark](phase_5a_benchmarking.md) distinguishes prepared estimator calls, pipeline calls, shared historical features and serialized storage. See the [tables](../reports/phase_5a_tables.md) for all four batch sizes.

## Phase 5B.1

[Stage timing and cache scope](temporal_training_strategies.md) cover only additional diagnostics and fits. Unchanged inference costs remain in the Phase 5A report.

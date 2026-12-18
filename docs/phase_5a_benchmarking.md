# Phase 5A | Compute and reproducibility

CPU-only Windows Python 3.12.10. The [environment file](../requirements-phase5a.txt) records all 14 installed distributions. The earlier SciPy 1.18.1 pin conflicts with pyGAM 0.12.0, which requires SciPy below 1.17. This run used 1.16.3. Offline uv verification passed. pandas and psutil were absent and unnecessary. NumPy, PyArrow and existing Windows peak working set instrumentation supplied their relevant functions.

The local cache under artifacts/5a uses a SHA-256 key over the plan, fitting and feature code, development inputs including boundaries, prior manifests and package versions. File names encode fold, estimator, input set and sensitivity. Each completion record verifies binary digest. Replaying trusted local fits must reproduce probabilities within relative 1e-10 and absolute 1e-12. Report generation records source and output hashes. Do not load third-party pickle files. Retain exact line endings and versions for reuse. Regenerate evaluation outputs if scoring utilities change.

All fits limit math libraries and estimators to one thread. Fit excludes preparation. CPU and elapsed include assembly, prediction and serialization checks. The first call pays for a shared matrix. Cumulative process peak includes shared arrays and imported runtimes. It cannot measure isolated estimator RSS. Serialized bytes include preprocessing and estimator but exclude shared text transforms, bank and matrices. Model binaries total 49.66 MB. Peak fit process was 470.69 MiB. The reused 4C index and metadata occupy 2.44 MB and previously required 3,493 MiB peak for construction. The index was not rebuilt.

Fixed fit time summed over each family's comparisons was 14.77, 9.08, 3.75, 7.47, 1.45 and 2.63 seconds in M20 through M25 order, including seed, delay and feature variants where present. This is a bounded comparison budget. It is not an optimization service.

After five warmups, 21 timed calls per batch yield P50/P95/P99 and median throughput. Tail estimates are coarse. Estimator-only starts after transformations. Pipeline timing includes matrix copying, fitted preprocessing and inference. D also transforms previously masked text through the frozen vectorizer and SVD. Both paths reuse historical lookups and structured data. Neither includes network, raw ingestion, masking or bank construction. HGB is efficient for batches. Forest latency reflects traversing many trees per call. Free monthly batch research is plausible. Confirm runner memory before any automation.

See [measurement tables](../reports/phase_5a_tables.md).

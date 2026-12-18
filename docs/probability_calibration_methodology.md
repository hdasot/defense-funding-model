# Probability calibration methodology

[Protocol](../configs/phase5b3.md) frozen at b509a13. Use the [experimental reconstruction](historical_coverage_methodology.md) only. The outcome is any recorded standard DoD SBIR Phase II within 24 calendar months following the Phase I company-month. Direct awards are excluded. No coefficient belongs to a canonical model.

## Frozen chronology

Train January 2007-June 2009 (3,551 rows, 1,320 firms). Leave July 2009-December 2011 out. Fit maps January 2012-December 2014 (3,148 rows, 1,372 firms). Leave January 2015-June 2017 out. Evaluate July 2017-December 2018 (1,814 rows, 1,032 firms). The last outcomes plus six reporting months mature in December 2011, June 2017 and June 2021 respectively. Later development years already informed research.

Reuse extended 2012 specifications and one training fit per family. Component levels, imputations and scaling use training only. Check every 2012 score against its 5B.2 counterpart. Each population gets its own maps. Emerging means no identified standard II in the preceding 36 months with sufficient history. Discovery additionally requires the first coverage-qualified appearance. Established requires a prior II. Overall includes unknown histories. M22 is restricted to monitoring comparisons. Unseen removes any firm observed in either earlier stage regardless of group. PriorGroup counts only earlier same-group membership.

## Estimation

Give each company total weight one within the current subset by dividing each row by its firm frequency, then normalize to mean one. Recompute for each time slice, so pooled results need not lie between slice means. Row sensitivity changes map fitting and scoring together. The base estimator stays fixed.

For z = logit(clip(p, 1e-9, 1-1e-9)), return sigmoid(a + bz). Offset fixes b at one. Solve the unpenalized weighted logistic likelihood equations using intercept-centered Newton steps limited to four intercept units and two slope units, 50 iterations, update tolerance 1e-8. Reject vanishing information, nonconvergence, fewer than 30 firms per outcome and nonpositive fitted slopes. Constant scores admit only the offset. Diagnostic evaluation slopes can be negative. These diagnostics never feed predictions.

Brier and log loss average squared residuals and negative Bernoulli log likelihood. Skill equals one minus Brier divided by raw M1 Brier on the same sample. Positive gains subtract adjusted loss from raw, relative gains divide by raw. CITL is the offset needed at slope one. Slope allows a free intercept. AUC and average precision use weighted sklearn metrics. Min, median, max and distinct counts describe unweighted support. See [bin definitions](probability_reliability.md).

## Inference and policies

Use 500 paired draws and percentile limits. Company draws resample the union of calibration and evaluation firms, sharing multiplicities across stages. Time draws independently resample circular three-month blocks within each stage. Original row weights multiply by draw counts. Fixed comparisons hold maps constant. Refit repeats the likelihood solve on resampled calibration rows, dropping unidentified or reversed slopes and reporting valid counts. The initial support gate applies before resampling. Negative paired Brier means improvement. Bin and threshold precision limits hold the map fixed. No interval includes base fitting, multiplicity adjustment, identifier revisions or full 24-month dependence. Eighteen months cannot identify long-cycle uncertainty.

Take the ceiling of a tenth each month after policy exclusions. Average up to 100 seeded tie allocations, carry selection state across December, exclude prior selections forever or for 12 months as applicable. Precision, lift versus available prevalence and recall average defined monthly ratios. Micro pools slots. Repeat is one minus distinct firms divided by slots. Top5 and HHI measure slot concentration. For b positive the derivative is b times adjusted Bernoulli variance divided by raw Bernoulli variance inside clipping bounds. Thus order and ties persist there. Stable order and unique counts matched empirically for every evaluated map, so rank policy results apply to every map in the group. Threshold rows use all observations at or above each cutoff, pooled recall and unique firms over group firms. Empty selections omitted.

## Reproduction

From the project environment with the verified 5B.2 caches, run the first command only to rebuild missing frozen predictions. Later commands reuse scores. Artifacts remain local.

~~~powershell
python -c "from src.models.reliability import frozen; frozen()"
python -m src.models.reliability
python -m src.models.reliability_plot
python -m unittest discover -s tests
~~~

Latency uses 21 single-row calls after three warmups. Raw includes prediction on prepared inputs. Adjusted timing measures only the additional map on a cached probability. Separate percentiles cannot be added to infer end-to-end tails. Throughput times 100 map batches. Bytes measure the coefficient pair in JSON, excluding metadata. Serialized replay matched exactly.

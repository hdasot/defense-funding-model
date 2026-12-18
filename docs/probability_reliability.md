# Reading the reliability evidence

![Monitoring reliability and histograms](../reports/figures/5b3_reliability.svg)

Horizontal position gives mean probability. Vertical position gives the observed weighted event rate. Histograms count observations. Fixed bins are left-closed tenths with one included in the last interval. Weighted deciles assign each tied score to its cumulative mass midpoint. Deciles can be empty or uneven. See the [tables](../reports/phase_5b3_tables.md) for both firm and time intervals. Fewer than 30 distinct firms is flagged thin, even when all outcomes agree. More than 30 does not ensure independent outcomes.

ECE averages absolute bin gaps by weight. MCE takes their maximum. Reliability averages squared bin gaps. Resolution averages squared differences of bin event rates from prevalence. Uncertainty is prevalence times one minus prevalence. Reliability minus resolution plus uncertainty reconstructs Brier for predictions replaced by their bin means. Within-bin variation and covariance prevent exact reconstruction of individual Brier. The q columns repeat with weighted deciles.

## M20 Platt monitoring

|Mean forecast|Observed|Distinct firms|95% firm interval|
|---:|---:|---:|---:|
|28.3%|62.2%|42|46.0-76.0%|
|35.1%|45.6%|163|38.5-53.1%|
|44.1%|37.0%|120|28.8-45.3%|
|56.2%|36.7%|69|25.4-48.1%|
|64.7%|62.5%|161|55.2-70.5%|
|73.6%|89.0%|72|81.1-95.8%|
|82.7%|100%|15|Insufficient support|

There is no 90% bin evidence. Resampling only successes mechanically returns 100% every time. That degenerate interval gives no guarantee about new firms. Near 50%, even adjacent bins disagree with the nominal forecasts. Pooled mean error alone hides this pattern. Fixed-bin ECE is 0.110 and weighted-decile ECE is 0.121.

The 70% threshold selected 104 observations at 84 firms, with 91.3% precision (firm interval 85.6-96.3%) and 24.8% recall. At 80% only 24 observations at 15 firms remained and recall fell to 6.3%. These are prespecified comparisons. No decision threshold was optimized.

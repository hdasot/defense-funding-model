# Frozen 5B.3 protocol

Use only 5B.2 extended 36-month records. Reproduce its 2012 fit (M1freq, M3, M5, M20, monitoring-only M22, same seed and equal-company weights). Fit January 2007-June 2009 once. Calibrate January 2012-December 2014. Evaluate July 2017-December 2018 and split at New Year. Enforce strict 30-month maturity gaps. No canonical transfer.

Separate emerging monitoring (primary), first emerging discovery, established and overall. Equal firm mass within sample and row sensitivity throughout calibration and metrics. Raw versus unpenalized offset and positive-slope logistic on logits clipped at 1e-9 probability boundaries. Require 30 companies per class and at least two distinct scores for slope, finite converged solution and nonsingular information. Constant scores allow offset only. No beta or isotonic.

Report Brier and skill vs raw M1, log loss, intercept, slope, average precision, AUC, means, support, fixed tenths and weighted decile reliability, ECE, maximum gap and grouped decomposition. Flag bins below 30 firms. Use paired company and circular three-month block percentile 95% intervals (500 draws, fixed seed) for pooled primary Brier differences, conditional and refitting calibration. Report fixed-map bin and threshold precision uncertainty. Compare unseen firms and exclude dominant component. Retain original labels.

Use existing monthly, once and cooldown across 18 months plus fixed 50/60/70/80% thresholds. Support further research only if both pooled proper losses improve, neither period worsens on either loss and refit intervals favor lower Brier under both designs. Reject adjustments worsening both pooled losses or reversing direction. Otherwise inconclusive. Prefer offset unless slope adds stable gains. No deployment or final selection.

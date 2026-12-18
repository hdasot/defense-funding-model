# Model selection readiness

[Decision rules](../configs/phase5b3.md) apply to equal-company results. Each cell lists offset then Platt against the same raw model. S means supported for continued experimental research, I inconclusive, R rejected, dash unavailable or outside scope. S requires improvement in both pooled losses, no degradation of either in either period and both refit Brier upper limits below zero. It does not imply superiority to a competing model.

|Model|Monitoring|Discovery|Established|Overall|
|---|---|---|---|---|
|M1|S / -|S / -|R / R|I / I|
|M3|S / S|S / I|S / S|S / S|
|M5|S / S|S / I|S / S|S / S|
|M20|I / I|I / I|R / R|I / I|
|M22|I / S|-|-|-|

Keep M20 as the raw monitoring ranking candidate and M5 as the simpler comparator. Keep M1 as the prevalence control. M3 and M5 improved from a weak starting point and their adjusted monitoring Brier still trails M1 offset. M22 Platt materially repairs M22 but still trails the M1 offset on pooled Brier. Keep it as a stress comparison only. Discovery M1 offset scored .2493 against M20 Platt .2541. Discovery M3 and M5 AUC fell below .50. A positive transformation preserves that failure.

Do not publish absolute probabilities. Require independent chronological replication, contemporaneous identifier and publication records, adequate tail support and a separately validated canonical calibration design before revisiting that decision. More independent regimes and reproducible asymmetric errors might justify beta calibration. Isotonic would additionally require dense stable score support. Neither was fitted. No final model or ensemble has been selected.

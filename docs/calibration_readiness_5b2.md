# Phase 5B.2 | Proposed calibration research design

**Conditional feasibility for the experimental population only.** No calibration model was trained. The original seven-year population still lacks adequate separated development support. Historical expansion changes recipient definitions and the score distribution. Never transfer its calibration coefficients to the canonical model without separate evidence.

|Stage|Origins|Rows|Companies|Positive|Assumed negative|Repeating firms within stage|Latest maturity|
|---|---|---:|---:|---:|---:|---:|---|
|Base training|Jan 2007–Jun 2009|3,551|1,320|2,986|565|658|Dec 2011|
|Out-of-time calibration|Jan 2012–Dec 2014|3,148|1,372|2,343|805|583|Jun 2017|
|Later development evaluation|Jul 2017–Dec 2018|1,814|1,032|1,399|415|316|Jun 2021|

Use one frozen estimator and preprocessing fit throughout. Do not concatenate scores from different expanding vintages as though they were from that estimator. Exclude July 2009 through December 2011 and January 2015 through June 2017 from supervised transitions. Maturity precedes the next stage's first prediction. The second evaluation boundary comes before the sealed period. The later period has already informed model research and cannot deliver a pristine independent test.

|Population|Stage|Months|Unique firms|Hits|Assumed negatives|Within-stage repeat firms|Firms in earlier stages|
|---|---|---:|---:|---:|---:|---:|---:|
|Discovery|Base|30|694|434|260|0|0|
|Discovery|Calibration|36|487|232|255|0|0|
|Discovery|Evaluation|18|385|182|203|0|0|
|Monitoring|Base|30|723|697|300|178|0|
|Monitoring|Calibration|36|800|546|444|139|120|
|Monitoring|Evaluation|18|583|383|281|64|88|

Hits and negatives are observations. First appearances are disjoint across stages. Monitoring retains repeated recipients and overlapping outcomes within periods. Report both clustered and whole-month-block uncertainty, with a separate unseen-firm check. Do not treat monthly company scores as independent events.

## Phase 5B.3 proposal, subject to approval

1. Freeze the windows and model versions above. Audit historical identifier availability and remove any cases with disputed identity from a prespecified sensitivity. Preserve canonical and experimental population names.
2. Compare raw M3/M5 and M20 probabilities. Retain M22 as a monitoring sensitivity. Recreate the January 2012 fit once per estimator for later frozen predictions. Test an intercept correction first. Test Platt as a second prespecified method only with finite score spread and a positive direction in calibration. Do not reverse rankings based on the later assessment.
3. Defer beta calibration pending evidence of adequate tail support and reproducible asymmetric errors. Defer isotonic because 36 correlated months and limited distinct score support make flexible step estimates unstable. The frequency baseline is constant on first appearances.
4. Compare unchanged and adjusted predictions on the same later companies. Report Brier, log loss, diagnostic intercept and slope, reliability with counts, worst-period behavior, monthly lift and monitoring coverage. Compare first appearances separately from monitoring. Evaluate calendar shocks, especially 2018. A monotone transformation cannot fix a ranking reversal.
5. Retain the original benchmark. The calibration exercise can validate implementation and characterize transport risk. It cannot authorize operational probabilities, final test inspection or promotion.

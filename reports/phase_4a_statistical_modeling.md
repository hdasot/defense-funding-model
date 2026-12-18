# Phase 4A | What company history predicts

**Retrospective research only.** Company history improves forecasts of a publicly recorded standard Defense SBIR Phase II within 24 months of a Phase I origin. Evidence for identifying promising companies at their first eligible appearance is weak. The event can involve any project at the firm. It establishes neither investment returns nor project transition.

## Development comparison

Trained on 4,081 January 2011–June 2014 origins and assessed on 2,235 January 2017–December 2018 origins from 1,185 firms. The 1,795 reserved test observations were excluded from modeling. Validation informed tuning. All numbers below are development estimates.

All main rows train on 4,081 origins and assess 2,235. Firm-weighted metrics except monthly top-decile lift. Fit and warm single-row latency in ms, batch throughput in rows/s, cumulative process peak in MiB and pipeline size in KiB. M1 uses experience, M1freq also uses II count. M2 is diagnostic.

|Model|Inputs|Fit weights|C / L1|Brier|Loss|ROC|AP|Slope|ECE|Emerging Brier|Lift|Fit ms|P50|P95|Rows/s|Peak|KiB|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|M0|0|firm|-|0.23538|0.6637|0.500|0.627|NA|0.040|0.2567|1.000|1.24|0.0004|0.0006|9469667|281|0.24|
|M1|1|firm|-|0.22387|0.6395|0.619|0.693|1.375|0.043|0.2501|1.120|2.92|0.0005|0.0006|7564279|281|0.31|
|M1freq|2|firm|-|0.22040|0.6291|0.644|0.731|0.875|0.028|0.2501|1.233|16.72|0.0024|0.0027|525431|281|0.42|
|M2|16|row|inf/0|0.20795|0.5949|0.681|0.806|0.928|0.022|0.2380|1.298|21.05|3.5599|6.3282|188811|281|2.67|
|M3|16|row|0.01/0|0.20637|0.5926|0.688|0.808|0.999|0.017|0.2382|1.298|14.07|3.3446|4.2310|199132|281|2.67|
|M4|21|row|0.001/0|0.21395|0.6110|0.697|0.808|1.22|0.081|0.2481|1.298|12.56|3.4122|5.0176|168079|281|2.95|
|M5|26|row|1/0.5|0.20556|0.5885|0.692|0.814|1.025|0.031|0.2371|1.298|386.30|3.4265|5.1234|171037|281|3.30|
|M6|31|row|0.1/0.5|0.20604|0.5903|0.699|0.815|1.035|0.034|0.2390|1.298|98.64|3.6938|5.1458|168384|281|3.59|

The [complete tables](phase_4a_tables.md) include subgroup counts, ablations and coefficients. The [appendix](phase_4a_appendix.md) gives screening cutoffs, calibration counts and intervals, weighting comparisons and batch timings. See [methods](../docs/modeling_methodology.md), [metrics](../docs/model_evaluation_metrics.md) and [timing protocol](../docs/model_benchmarking_protocol.md).

![Development comparisons](figures/validation.svg)

## Screening audit

The [policy comparison](company_screening.md) gives monthly precision, lift, recall, coverage, selection concentration and conditional pooled intervals for all, emerging and established groups. Always rank within month before examining results. A one-time pick bans future selections while allowing a firm to accumulate history before selection. A first-appearance rule removes that option.

* Overall M5 selected 236 of 2,235 company-months, all positive. There were no split boundary ties. These picks represented 37 firms and 172 distinct earliest follow-ons. Overlapping windows reused a first event 64 extra times, up to seven selections per event. Five firms occupied 39% of slots. A bootstrap resampling exclusively observed hits cannot infer a future zero error rate.
* Emerging M5 had 608 observations from 529 firms. The ceiling rule produced 70 slots. One monthly cutoff split a tie. Exact proportional allocation gave 61.667 expected hits, or 88.10% pooled. The original 87.85% is the equally weighted average of 24 monthly fractions. In the first seeded allocation 43 distinct first events accounted for 61 hits. Tie handling affects individual lists. Established firms occupied 174 slots in their separate screen, spanning 28 firms and 137 first events.
* With a single pick per emerging firm, 70 distinct companies were selected at 83.9% mean precision. A one-year cooldown reached 69 at 85.3%. At each firm's first validation appearance precision fell to 62.2%. Restricting to first eligible origins across covered history left 465 emerging candidates and 56 picks with 48.4% mean precision, 1.071× lift and 14.3% recall. Pooled precision was 52.0% with a conditional 95% interval of 35.7–67.9%. First-ever means earliest eligible under coverage beginning 2011, not legal founding or first award in existence.
* The original overall result rewards repeated exposure to frequent recipients. A firm can have extensive activity before its first II. Even among emerging recipients, the model has little evidence to work with on first contact. On 454 emerging observations with no recorded branch history, M5 Brier was 0.2485 against 0.2498 for M1freq.
* Independent checks reconstructed every monthly top-decile boundary from sorted scores and recomputed positives from award offsets. All original monthly precisions matched. First award dates were strictly after origin and inside the horizon. Recomputing 26 company features with history truncated before each origin reproduced all 8,120 distinct development rows. The fixed frame still assumes timely triggers and reflects retrospective identity screening, revisions and outcome resolution. A live screen cannot assume future eligibility. No label enters the ranking rule, which uses only visible features and earlier appearances or picks within that frame.

## Strength of evidence

M1freq is the strongest historical baseline. The lowest fixed firm-weighted Brier belongs to M5, a row-trained elastic net. Its 95% firm bootstrap interval is 0.1973–0.2135. Paired M5 minus M1freq was −0.01484 (−0.01949 to −0.01022), improving in each half-year block. The emerging difference interval was −0.01920 to −0.00699. Among 823 unseen observations M5 scored 0.2328 versus 0.2484, with paired interval −0.02171 to −0.00940. M5 ROC-AUC was 0.607 unseen, 0.574 emerging and 0.704 established. Only 15 histories were unknown.

First validation row per firm reduced overlap and gave 0.2102 versus 0.2224. First eligible across coverage reduced the gap to 0.2468 versus 0.2506 on 528 rows. Excluding the highest-volume 1% of training firms gave M5 0.2084. Annual expanding assessments for 2016, 2017 and 2018 gave M5 0.1823, 0.1947 and 0.1840 against 0.1949, 0.2084 and 0.2018 for M1freq. Annual weights and configurations differ from the fixed comparison. These folds overlap. Bootstrap bounds condition on selected models and omit regime shifts.

M5 minus M3 was −0.00081 (−0.00318 to +0.00146). Favor M3 as the efficient reference. Its calibration slope was 0.9995 and ECE 0.0168 versus 1.0255 and 0.0306 for M5. M5 mean probability 62.85% was close to firm prevalence 62.74%. Row prevalence was 77.05%. Firm-balanced fitting raised best M5 Brier to 0.2077. M3 with interactions gave 0.20649. Separate emerging and established fits gave 0.23916 and 0.18052. No clear subgroup winner emerged.

M5 retained 33 nonzero transformed terms. Prior II count and prior-year volume had standardized coefficients +1.405 and +1.360. Decayed II count was −0.792 conditional on those totals. The I count changed sign or shrank to zero across rolling runs. Correlated inputs and missing flags limit attribution. M2 converged with rank 20 of 24 and condition number about 1.28e17. Its coefficients are unreliable. Two firm-weighted SAGA fits at C=10 and L1 fraction 0.5 failed convergence and were excluded.

## Economic and reporting sensitivity

M4 minus M3 was +0.00758 (95% paired interval +0.0020 to +0.0130). M6 minus M5 was +0.00048 (−0.00118 to +0.00219). Holding regularization fixed at the respective company-only choices gave 0.21902 and 0.22211 with economics. Monthly rates ranged from 0.066–0.183% in training versus 0.540–2.198% in validation. Extrapolation is a material risk across only 66 economic months. The matched nominal and real additions yielded 0.20619 and 0.20628. Defer further national variables.

|Extra months|M5 retrained|M5 fixed|Fixed ECE|Mean absolute probability shift|Monthly rank correlation|
|---|---|---|---|---|---|
|0|0.20556|0.20556|0.0306|0|1|
|1|0.20646|0.20659|0.0310|0.0121|0.988|
|3|0.20672|0.20635|0.0353|0.0255|0.971|
|6|0.20884|0.20764|0.0388|0.0352|0.949|

Delays assume a separate timely trigger feed. Mean funding missingness increased from 1,024 to 1,107 development rows at six months. Slow economics gave M6 0.21141 retrained and 0.20602 fixed. The M5 company-only scores are invariant to economic delay.

## Decision

Continue retrospective research with M3 as the simple statistical reference and M5 as challenger. Prioritize validation of first-appearance features and historical record availability before adding complexity. A bounded nonlinear comparison could be justified later against both references on prespecified screening policies. Public forecasting remains unsupported. No advanced models, production automation or deployment were initiated.

The 112 primary fits took 14.60 summed fit seconds, excluding secondary runs and scoring. The paired bootstrap took 0.056 seconds. No complete cold run was timed. One hundred thirty-three saved model streams passed structural checks. All 112 primary score vectors were reproduced from parameters. The original 105 tests and seven screening tests passed.

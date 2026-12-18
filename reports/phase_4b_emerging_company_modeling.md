# Phase 4B | Can research descriptions identify emerging recipients?

**No reliable incremental probability gain on first appearance.** Keep M5 as the reference. M10 merits further ranking research, but weak calibration and inconsistent performance across components rule out operational use. These estimates use development data for tuning and evaluation. The reserved test remains sealed.

## Principal comparison

Of 465 emerging companies at their first eligible origin in 2017–18, 219 had a recorded standard Phase II within 24 months (47.1%). The outcome covers any project at the firm. All models scored all 465 firms across 24 months. The top tenth selected 56 slots after monthly rounding. The benchmark is earliest eligible since January 2011, not actual company inception. The [tables](phase_4b_tables.md) include the complete comparisons, annual assessments, costs, populations and policy results.

![First appearance](figures/first_appearance.svg)

|Reference or candidate|Brier|ROC-AUC|Monthly precision|Monthly lift|Emerging once-only precision / lift|
|---|---:|---:|---:|---:|---:|
|M5 company history|0.24678|0.515|48.5%|1.071|83.9% / 1.662|
|M7 award and position|0.28403|0.566|57.3%|1.289|65.6% / 1.215|
|M8 masked TF-IDF|0.25971|0.562|42.5%|1.008|62.6% / 1.303|
|M9 latent text|0.25371|0.590|55.0%|1.271|58.3% / 1.113|
|M10 award and text|0.28154|0.568|63.4%|1.460|73.2% / 1.381|
|M11 history and context|0.25435|0.562|58.5%|1.382|78.8% / 1.618|
|M12 emerging specialist|0.25176|0.515|47.0%|0.894|73.1% / 1.427|
|M13 first specialist|0.24996|0.527|50.2%|0.968|53.8% / 1.003|

First-appearance columns use fractional ties, explaining the slight difference from Phase 4A simulated 48.4% M5 precision. Once-only permits later selection and uses 100 realized tie allocations among 529 emerging companies. M5 reached 70 distinct firms, M10 and M11 each 69. On first appearance M10 had 35 hits out of 56 (62.5% pooled) versus 29.32 expected for M5. The paired three-month block interval for the lift difference was −0.020 to +0.825. Differences of this size could reflect the particular months or tuning choices.

![Calibration and coverage](figures/research_validation.svg)

## What added information?

* A prevalence estimate from the 617 first-eligible emerging training firms (301 positive) scored 0.24944. Component rates shrunk by 20 prior observations scored 0.25157. M5 minus prevalence had a paired 95% Brier interval of −0.00566 to +0.00015. Early differentiation remains weak even for the best historical reference.
* Adding masked text to M7 reduced Brier by 0.00249 (paired interval −0.00454 to −0.00052). M10 still performed substantially worse than M5 (difference +0.03476, interval +0.01774 to +0.05228). M10's calibration slope was 0.099, ECE 0.207 and mean prediction 55.3%. Avoid using these scores as individual probabilities. M13 minus its structured comparator had an interval of −0.00076 to +0.00038.
* Adding external similarity to history, structure and writing measures improved 0.25615 to 0.25254 (difference interval −0.00612 to −0.00125). Adding density gave 0.25435. Adding mature peer estimates yielded 0.25208. Only 857 of 4,081 training rows had peer rates versus 2,214 of 2,235 validation rows. Missingness shifts limit interpretation. The annual 2016/17/18 M11 Briers were 0.2478/0.2554/0.2494 versus rolling M5 0.2538/0.2608/0.2524. The rolling reference uses a different fixed regularization and weighting than the tuned fixed M5. The assessments overlap.
* On all 608 emerging rows M5 scored 0.2371 versus 0.2443 for M11. Among 823 rows at firms absent from training M5 scored 0.2328 versus 0.2391. For established firms M5 scored 0.1789 versus 0.1799. The 452 emerging rows with zero recorded I, II and direct II counts differ from the earlier missing-branch subset.
* All primary candidates had topic codes disjoint from training. Among 176 with low or unavailable similarity M5 scored 0.2481 versus M11 0.2620. M10 improved over M5 on Army origins (0.2238 versus 0.2542, n=90) but deteriorated on Air Force origins (0.3330 versus 0.2493, n=154). Separate exploratory comparisons do not establish component effects.

## Text evidence and risks

Each fixed company-month had at least one usable title, abstract, topic and solicitation. Training/validation median abstract length was 194/174 words and P90 fell from 412 to 236. The 2017 median was 162 versus 182 in 2018. There were 492/335 repeated normalized titles beyond first occurrences and no repeated normalized pooled abstracts within either block. Only one query across the fixed training and validation blocks exceeded 0.90 external similarity after duplicate exclusions. This is not an exhaustive plagiarism audit.

Planning markers appeared in 3,726/1,867 documents. Fourteen potential completed-outcome phrases included earlier portfolio totals and planned future completion. Later years occurred in 34/6 and administrative language in 30/12. Flags overlap. The strict mask zeroed 75/21 rows without losing candidates. No verified future funding disclosure was established. Exact release time and later descriptions cannot be reconstructed. Strict name removal changed 1,813/962 single-award descriptions. Unmasked strict and lighter cleaning scored 0.25985 and 0.25976. Removing any Phase II mention scored 0.26206. Title-only 0.26337, abstract-only 0.26011. No evidence that anonymization alone explains these results. Dropping flagged or high-similarity primary rows left 461 candidates and the same broad conclusion.

In the pooled TF-IDF model at C=0.1, data and algorithms had positive weights and will be negative weights across annual fits. These are broad technical and writing conventions. In M10 reported award size had coefficients +0.47 to +0.49 across annual folds. The primary median rose from $100,000 to $129,917. Removing the entire amount and position block improved M7 from 0.28403 to 0.25773. Frozen training peers provided no validation 12- or 24-month price percentiles and only 224 for 36 months. This contrasts with 3,739/3,784/3,784 training values. The mean nearest-neighbor coefficient was small and positive across M11 folds, while peak similarity changed sign. No causal interpretation is warranted.

## Cost and limitations

Source validation and cleaning took 17.07 seconds. Fixed peer generation took 100.14 seconds. The annual indexes took 42.37, 62.89 and 116.54 seconds. The fixed feature blocks summed to 34.30 seconds including reuse overhead. Combined masked TF-IDF took 6.36 seconds including 0.76 seconds for validation transform. It used 5,000 terms and produced 21 empty validation vectors. Title and abstract vectors had 13 and four respectively. SVD 25/50 captured 7.76%/11.88% variance. Annual 25-component shares ranged from 7.63% to 7.97%. Among the largest absolute SVD loadings, axis one included for, in and will. Axis two included data, power, high and information. Axis four included phase II and we will. These axes mix technical content with boilerplate. Peak process usage reached 675 MiB. Local artifacts occupied about 158 MB before the checksum inventory. Cache hits avoid repeated fits.

A three-month historical company delay shifted M11 Brier to 0.25420. Without text and peer features history plus current structure gave 0.26045. Delay scenarios assume timely trigger information. No exact publication ledger exists. Character grams, vector averaging, external language detection, inflation-adjusted peer distributions and clustering were deferred to limit multiple comparisons and avoid unstable categories. The locked bank prevents estimating current government demand reliably. Costs exclude rebuilding peer indexes at inference. No additional public file is required to reproduce this work with the existing snapshots.

**Next decision.** Keep the final test closed. Prioritize dated award releases, less revision-sensitive award fields and a frozen prospective screening protocol. A future comparison should isolate calendar and component drift and test ranking separately from calibration. Avoid additional tuning against these same 56 selections. No nonlinear model, deployment or operational score was produced.

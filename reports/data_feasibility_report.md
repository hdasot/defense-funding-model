# Can public awards identify a Defense SBIR transition?

**Decision · CONDITIONAL GO for linkage validation only | 16 December 2026**

The records contain a credible project signal. They do not yet establish how often a true transition is missed. Training now would risk predicting documentation quality. Keep the project objective and the provisional 24-month horizon. Do not publish probabilities until both links and non-events survive independent review.

## Source and acquisition

Reviewed the [SBA portfolio](https://www.sbir.gov/awards), [resources](https://www.sbir.gov/data-resources), [dictionary](https://www.sbir.gov/data-resources/data-dictionary) and [API](https://www.sbir.gov/api) on 16 December 2026. Downloaded the monthly [full CSV](https://data.www.sbir.gov/mod_awarddatapublic/award_data.csv) through Chrome that day. SHA-256 **6d764c4c0193ca9a557de600571695f8290a771bad8582db1e838827d642161a**. The search export caps results at 10,000. The agency and year API queries support spot checks, but the documented award fields lack a reliable modification cursor. Monthly full comparisons capture corrections to older awards. The portfolio uses Department of War while this CSV uses Department of Defense. Reconcile aliases and schema before each refresh.

The local loader preserved the original, validated headers and row widths, trimmed whitespace, converted blanks to null, retained identifier strings and parsed ISO dates. The Parquet output contains standard Defense SBIR phases only. Its metadata row count and both diagnostic reads succeeded. Direct HTTP ingestion remains untested due to shell DNS restrictions.

## Population and quality

219,784 source records include 105,822 Defense awards. Of these 94,250 are SBIR, including 61,871 I, 29,771 standard II and 2,608 explicitly direct II. Standard II falls to 29,768 after three repeated full rows. All following profiles use 91,639 retained awards unless stated otherwise. Award FY spans 1983–2026. Nonblank performance starts span 1989-04-18 through 2026-01-23. FY2026 is sparse. Do not infer a complete reporting cutoff from the latest date.

|Phase|Min USD|Q1|Median|Q3|Max|
|---|---:|---:|---:|---:|---:|
|I|0|69,377|98,971|111,464|1,567,361|
|II|0|637,873.25|749,823|999,962|59,999,818|

Investigate zeros, extreme values, amendments and nominal-dollar drift before regression. All nonblank start/end strings parsed, but 73 ends precede starts. FY1985 contains a populated start despite no start before 1989. Audit fiscal-year conflicts. Start and topic missingness drops sharply in FY2004. Use FY2011–2022 as an initial review cohort with FY2004–10 as sensitivity data. Check individual dates and reporting maturity separately. No era has verified label quality yet.

**Identity.** 7,016 distinct nonblank UEIs and 8,907 DUNS reduce to 6,976 and 8,744 after requiring 12 uppercase alphanumerics or nine digits respectively and rejecting single-character repeats. These are identifier counts, not a deduplicated company census. 12,126 rows lack either usable ID. Six usable DUNS map to multiple usable UEIs, none in reverse. DUNS blank rates rise from 1% in FY2022 to 13.87% in FY2025. Historical UEIs may be backfilled. Build effective-dated bridges from corroborated co-occurrences, check mergers and successor entities, and use punctuation-normalized names only to retrieve candidates. Contract numbers have 1,800 repeated occurrences beyond first among nonblanks.

## Two independent linkage screens

The dictionary ties tracking numbers to Phase I submission and describes uniqueness. It supplies no general cross-phase parent guarantee. No dedicated parent field appears in this export. Across retained rows 45,846 exact tracking numbers occur once, 22,498 twice, 261 three times and three four times. Of the two-row groups, 22,468 contain one of each phase. Normalized company agrees in 22,327, branch in 22,118, title in 17,345 and nonempty topic in 11,545. A screened company ID overlaps in 19,305. Missing fields contribute to nonagreement.

**Screen A.** Among 32,498 dated Phase I starts through December 2022, seek a later standard II within 36 calendar months with a shared screened identifier and normalized nonempty topic. Reject conflicting co-present IDs. Require uniqueness in both directions across the dated file. 14,263 have a candidate, 570 face competition and 13,693 have a reciprocal singleton. Requiring identical nonblank branch and punctuation-insensitive title leaves 10,081 (31.0%). Of these 7,737 agree on normalized tracking number, 9,017 on solicitation, 6,504 on PI and only 277 on contract. Median gap is 448 days. These are candidate yields, never precision, recall or conversion rates.

**Screen B.** Of the exact one-per-phase tracking pairs, 10,960 have both dates and an eligible Phase I date. 414 fall outside the positive 36-month interval. Requiring shared screened ID, branch and normalized topic within that interval yields 10,227. This separate diagnostic allows a conflicting secondary ID and changed title, so review both. Median abstract token Jaccard similarity is about 0.308 for 7,789 title agreements and 0.236 for 2,438 changed titles. Boilerplate and terminology changes limit this measure. Do not add the two overlapping screens.

|Months|A cumulative candidates|B cumulative candidates|
|---:|---:|---:|
|12|2,270|2,591|
|18|7,549|7,754|
|24|9,375|9,495|
|30|9,935|10,052|
|36|10,081|10,227|

24 months captures 93.0% and 92.8% respectively of candidates found by 36 months. This comparison conditions on observed links and truncates longer gaps. Recheck on validated cohorts including longer follow-up. The cutoff allows nominal follow-up through 2025 but cannot guarantee reporting completeness.

### Examples from the snapshot

- FTL Labs, N224-129-0066. Navy contracts N68335-23-C-0174 and N68335-24-C-0278 have starts 2022-12-28 and 2024-07-22. Title punctuation changes. Strong inference pending source confirmation.
- Infinity Labs, F222-0002-0358. The long Phase I title becomes BIOptIC in Phase II. Exact title matching misses this plausible pair.
- Systems Definition, FX192-SO1-0059. One 2019 start precedes both a 2020 Phase II and a 2022 TACFI proposal record. Choosing the later record could reverse the 24-month decision. Check supplements, extensions and sequential awards before choosing the first qualifying transition.

These purposive examples illustrate failure modes. The screens cover the eligible population, but no representative independently adjudicated sample exists yet.

## Rules to validate before labeling

1. **Confirmed** requires an official project-specific cross-reference naming both awards, with chronology and award type reconciled.
2. **High-confidence inference** requires reciprocal uniqueness, shared tracking number, consistent identity, topic, component and timing plus corroborating title or substantive text. Check solicitation and PI for contradictions. Neither screen alone qualifies.
3. **Ambiguous** includes competing projects, generic open topics, conflicting IDs, company changes, uncertain direct awards and later modifications. Review the full project history across branches and programs without pooling SBIR and STTR.
4. **Unmatched** means no defensible link. Search for renamed firms, missing IDs and alternate agency records. Preserve unknown status.
5. **Unsuitable** includes unresolved dates, broken records and unobservable histories. Separate temporary censoring from permanent exclusions.

Draw a probability sample stratified by year, component, company award volume, identifier era, screen agreement, competition and no candidate. Have two reviewers independently trace original agency notices and contracts, reconcile disagreements, record evidence and unresolved cases. Weight back to population shares and compute company-clustered intervals. Audit missed positives independently of candidate retrieval. Compare inclusion by firm age and size to detect survivorship and selection bias.

## Target, timing and leakage

At the actual Phase I award date t, predict first corresponding Phase II award in (t, t + 24 calendar months]. SBA Proposal Award Date means first performance day. Notification is selection. Verify signed dates against agency documents before claiming award-date predictions. Performance-to-performance is a distinct fallback requiring approval. If linkage fails, consider a company-level probability of any new standard Defense SBIR II within 24 months, explicitly a different question.

Require a mature reporting cutoff per component based on observed backfills across snapshots. A zero also requires defensible search coverage and resolved identity. Otherwise retain unknown or right-censored status. Missing historical links are measurement error, which ordinary survival censoring cannot cure. Measure prevalence only after this audit.

Freeze event date and first-public date separately. Allow only data demonstrably public by t. Potential inputs include prepublished topic, solicitation and component, and prior public awards with mature outcomes. Exclude revised amounts, final dates, future awards, current company profiles and backfilled IDs. Verify vintage of size, location, PI, title and abstract before use. Research keywords are absent in this file. Historical snapshots are needed to establish availability. If the award itself appears late, disclose delayed scoring and freeze the information set at t.

## Future modeling and operations

After approval and label validation, compare past-only overall and component conversion rates against logistic and regularized logistic regression. Test XGBoost only for incremental benefit. Fit text vocabularies, imputers and calibration inside chronological folds. Use expanding windows, with training outcomes fully observable before each validation origin and a final untouched later test. Report repeat and unseen firms separately, group related projects, and evaluate a company-disjoint sensitivity split. Compare PR-AUC against prevalence alongside ROC-AUC, Brier score, log loss and reliability curves. Bootstrap by company. Check subgroup calibration and drift before promotion.

For time, assess survival assumptions, concordance and horizon calibration. For amount, define initial funding consistently, evaluate conditional MAE and RMSE and multiply the conditional mean by calibrated event probability for expected dollars. SHAP describes model behavior only. Comparable histories must predate scoring.

Monthly standard public Actions jobs could fetch, hash, validate, deduplicate, score, monitor matured cohorts and atomically publish a compact static snapshot with last-success date. Fail closed on schema drift, anomalous counts, missing inputs or broken checks. Notify maintainers and keep the previous release. Quarterly challengers require reproducible backtests and paired uncertainty analysis against baseline and incumbent before promotion. No schedules enabled.

[Actions limits](https://docs.github.com/en/actions/reference/limits) include six hours per hosted job. [Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) include 1 GB published and 100 GB monthly soft bandwidth. Benchmark peak memory, chunk ingestion if needed and keep full history outside Git. Avoid paid runners and billable storage. Retain local immutable snapshots and plan durable vintage storage before relying on ephemeral runners. Zero recurring cost remains a design constraint, not a verified deployment result.

## Statistical appendix

Blank percentages exclude nonblank placeholders. Annual counts combine standard phases. Source agencies precede filtering. Component counts follow deduplication.

|Agency|Rows|
|---|---|
|Department of Commerce|1916|
|National Science Foundation|15691|
|Environmental Protection Agency|2060|
|Department of Defense|105822|
|Department of Energy|16611|
|Department of Health and Human Services|49834|
|National Aeronautics and Space Administration|19485|
|Department of Transportation|1324|
|Department of Homeland Security|1190|
|Department of Agriculture|4212|
|Department of Education|1456|
|Nuclear Regulatory Commission|168|
|Department of the Interior|15|

|Component|Rows|
|---|---|
|Air Force|29174|
|Navy|24731|
|Army|17683|
|Missile Defense Agency|8023|
|Defense Advanced Research Projects Agency|5894|
|Defense Health Agency|1132|
|Defense Threat Reduction Agency|1021|
|Special Operations Command|974|
|Office for Chemical and Biological Defense|854|
|Office of the Secretary of Defense|829|
|Defense Logistics Agency|624|
|None|262|
|National Geospatial-Intelligence Agency|227|
|Defense Microelectronics Activity|120|
|Strategic Capabilities Office|55|
|Space Development Agency|36|

|Field|Blank %|
|---|---|
|Company|0.0|
|Award Title|0.0|
|Agency|0.0|
|Branch|0.29|
|Phase|0.0|
|Program|0.0|
|Agency Tracking Number|0.0|
|Contract|25.48|
|Proposal Award Date|38.76|
|Contract End Date|43.7|
|Solicitation Number|39.02|
|Solicitation Year|38.89|
|Solicitation Close Date|62.47|
|Proposal Receipt Date|73.53|
|Date of Notification|61.93|
|Topic Code|38.73|
|Award Year|0.0|
|Award Amount|0.0|
|UEI|24.59|
|Duns|13.78|
|HUBZone Owned|0.0|
|Socially and Economically Disadvantaged|0.0|
|Woman Owned|0.0|
|Number Employees|4.85|
|Company Website|37.07|
|Address1|0.03|
|Address2|86.55|
|City|0.0|
|State|0.0|
|Zip|0.02|
|Abstract|0.0|
|Contact Name|80.04|
|Contact Title|92.38|
|Contact Phone|81.79|
|Contact Email|80.02|
|PI Name|0.95|
|PI Title|44.19|
|PI Phone|0.02|
|PI Email|28.44|
|RI Name|92.41|
|RI POC Name|100.0|
|RI POC Phone|100.0|

|FY|Rows|Start blank %|Topic blank %|UEI blank %|DUNS blank %|
|---|---|---|---|---|---|
|1983|284|100.0|100.0|72.54|64.79|
|1984|460|100.0|100.0|75.22|65.87|
|1985|719|99.86|99.86|75.94|68.15|
|1986|1182|100.0|100.0|75.21|66.33|
|1987|1462|100.0|100.0|72.3|62.59|
|1988|1297|99.92|99.92|70.86|59.29|
|1989|1272|100.0|100.0|67.69|58.33|
|1990|1550|100.0|100.0|67.55|54.65|
|1991|1574|99.94|99.94|63.91|52.03|
|1992|1511|100.0|100.0|58.64|43.35|
|1993|1803|100.0|99.94|57.85|42.48|
|1994|1801|99.94|100.0|59.02|43.2|
|1995|1821|100.0|100.0|56.07|39.26|
|1996|1976|100.0|100.0|55.26|35.83|
|1997|2157|100.0|100.0|49.98|30.83|
|1998|1935|99.9|99.9|46.41|24.96|
|1999|1948|99.9|99.74|40.97|17.81|
|2000|1996|100.0|100.0|37.42|6.56|
|2001|2303|100.0|100.0|32.78|5.47|
|2002|2981|100.0|100.0|31.63|4.06|
|2003|3395|99.94|99.88|30.4|4.62|
|2004|3249|0.28|0.28|26.75|2.68|
|2005|3362|0.71|0.71|25.13|2.56|
|2006|3035|0.1|0.1|19.93|1.85|
|2007|2855|0.25|0.25|16.57|1.54|
|2008|2912|0.41|0.41|13.22|0.96|
|2009|2970|0.71|0.71|11.18|0.61|
|2010|3160|0.79|0.0|9.91|0.66|
|2011|2745|0.0|0.0|8.12|0.11|
|2012|2591|0.0|0.0|5.36|0.27|
|2013|2123|0.0|0.0|2.87|0.09|
|2014|1985|0.0|0.0|1.41|0.3|
|2015|1916|0.26|0.0|0.47|0.26|
|2016|1934|0.0|0.0|0.36|0.57|
|2017|2397|0.0|0.0|0.38|0.46|
|2018|1947|0.0|0.0|0.05|0.41|
|2019|3008|0.0|0.0|0.1|1.06|
|2020|3142|0.0|0.0|0.1|1.02|
|2021|2438|0.0|0.0|0.0|1.31|
|2022|2099|0.0|0.0|0.0|1.0|
|2023|2013|0.0|0.0|0.0|5.51|
|2024|2291|0.0|0.0|0.0|9.38|
|2025|1925|0.0|0.0|0.0|13.87|
|2026|115|0.0|0.0|0.0|15.65|

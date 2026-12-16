# Phase 2A | Defense SBIR project linkage

**CONDITIONAL GO for Phase 2B independent review. Hold modeling and labels.** The conservative rules respond strongly to administrative practices and how many projects a firm runs. Treating unresolved records as failures would encode those differences directly into the target.

## Provenance and regression

16 December 2026 • rule 2a.1 • source SHA-256 6d764c4c0193ca9a557de600571695f8290a771bad8582db1e838827d642161a. Reused the [Phase 1](data_feasibility_report.md) CSV and Parquet without refreshing. Source manifest shows 94,250 Defense SBIR rows, 61,871 I, 29,771 standard II and 2,608 direct II. The latter stay out of transition discovery. Three repeated rows removed in Phase 1 leave 91,639. Reproduced 22,468 one-per-phase tracking groups, A 10,081 (median 448 days, 9,375 through 24 months), B 10,227 (9,495 through 24 months). No discrepancies in those checks. Both use the same government snapshot and overlapping fields. Agreement is not independent validation.

## Company evidence

68,930 rows use UEI, 10,428 DUNS and zero rely on DUNS-only bridge substitution. 79,358 supported rows yield 9,298 proposed entity keys. 171 records are quarantined and 12,110 lack a screened ID. No independently confirmed identities. These are provisional administrative groupings. The new screen uppercases UEIs and excludes additional placeholders, unlike the earlier diagnostics. Company names appear unusually stable within assigned entities. This could reflect backfilling. Among tracking-agreeing pairs 162 have different normalized company strings. No documented legal succession is inferred.

## Discovery and competing explanations

132,711 distinct pairs, including all original-screen edges without rescue. 853 Phase II title lookups hit the oversized block safeguard. The union contains 35,195 undated pairs, 23,344 with nonpositive gaps and 14,075 beyond 36 months (574 tracking agreements). Late pairs and undated pairs remain available for review. Across all routes, 9,156 disagree on company name, 102,846 disagree on title, 6,929 lack both comparable ID types. These counts include unrelated projects. Of 2,431 strong inferences, 483 differ on title. No confirmed edges.

|Original membership|Pairs|Strong|Ambiguous|Review|ID conflict|Insufficient|Chronology contradicted|
|---|---:|---:|---:|---:|---:|---:|---:|
|Both|7,636|1,835|5,608|149|20|24|0|
|Only A|2,445|1|1,789|648|1|6|0|
|Only B|2,591|377|1,893|314|4|3|0|
|Neither, all years|120,039|218|52,999|929|8,760|33,789|23,344|
|All|132,711|2,431|62,289|2,040|8,785|33,822|23,344|

**Comparable discovery window.** Among 57,790 pairs with Phase I starts through 2022 and positive gaps up to 36 months, 45,118 were outside the original union. Just one additional strong edge emerged. The rest comprised 38,231 ambiguous, 6,230 conflicts, 573 review and 83 insufficient. Wider blocking primarily adds review burden. None of the original union was rejected for chronology, but 25 had ID conflict flags. A candidate category is never a funding outcome.

**Sensitivity.** Dropping just one gate in otherwise eligible singleton reviews adds 709 for the tracking/reference requirement, 370 for title/PI continuity, 28 for component, 19 for identity and two for topic. Only seven strong edges retain an explicit contract reference route if tracking evidence is removed. These are fixed-graph comparisons. Title alone retrieves 8,720 pairs and tracking alone 956. Removing the competition veto entirely would add 7,693 ambiguous edges meeting the remaining gates. Restricting competitors to tracking, exact normalized title or explicit reference yields 9,391 strong candidates instead of 2,431. This alternative is unvalidated. Weak retrieval routes currently veto plausible matches, including across distant years.

**Special records.** 1,309 pairs share contract strings. Title flags touch 136 distinct candidate Phase II records across 404 pairs, including sequential, TACFI, STRATFI, extension, supplemental, modification, Phase IIB and possible direct wording. These lexical signals can be false alarms. No second award automatically qualifies as another transition.

### Traceable cases

- FTL Labs N68335-23-C-0174 to N68335-24-C-0278 has strong surface continuity but two possible edges at each endpoint. This is a possible missed match from overly broad competition.
- Infinity Labs FA8651-23-P-A010 to FA8651-24-C-B005 changes to an acronym. Other evidence retains the inference. Requiring the full title would lose it.
- Systems Definition FA8649-20-P-0105 has two possible follow-ons. FA8649-20-C-0114 is ambiguous and FA8650-22-C-1057 carries TACFI wording. Counting the later record as the initial transition could misdate the outcome.

## Selection and subgroup diagnostics

The denominator is 32,433 I records starting by 2022-12-31 after removing 65 reversed Phase I intervals from the original 32,498. Discovery measures any positive-gap edge within 36 months, including conflicts. Status is a project summary. Unresolved means anything short of strong inference for this diagnostic. Even strong inferences require validation. These are finite snapshot descriptions, with no sampling error for the enumerated rows. Linkage error and uncertain dates remain unquantified. No rates below estimate conversion or discrimination.

FY2011–22 contains 17,899 eligible projects. Compare FY2004–10 (14,112) and 420 later fiscal records whose performance starts already met the date cutoff. Only two pre-2004 records qualified. Fiscal year and performance date can disagree. All 25,738 Phase I records missing topic also lack start, so the dated analysis cannot estimate their retrieval rate. Retain these for project review. No validated research taxonomy exists in this export. Topic availability is not a research field. All retained records share one agency.

**Branch dependence.** Within FY2011–22 original Screen A, normalized tracking agrees for 0/886 Army, 1,323/1,346 Navy and 1,493/1,515 Air Force pairs. Zero strong Army project inferences in the core population is a rule failure risk. Investigate component-specific identifiers, amendments and award references before accepting an anchor standard.

**Selection.** Requiring both screened IDs, topic, contract, solicitation and PI removes 512 core projects. Their retrieval rate is 37.11% versus 70.92% for complete records. At least five Phase I awards per assigned entity per fiscal year is a provisional workload proxy, not exact overlap. Ambiguity reaches 82.57% in this group versus 41.77% elsewhere. First means earliest observed dated Phase I within a proposed entity, including ties. Changed-title and name indicators use downstream tracking pairs, not verified changes. Sparse cells are especially unstable. The local groups.csv includes full candidate-count histograms.

## Time and uncertainty

Across 61,871 projects, 17,371 have no candidate and 19,033 have only outside-window or undated/reversed retrievals. Within 36 months, 2,396 are strong, 19,327 ambiguous, 2,307 conflict, 1,396 review and 41 insufficient. Strong edge timing partitions into 752 through 12 months, 1,098 more through 18, 395 through 24, 124 through 30, 27 through 36 and 35 later. Selection depends on the search method. Keep 24 months provisional and 36 for sensitivity.

|Months|Missing or unreliable proxy|Insufficient elapsed time|Elapsed but reporting uncertain|
|---|---:|---:|---:|
|12|25,806|4|36,061|
|18|25,806|554|35,511|
|24|25,806|1,018|35,047|
|30|25,806|1,702|34,363|
|36|25,806|2,342|33,723|

No verified reporting watermark exists. Performance starts do not establish award dates or publication. Historical as-of reconstruction remains unproven. The [temporal policy](../docs/temporal_integrity.md) and [registry](../docs/feature_availability_registry.md) keep all historical fields out of predictive inputs pending independent provenance.

## Validation handoff and resources

Two blinded 500-case validation frames include 150 strong draws each, plus separate 100-case pilots each. The project frame spans 11 branch values and includes 101 no-candidate projects, 111 outside/undated, 115 ambiguous, 13 conflict, eight review and two insufficient alongside strong cases. It includes 52 original-screen disagreements, 61 missing-ID projects, 68 busy firms' projects, 63 title-change signals and one possible name change. Pair draws span 13 branch values. Rare name changes require targeted supplemental review before subgroup inference. No case was adjudicated. See the [sampling plan](../docs/independent_validation_plan.md).

Windows Python 3.12 benchmark from local Parquet including CSV hash check, screen regression, linkage, sample generation and diagnostics took 42.84 seconds with 1,306 MiB peak process working set before additional summary counters. Input Parquet 47.0 MB. Crosswalk and pair evidence together about 5.7 MB compressed. This is one local measurement, excluding network ingestion. No additional dependencies or paid services.

Prioritize independent traces of missed outcomes, Army identifiers and weak competitors. Lock validation cases before pilot work. Do not select a rule by the number of edges it produces.

## Subgroup appendix

All rates in percent. Rows without core prefix cover eligible starts through 2022. Core rows restrict FY to 2011–22. ID conflict refers to the Phase I crosswalk, not every rejected pair.

|Axis|Group|N|Any|Strong|Ambiguous|Unresolved|No ID|ID conflict|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|all|dated|32433|73.98|6.83|56.31|93.17|0.7|0.15|
|core_agency|Department of Defense|17899|69.95|5.24|52.8|94.76|0.08|0.15|
|core_all|dated|17899|69.95|5.24|52.8|94.76|0.08|0.15|
|core_amount|100-150k|9385|74.68|4.85|57.76|95.15|0.07|0.14|
|core_amount|over150k|1474|82.36|7.94|62.14|92.06|0.0|0.2|
|core_amount|under100k|7040|61.05|5.2|44.22|94.8|0.1|0.14|
|core_branch|Air Force|6240|65.24|9.36|48.22|90.64|0.11|0.18|
|core_branch|Army|3005|71.91|0.0|54.28|100.0|0.0|0.13|
|core_branch|Defense Advanced Research Projects Agency|671|68.11|0.6|44.86|99.4|0.15|0.15|
|core_branch|Defense Health Agency|583|72.9|0.0|55.92|100.0|0.0|0.17|
|core_branch|Defense Logistics Agency|290|70.34|0.34|55.52|99.66|0.34|0.0|
|core_branch|Defense Microelectronics Activity|54|59.26|0.0|40.74|100.0|1.85|0.0|
|core_branch|Defense Threat Reduction Agency|184|65.76|0.0|49.46|100.0|0.0|0.0|
|core_branch|Missile Defense Agency|969|72.76|0.0|58.31|100.0|0.0|0.31|
|core_branch|National Geospatial-Intelligence Agency|101|66.34|0.0|56.44|100.0|0.0|0.0|
|core_branch|Navy|5192|74.36|6.63|57.34|93.37|0.08|0.12|
|core_branch|None|85|55.29|0.0|40.0|100.0|0.0|0.0|
|core_branch|Office for Chemical and Biological Defense|189|79.37|0.0|61.9|100.0|0.0|0.0|
|core_branch|Office of the Secretary of Defense|70|64.29|0.0|50.0|100.0|0.0|0.0|
|core_branch|Space Development Agency|17|52.94|29.41|23.53|70.59|0.0|0.0|
|core_branch|Special Operations Command|246|67.48|0.0|48.78|100.0|0.0|0.0|
|core_branch|Strategic Capabilities Office|3|0.0|0.0|0.0|100.0|0.0|0.0|
|core_busy|False|13062|63.99|6.95|41.77|93.05|0.11|0.2|
|core_busy|True|4837|86.07|0.62|82.57|99.38|0.0|0.0|
|core_complete|False|512|37.11|3.91|10.16|96.09|2.73|0.0|
|core_complete|True|17387|70.92|5.28|54.05|94.72|0.0|0.15|
|core_duns|False|148|49.32|6.76|25.0|93.24|9.46|0.0|
|core_duns|True|17751|70.13|5.23|53.03|94.77|0.0|0.15|
|core_name_change|False|17865|69.91|5.25|52.82|94.75|0.07|0.14|
|core_name_change|True|34|94.12|0.0|41.18|100.0|2.94|2.94|
|core_recipient|first|3558|50.28|12.7|17.2|87.3|0.0|0.0|
|core_recipient|repeat|14301|74.85|3.4|61.78|96.6|0.0|0.0|
|core_recipient|unknown|40|70.0|0.0|7.5|100.0|35.0|65.0|
|core_size|50plus|7316|78.69|3.35|67.63|96.65|0.01|0.0|
|core_size|under50|10538|63.95|6.56|42.6|93.44|0.12|0.25|
|core_size|unknown|45|55.56|4.44|28.89|95.56|0.0|0.0|
|core_title_change_signal|False|16082|66.96|4.12|51.09|95.88|0.09|0.13|
|core_title_change_signal|True|1817|96.42|15.13|67.91|84.87|0.0|0.28|
|core_topic|True|17899|69.95|5.24|52.8|94.76|0.08|0.15|
|core_uei|False|378|32.01|2.65|4.76|97.35|3.7|0.0|
|core_uei|True|17521|70.77|5.3|53.83|94.7|0.0|0.15|
|era|core|17899|69.95|5.24|52.8|94.76|0.08|0.15|
|era|early|2|50.0|0.0|50.0|100.0|0.0|0.0|
|era|legacy|14112|79.67|8.84|61.15|91.16|1.52|0.16|
|era|recent|420|54.76|6.67|43.1|93.33|0.0|0.0|
|topic|True|32433|73.98|6.83|56.31|93.17|0.7|0.15|
|year|1998|1|0.0|0.0|0.0|100.0|0.0|0.0|
|year|2003|1|100.0|0.0|100.0|100.0|0.0|0.0|
|year|2004|2067|78.81|12.05|58.39|87.95|2.9|0.1|
|year|2005|2295|80.09|12.59|57.34|87.41|2.88|0.17|
|year|2006|1860|79.73|9.89|62.8|90.11|1.08|0.16|
|year|2007|1977|82.7|9.26|65.1|90.74|1.32|0.1|
|year|2008|1825|82.08|8.0|63.67|92.0|0.44|0.27|
|year|2009|2026|79.12|5.48|62.24|94.52|0.64|0.1|
|year|2010|2062|75.51|4.17|59.6|95.83|1.02|0.24|
|year|2011|1816|73.73|3.14|58.87|96.86|0.22|0.33|
|year|2012|1719|76.03|4.36|59.34|95.64|0.23|0.0|
|year|2013|1318|73.67|3.57|58.19|96.43|0.15|0.38|
|year|2014|1295|76.22|5.1|57.84|94.9|0.23|0.15|
|year|2015|1126|80.82|4.17|59.95|95.83|0.0|0.09|
|year|2016|1213|75.85|5.36|56.39|94.64|0.0|0.16|
|year|2017|1448|73.55|5.59|48.69|94.41|0.07|0.14|
|year|2018|1173|69.48|5.54|47.57|94.46|0.0|0.0|
|year|2019|1912|69.09|7.79|50.31|92.21|0.0|0.16|
|year|2020|2064|55.04|5.62|42.49|94.38|0.0|0.1|
|year|2021|1618|59.83|6.3|47.4|93.7|0.0|0.12|
|year|2022|1197|65.33|5.68|51.55|94.32|0.0|0.08|
|year|2023|420|54.76|6.67|43.1|93.33|0.0|0.0|

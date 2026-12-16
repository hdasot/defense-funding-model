# Historical modeling population

All rates are retrospective snapshot proxies over resolved company-months. Unless stated, use all Defense components, Phase I performance starts, 24 months of follow-up, a six-month maturity buffer and a September 2025 cap. Rates are not prediction scores. The primary cohort runs January 2011 through March 2023.

## Reconciliation

|Stage|Rows|Accounting|
|---|---:|---|
|Original SBA export|219,784|105,822 Defense including STTR|
|Defense SBIR|94,250|61,871 I + 29,771 standard II + 2,608 direct II|
|Standard I and II|91,639|Remove direct II and three repeated standard II rows|
|Phase I|61,871|25,741 missing starts, 84 invalid dates and 367 pre-2004 removed first|
|Date-screened Phase I|35,679|Remove 56 conflicting, 220 unresolved and 2,617 outside the UEI policy|
|Retained Phase I|32,786|Collapse 5,797 additional awards within company-months|
|All candidate months|26,989|6,473 entities. Reserve 9,119 pre-2011 months as history|
|2011 onward|17,870|5,605 entities. Remove 87 beyond cap and 3,011 immature months|
|Mature|14,772|4,665 entities. Exclude 52 unknown future outcomes|
|Eligible for exploratory work|14,720|4,656 entities, 10,300 observed positives and 4,420 proxy negatives|

The 3,011 immature months include 1,375 known positives and 1,636 right-censored records. Exclude both groups symmetrically. Across all 26,989 months, including pre-2011 history, states are 19,257 positive, 5,897 negative, 112 unknown, 1,636 right-censored and 87 excluded. Rejected Phase I source rows do not represent distinct companies.

## Experience and timing

|Group|Mature|Firms|Positive|Negative|Unknown|Rate %|
|---|---:|---:|---:|---:|---:|---:|
|emerging|4,622|3,475|2,167|2,441|14|47.03|
|established|10,018|1,746|8,064|1,917|37|80.79|
|unknown|132|99|69|62|1|52.67|

|Cohort|Usable|Firms|Median days|Median first USD|Median total USD|Top 1% share %|
|---|---:|---:|---:|---:|---:|---:|
|emerging|4,608|3,465|348|986,006|1,000,000|4.34|
|established|9,981|1,737|162|988,198|2,799,597.19|13.77|
|unknown|131|98|412|948,861|985,309.19|3.05|

Firms can change cohort. Timing and money summarize positive origins only. Prior-history uncertainty is separate from uncertainty about future awards. The source spans older fiscal years, but date gaps and delayed firm entry make first-ever funding unobservable. Changing minimum global lookback from seven to ten or twelve years shifts emerging counts from 4,622 to 3,909 or 3,470 and unknown history from 132 to 845 or 1,284. Three years matches seven in this cohort. This is left truncation, not evidence of company age.

## Annual distribution

|Year|Mature|Emerging|Established|History unknown|Positive|Negative|Outcome unknown|Rate %|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|2011|1,460|298|1,147|15|1,115|340|5|76.63|
|2012|1,052|197|839|16|798|252|2|76|
|2013|1,092|218|856|18|799|284|9|73.78|
|2014|1,007|225|771|11|738|267|2|73.43|
|2015|917|214|687|16|712|204|1|77.73|
|2016|1,060|242|811|7|809|251|0|76.32|
|2017|1,119|279|829|11|854|263|2|76.45|
|2018|1,121|330|785|6|868|250|3|77.64|
|2019|1,962|910|1,043|9|1,199|752|11|61.46|
|2020|1,394|596|790|8|827|564|3|59.45|
|2021|1,536|761|770|5|884|648|4|57.7|
|2022|927|311|607|9|598|319|10|65.21|
|2023|125|41|83|1|99|26|0|79.2|

2023 includes only January through March. Annual and component differences mix recipient composition, record quality and funding conditions. No causal interpretation follows.

## Phase I component

|Group|Mature|Firms|Positive|Negative|Unknown|Rate %|
|---|---:|---:|---:|---:|---:|---:|
|Air Force|5,350|2,849|3,289|2,038|23|61.74|
|Army|2,182|1,195|1,554|621|7|71.45|
|Defense Advanced Research Projects Agency|521|401|376|144|1|72.31|
|Defense Health Agency|395|265|272|120|3|69.39|
|Defense Logistics Agency|226|167|147|78|1|65.33|
|Defense Microelectronics Activity|42|38|31|11|0|73.81|
|Defense Threat Reduction Agency|153|124|114|39|0|74.51|
|Missile Defense Agency|731|460|557|174|0|76.2|
|Multiple|922|254|895|27|0|97.07|
|National Geospatial-Intelligence Agency|67|54|48|18|1|72.73|
|Navy|3,713|1,471|2,697|1,002|14|72.91|
|Office for Chemical and Biological Defense|148|116|109|38|1|74.15|
|Office of the Secretary of Defense|55|54|41|14|0|74.55|
|Space Development Agency|11|11|5|6|0|45.45|
|Special Operations Command|196|174|128|67|1|65.64|
|Strategic Capabilities Office|3|3|0|3|0|0|
|Unreported|57|33|37|20|0|64.91|

Multiple means more than one component value in the origin month. Small cells are unstable. Of eligible positive observations, 4,075 have a known single originating component different from the first qualifying Phase II component. Component membership is not an outcome filter.

## Observation-unit sensitivity

|Design|Mature|Usable|Firms|Rate %|Distinct II|Reused II|Top 1% share %|
|---|---:|---:|---:|---:|---:|---:|---:|
|award|17,796|17,737|4,665|74.17|9,701|6,820|25.64|
|disjoint|7,134|7,106|4,617|53.53|7,766|0|3.9|
|first|3,435|3,424|3,435|41.27|1,610|0|1.02|
|month|14,772|14,720|4,665|69.97|9,694|6,574|17.05|
|quarter|13,027|12,976|4,665|66.85|9,671|6,282|11.82|

Firm counts and concentration in this table use mature observations. Award origins overweight same-month recipients. Quarter ends delay decisions. Disjoint windows start with the first eligible month from 2004 and retain the next origin at or after the prior deadline. First-only excludes returning recipients whose first retained month predates 2011. Neither alternative answers exactly the same business question. Use month-end for the dashboard, disjoint windows and equal-company weights for robustness.

## Identity sensitivity

Across Phase I before date exclusions, 52,745 have supported keys, 105 conflict and 9,021 are unresolved. 1,047 rows have names shared across proposed keys. Date eligibility is applied separately.

|Group|Mature|Firms|Positive|Negative|Unknown|Rate %|
|---|---:|---:|---:|---:|---:|---:|
|primary|14,772|4,665|10,300|4,420|52|69.97|
|dual|14,615|4,552|10,233|4,330|52|70.27|
|broad|15,108|4,960|10,343|4,713|52|68.7|

Requiring both identifiers retains 32,013 Phase I rows and removes 157 mature origins (1.06%). Allowing unconflicted DUNS-only keys retains 35,403 rows and adds 336 mature origins (2.27%). Neither alternative changes the state on common origins. This does not validate legal identity or eliminate changing corporate boundaries. Dated UEI assignment is not established.

## Start period and timing sensitivities

Earliest permitted origin year:

|Group|Mature|Firms|Positive|Negative|Unknown|Rate %|
|---|---:|---:|---:|---:|---:|---:|
|2004|23,891|5,546|17,882|5,897|112|75.2|
|2011|14,772|4,665|10,300|4,420|52|69.97|
|2016|9,244|3,742|6,138|3,073|33|66.64|
|2020|3,982|2,239|2,408|1,557|17|60.73|

Additional maturity months reserved inside the coverage cap:

|Group|Mature|Firms|Positive|Negative|Unknown|Rate %|
|---|---:|---:|---:|---:|---:|---:|
|0|15,467|4,865|10,723|4,682|62|69.61|
|3|15,153|4,798|10,503|4,588|62|69.6|
|6|14,772|4,665|10,300|4,420|52|69.97|
|12|14,284|4,510|10,011|4,229|44|70.3|

Delay applied to origin and prior-history access in months:

|Group|Mature|Firms|Positive|Negative|Unknown|Rate %|
|---|---:|---:|---:|---:|---:|---:|
|0|14,772|4,665|10,300|4,420|52|69.97|
|3|14,979|4,668|10,442|4,481|56|69.97|
|6|14,852|4,570|10,204|4,590|58|68.97|

Delays and period filters change the sample as well as exposure. These scenarios cannot identify actual reporting lags. The month-level prevalence conceals a strong recipient mix effect. Preserve firm weights and evaluate unknown-history records separately.

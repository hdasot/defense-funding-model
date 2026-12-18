# Development results | 2017-18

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

## M5 sensitivity by population

|Population|Rows|Hits|Brier|ROC|
|---|---|---|---|---|
|all|2235|1722|0.2056|0.692|
|unseen|823|487|0.2328|0.607|
|seen|1412|1235|0.1713|0.706|
|emerging|608|333|0.2371|0.574|
|unknown|15|11|0.2578|0.925|
|established|1612|1378|0.1789|0.704|
|low|1102|687|0.2284|0.628|
|high|1133|1035|0.1402|0.749|
|year2017|1117|854|0.1908|0.722|
|year2018|1118|868|0.1840|0.729|
|branchDefense Advanced Research Projects Agency|107|75|0.1602|0.826|
|branchArmy|432|342|0.1722|0.697|
|branchNavy|561|438|0.1625|0.794|
|branchAir Force|578|413|0.1870|0.728|
|branchMissile Defense Agency|113|89|0.1534|0.764|
|branchMultiple|171|166|0.0554|0.859|
|branchSpecial Operations Command|78|49|0.1881|0.770|
|branchDefense Health Agency|74|49|0.1627|0.819|
|first_in_fold|660|347|0.2373|0.580|
|exclude_top|2000|1487|0.2084|0.686|
|row|2235|1722|0.1382|0.815|

## Controlled additions and removals

Equal-firm training, C = 0.1. Lift uses emerging monthly top deciles.

|Panel|Brier|Loss|Emerging Brier|Lift|Fit ms|
|---|---|---|---|---|---|
|Decay|0.21130|0.6025|0.2484|1.681|25.66|
|Infl|0.21004|0.5996|0.2460|1.681|26.57|
|M3|0.21126|0.6024|0.2485|1.681|22.54|
|M4|0.34141|1.3420|0.4494|1.681|25.19|
|NoBranch|0.21150|0.6031|0.2488|1.719|18.25|
|NoCalendar|0.20878|0.5974|0.2374|1.719|20.33|
|Nom|0.21064|0.6007|0.2481|1.719|32.43|
|NoMomentum|0.21124|0.6024|0.2483|1.681|21.22|
|NoRecency|0.21208|0.6045|0.2479|1.746|18.97|
|NoVolume|0.21224|0.6069|0.2511|1.702|15.67|
|Rate|0.30346|0.9509|0.3937|1.681|25.15|
|Real|0.21074|0.6009|0.2483|1.719|32.73|
|Var|0.21167|0.6032|0.2494|1.681|24.42|

## M5 standardized effects

A one-standard-deviation increase after preprocessing. Interpret jointly. The three annual columns use the prespecified rolling configuration.

|Input|Fixed beta|Odds ratio|2016|2017|2018|
|---|---|---|---|---|---|
|ii_n|1.405|4.077|0.150|0.237|0.218|
|n_12|1.360|3.896|0.399|0.511|0.624|
|decay_ii_12|-0.792|0.453|-0.029|-0.047|-0.053|
|i_n|-0.705|0.494|0.114|0.000|0.000|
|missingindicator_last_i_days|0.575|1.776|0.000|0.000|0.000|
|decay_usd_12|0.429|1.536|0.000|0.000|0.000|
|ii_share|-0.408|0.665|-0.106|-0.083|-0.098|
|inactive_q_share|-0.270|0.763|-0.261|-0.184|-0.146|
|usd_12|-0.262|0.769|0.000|0.000|0.000|
|trigger_n|0.259|1.296|0.207|0.271|0.245|
|gap_median|-0.236|0.789|-0.234|-0.295|-0.360|
|missingindicator_origin_share|-0.225|0.799|-0.142|-0.173|-0.185|
|last_i_days|-0.207|0.813|-0.423|-0.378|-0.303|
|branch_n|-0.133|0.875|-0.039|-0.076|-0.094|
|active_fy|-0.128|0.879|0.000|0.000|0.000|
|last_ii_days|0.118|1.125|0.182|0.169|0.169|
|origin_share|0.107|1.113|0.105|0.087|0.082|
|mean_usd|0.105|1.110|0.064|0.045|0.096|
|missingindicator_gap_median|-0.087|0.916|0.000|-0.003|0.000|
|missingindicator_sd_usd|-0.087|0.916|0.000|-0.003|0.000|
|delta_n|-0.047|0.954|0.029|0.007|0.000|
|count_hhi|0.036|1.036|0.000|0.000|0.000|
|missingindicator_last_ii_days|-0.036|0.965|0.000|0.000|0.000|
|trend_month|0.024|1.024|0.039|0.094|0.098|
|month_sin|-0.023|0.978|-0.018|-0.038|-0.015|
|delta_ii|-0.018|0.982|0.000|0.000|0.023|
|sd_usd|-0.018|0.982|-0.058|-0.054|-0.046|
|missingindicator_prior_ii|-0.014|0.986|-0.030|-0.026|-0.024|
|missingindicator_branch_n|0.008|1.008|0.000|0.000|0.000|
|missingindicator_count_hhi|0.008|1.008|0.000|0.000|0.000|
|missingindicator_ii_share|0.008|1.008|0.000|0.000|0.000|
|missingindicator_mean_usd|0.008|1.008|0.000|0.000|0.000|
|month_cos|-0.006|0.994|0.007|-0.016|-0.012|
|prior_ii|0.000|1.000|-0.044|0.000|0.000|
|direct_n|0.000|1.000|0.000|0.000|0.000|
|usd|0.000|1.000|0.068|0.000|0.000|

Fixed intercept 1.7174.

M5 all top-decile concentration diagnostic, breaking ties by ordinal only for counting firms. 236 seats across 37 firms, maximum 20 appearances.

M5 emerging top-decile concentration diagnostic, breaking ties by ordinal only for counting firms. 70 seats across 51 firms, maximum 5 appearances.

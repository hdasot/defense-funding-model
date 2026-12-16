# Phase 3B preparation | two files

No external data was downloaded or integrated in 3A. For the initial research pass obtain only these two unmodified files. Use Download then CSV on each series page, native frequency and levels, full available history or January 2003 onward. No API key is needed for manual downloads. Keep retrieval date, source URL and original files locally under data/external/phase_3b/ or upload both for the next phase.

|Priority and filename|Source and coverage|Release evidence and hypothesis|
|---|---|---|
|1. [CPIAUCNS.csv](https://fred.stlouisfed.org/series/CPIAUCNS)|BLS CPI-U all items US city average, unadjusted monthly index since January 1913|[BLS calendar](https://www.bls.gov/schedule/news_release/cpi.htm), typically 08:30 ET in the following month. Unadjusted data generally remain unrevised except corrections. Test whether rising price levels distort historical funding comparisons.|
|2. [DFF.csv](https://fred.stlouisfed.org/series/DFF)|Federal Reserve effective federal funds rate, daily percent since July 1954|[New York Fed](https://www.newyorkfed.org/markets/reference-rates/effr) currently publishes around 09:00 ET the following business day. Corrections possible. Test whether financing conditions add information beyond calendar trends.|

These are latest-history exports. They do not include complete historical release timestamps. Check [ALFRED](https://alfred.stlouisfed.org/) vintage coverage and dated releases for each series before using it in a simulated forecast. Do not extrapolate current release rules backward. Use only values published by the cutoff, avoid future annual averages and flag revisions. If unavailable, restrict to labeled sensitivity analysis. Review [FRED terms](https://fred.stlouisfed.org/legal/terms/) and individual source notices, attribute providers and keep files private pending redistribution review. Manual access does not grant unrestricted republication.

## Deferred hypotheses | no files requested

* Next priority is enacted DoD RDT&E and component funding. [DoD R-1 exhibits](https://comptroller.war.gov/portals/45/documents/defbudget/fy2025/fy2025_r1.pdf) describe requests. Reconcile to dated [appropriations and authorizations](https://www.congress.gov/) before inferring component capacity. Code continuing resolutions, shutdowns and SBIR authorization or rule changes only from documented effective dates known at each cutoff. Eventual durations would leak information.
* [UNRATE](https://alfred.stlouisfed.org/series/downloaddata?seid=UNRATE), PPIACO, GDPC1 and INDPRO could measure labor slack, input costs, demand and output. Revisions, release lags and shared trends favor testing one additional channel at a time with first-release data.
* [Geopolitical Risk](https://www.matteoiacoviello.com/gpr.htm), economic policy uncertainty, VIXCLS and [global supply chain pressure](https://www.newyorkfed.org/research/policy/gscpi) might capture demand shocks, uncertainty or disruptions. Verify licenses, index launch dates, historical availability and revision policies first. A backcast cannot establish contemporary visibility.
* Examine COVID-19 disruptions as a dated robustness analysis only after defining public information dates. The fixed development blocks end in 2018. Never use the held-out period to design a pandemic feature. Associations cannot establish causal effects.

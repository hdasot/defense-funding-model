# Economic source register | 3B.1

Received December 16, 2026 Eastern via user-supplied full-history FRED exports. Original download times unknown. Direct binary transfer failed DNS resolution. Local CSVs preserve the attachment reader's complete ordered text with a final LF. Lengths match attachment metadata. SHA-256 below identifies the local bytes. Independent original binary hashes were unavailable.

|Series|Coverage inclusive|Rows / bytes|Units|SHA-256|
|---|---|---|---|---|
|[CPIAUCNS](https://fred.stlouisfed.org/series/CPIAUCNS)|Jan 1913 to Nov 2026|1,367 / 25,131|Monthly US city average CPI-U all items, unadjusted, 1982-84 = 100|f6db628852b6dc4cb4a7b5c881ccaba61f2ea12edbf7fb16df564b3017be4876|
|[DFF](https://fred.stlouisfed.org/series/DFF)|July 1 1954 to Dec 15 2026|26,466 / 425,291|Daily effective federal funds rate, percent per annum|8d6231caa7c5633e0dbe5427121130c0d32a48a3385ad7eb620ae5c242a11dc7|

Both passed exact header, continuity, chronology, duplicate, finite numeric and coverage checks. CPI levels must be positive when present. No DFF gaps. The sole blank CPI month is October 2025. [BLS explains](https://www.bls.gov/bls/bls-handling-of-missing-data.htm) that a lapse in appropriations prevented survey collection and some information could not be recovered retrospectively. Keep the reference row and its null.

[Historical release archive](https://www.bls.gov/bls/news-release/cpi.htm) spot checks establish the December 2017 release on [January 12](https://www.bls.gov/news.release/archives/cpi_01122018.htm) and November 2018 on [December 12](https://www.bls.gov/news.release/archives/cpi_12122018.htm), both in 2018 at 08:30 Eastern. Only those dates enter as documented CPI publication dates. Other dates use scenarios. A notice dates the release, without establishing that today's numeric value was published then.

[New York Fed conventions](https://www.newyorkfed.org/markets/reference-rates/additional-information-about-reference-rates) describe publication around 09:00 Eastern on business days, holiday exclusions and possible same-day revisions. Do not apply the modern convention as a verified historical calendar. Daily FRED entries include weekends. No daily release or revision timestamps were supplied.

Raw extracts live under data/external/phase_3b with immutable copies under vintages/<digest>/. Supply both full replacement files with --folder. Appended history and revisions are revalidated and written to a new run, never spliced silently into an older panel. Compare source hashes and rows before adopting a refresh. A new missing month requires explicit review. Keep exports local and review [terms](https://fred.stlouisfed.org/legal/terms/) before redistribution.

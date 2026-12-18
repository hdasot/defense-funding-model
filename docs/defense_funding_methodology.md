# Defense funding | input validation and use rules, 4C.1

## Source audit

The two supplied research extracts cover FY2003–26. Each has 24 ordered, unique years and no duplicate records. The local copies preserve supplied text with Windows line endings. SHA-256 identifies those bytes. The Library provided text, so original binary identity is unverified.

|Local file under data/external/4c.1|Bytes|SHA-256|
|---|---:|---|
|defense_appropriations_calendar.csv|7481|4fd57a17de564dd049592d4fc1eaf3200fdb794d91927510b32e708978c13605|
|defense_rdte_budget_history.csv|10523|41c93513d6a9fc895f878a00e6605ee8f55106bf231359febdb5b7e4e59e4cc5|

The 13 calendar fields identify the FY and inclusive October–September boundaries, full-year enactment date, law, mechanism, nonnegative delay, source, government-wide interim count, days, last expiry, source and use note. All 24 law identifiers are distinct. Calendar arithmetic reconciles, including early enactments. Only FY26 lacks the four government-wide fields. Annual context comes from [CRS R46595, Table 2](https://www.congress.gov/crs-product/R46595). Early Defense dates cite [CRS 98-756, Table 4](https://www.congress.gov/crs-product/98-756). Later source locators include [117-103](https://www.govinfo.gov/app/details/PLAW-117publ103), [117-328](https://www.govinfo.gov/app/details/PLAW-117publ328), [118-47](https://www.govinfo.gov/app/details/PLAW-118publ47), [119-4](https://www.govinfo.gov/app/details/PLAW-119publ4) and [119-75](https://www.govinfo.gov/app/details/PLAW-119publ75).

The 26 budget columns include year, vintage, basis, four triples of research authority, total authority and source, legislative date and source, eight dollar fields and basis note. [FY2025 Green Book](https://comptroller.defense.gov/Portals/45/Documents/defbudget/FY2025/fy25_Green_Book.pdf), tables 6-8 and 6-19 through 6-21, is the cited April 2024 vintage. Current-dollar budget authority in millions converts by multiplying by 1,000,000. All four series are positive, research is below total and the three departmental research accounts together do not exceed DoD. Maximum absolute historical annual movements were increases of 24.05% DoD (FY18), 34.95% Army (FY04), 18.40% Navy (FY23) and 36.26% Air Force department (FY18). Keep these values flagged. No causal or transcription judgment follows from their magnitude.

Only FY22–26 include legislative columns. All ten legislative fields are blank in each of the earlier 19 years. All five dates and law references agree with the calendar. Army, Navy, Air Force, Space Force and Defense-wide dollar amounts sum to the five-account total. Adding operational test and evaluation reconciles the six-account total. The extracts show separate Space Force accounts throughout those five years. They do not provide a continuous Air Force-only backcast through organizational changes. Do not splice law amounts before adjustments into the Green Book series. These are neither obligations nor outlays, contract dollars or SBIR allocations.

Two independent spot checks support the source interpretation. [PL 115-245](https://www.govinfo.gov/content/pkg/PLAW-115publ245/pdf/PLAW-115publ245.pdf) dates FY19 Defense enactment to September 28, 2018. [PL 119-4, section 1405](https://www.govinfo.gov/content/pkg/PLAW-119publ4/pdf/PLAW-119publ4.pdf) specifies Army research funding of $14,322,031,000 under FY25 full-year continuing appropriations. Internal checks and two spot checks cannot certify every transcribed amount, date or classification. The original annual extracts remain local.

## Availability contract

|Track|Information time|Permitted use|
|---|---|---|
|A|Assume law observable at enactment by month end. Earlier months see only that full-year funding is pending.|Historical calendar research, no dollars or finalized CR duration|
|B|April 2024 vintage. True earlier release and revision path unknown. Use only FY03–23 historical, indexed to FY(T) minus one or two.|Counterfactual retrospective sensitivity only. FY24 CR estimate, FY25 request and FY26 projection always excluded|
|C|Requires contemporaneous release evidence and revision archives|No operational approval|

At cutoff T, FY begins October 1 at S. Use T while pending and enactment E once known. Pending is zero or the positive day difference from S, divided by the actual FY length for the fraction. Days since enactment is missing before E. Previous three completed delays give mean and sample SD. Gap subtracts that mean from pending. Active timing inputs are pending, enacted and historical mean. Elapsed FY days form the fiscal control alongside existing calendar terms. No future dates enter the model.

FY19 had zero Defense pending days despite 138 government-wide interim days. FY25 becomes full-year CR on March 15. Before full-year funding, interim coverage, a lapse and other statuses cannot be separated without individual laws, scope provisions and expiration timestamps. Return unknown. Missing FY26 government-wide information stays missing.

## Budget and exposure dictionary

For each series and four consecutive historical observations compute annual ratio minus one, log ratio, first difference in growth, research share of total and its change, three-year compound rate, sample SD of three growth rates, growth less DoD growth and departmental fraction of Defense research. Use only national growth and one weighted differential in M15. The sum is weighted component growth when mapped. Differential alone tests cross-sectional content in WithBudget. Real sensitivity divides levels by the existing CPIAUCNS mean of 12 fiscal months. This is a consumer-price sensitivity and has the same vintage limitations.

Army, Navy and Air Force labels map to departmental series, including broader departmental activity. Space Force, DARPA, MDA, other defense agencies and missing labels stay unresolved. Origin assigns equal mass across distinct originating labels. Alternatives weight actual prior Phase I triggers since 2011 by count, reported dollars or trailing 24-month count, strictly before the origin month. No II outcomes enter weights. One incomplete mapping makes the differential missing. Training median and missingness flags handle absence. A national shift is constant within month and cannot directly reorder additive scores. Re-estimation can alter other coefficients. No extra interaction search.

Of 2,235 observations, 1,651 fully map at origin. Mean mapped mass is 75.92%. Among 1,707 with prior activity, mean count and value coverage are 78.86% and 78.18%, with 541 fully mapped. Recent coverage averages 75.62% among 1,449, with 601 fully mapped. Only 330/465 primary origins fully map and zero have complete prior Phase I exposure in this bank. Historical alternatives therefore measure mostly fallback behavior on first appearance.

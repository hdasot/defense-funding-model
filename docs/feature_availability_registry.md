# Feature availability registry · 2a.1

**Active allowlist ∅.** No predictor has demonstrated historical availability at the intended award timestamp. All rows default to unavailable at prediction time. Each comma-separated field inherits its row's controls. Source S is the [SBA award export](https://www.sbir.gov/awards), with meanings per the [dictionary](https://www.sbir.gov/data-resources/data-dictionary). Source R is retrospective matching, H is historical aggregation and A is an independently archived agency notice. S may be revised for every field, and the only verified vintage here is December 16, 2026. R and H change as coverage evolves. Preserve immutable dated versions of A. Recheck the registry before adding any predictor.

|Field and meaning|Source|Earliest defensible availability|Class and leakage risk|Usage and safeguards|
|---|---|---|---|---|
|Agency, Branch, Program, Phase, Topic Code, Solicitation Number, Solicitation Year, Solicitation Close Date · call metadata|S/A|Dated public call and verified project association|Conditional, moderate|Use archived text or metadata only if the association was known by cutoff|
|Award Year · award fiscal year|S|Verified event|Conditional, moderate|Derive calendar features only from authenticated event dates|
|Company, UEI, Duns · recipient identity|S|Contemporaneous registration and public project association|Unknown, high|No retrospective ID or future name changes, dated versions for grouping only|
|Address1, Address2, City, State, Zip, Company Website · location and profile|S|Dated public snapshot|Unknown, high|Exclude current profiles, allow coarse location only after verification|
|Number Employees, HUBZone Owned, Socially and Economically Disadvantaged, Woman Owned · firm attributes|S|Verified historical disclosure|Unknown, high|Audit selection and sensitive attribute use separately, withhold from inputs|
|Award Title, Abstract, research keywords · research description|S/A|First verified public version|Conditional, high|Keywords absent in S. Require original vintage and training-only vocabulary|
|Award Amount · reported dollars|S|Initial public instrument|Unknown, high|Revised totals excluded. Verify original amount and availability first|
|Contract, Agency Tracking Number · administrative keys|S|Dated instrument|Outcome only, high|Retrieve links only, prevent identifier memorization|
|Proposal Receipt Date, Date of Notification · submission and selection|S|Public dated disclosure|Unknown, high|Do not infer disclosure from event dates|
|Proposal Award Date, Contract End Date · performance limits|S|Verified performance record|Outcome only, high|Diagnostic timing only. Exclude actual completion and revised plans|
|Contact Name, Contact Title, Contact Phone, Contact Email, PI Name, PI Title, PI Phone, PI Email, RI Name, RI POC Name, RI POC Phone · personnel and institutions|S|Dated listing|Excluded, high|PI continuity for review only. No contact inputs|
|Future awards, Phase II event, subsequent funding and time to follow-on|S/A|After prediction|Outcome only, critical|Separate outcome store|
|Entity bridge, future relationships, changed name, match status, similarity, competitors, missingness, completeness, review outcome|R|After retrospective search|Excluded, critical|Linkage QA only|
|Prior awards and conversion rates|H|Fully observed historical outcomes public by cutoff|Conditional, high|As-of company map, mature denominator, purge future outcomes, exclude current project|
|TF-IDF, encodings, imputed and scaled values|H|After fitting on approved past training vintages|Conditional, high|Fit per training fold, never reuse linkage vocabulary|

Unknown availability requires verification. Conditional means a candidate for future approval, never a current permission. Reject unknown columns, invalid timestamps, missing provenance and unrestricted retrospective joins.

## Phase 2B addendum

Active allowlist stays empty. A denotes signed award origin and B denotes first observed incident release. Verified at retrieval does not establish historical availability. See [origin assessment](prediction_timestamp_assessment.md).

|Candidate|A|B|Guard|
|---|---|---|---|
|Year and fiscal quarter|Conditional on original signed event|Verified from prospective observation clock|Specify which clock. Use federal FY and retain vintage.|
|Branch, solicitation, program rules and topic|Conditional on prior dated call and public award association|Conditional on frozen entry|The Navy N112-149 archive supplies a topic example, not the award link.|
|Title and abstract|Insufficient historical evidence|Conditional on first-seen version|Exclude later edits and fit representations only within training history.|
|Initial amount|Insufficient evidence|Conditional only with original instrument|Prohibit final or revised sums.|
|Company age|Insufficient evidence|Insufficient evidence|Require dated legal formation and continuity.|
|Prior Phase I and II, topic activity, company frequency|Retrospective only here|Conditional after prospective accumulation|Cut off by first public date, track left truncation and freeze company identity.|
|Company and branch conversion rates|Retrospective only|Retrospective until mature labels verified|Prohibit incomplete histories or future linkage.|
|Backfilled IDs, match decisions and later profiles|Prohibited|Prohibited|Keep separate from feature projection.|

# Feature methodology | 3a.1

## Information boundary

The [Phase 2C population](modeling_population.md) fixes the observation frame. Use the frozen SBA CSV, keyed by SHA-256 in the ingestion config. Recheck it before indexing. Validate trigger offsets against the cleaned Phase I rows, UEI and month. Read only origin, ID, offsets, firm and award count from the observation and identifier tables for computation. The retrospective frame itself reflects later entity screening. Perturbation tests condition on that fixed frame.

For origin month-end T and additional delay d in {0,1,3,6}, use history through month-end C = T shifted back 1+d months. A W-month window is open at C shifted back W months and closed at C. For June 30 with d=1, history stops April 30. No current-month awards enter prior history. Delays apply to all historical evidence including conflicts. Decay and recency still measure age at T.

Zero delay assumes current Phase I triggers are visible. At positive delays the trigger is held fixed as a hypothetical separate timely feed. The same delayed source alone would not establish those observations at T. Metadata trigger_assumed flags the zero-delay case. No scenario verifies release dates. Until timestamped vintages exist, the operational allowlist stays empty.

## Evidence rules

Index Defense SBIR only. Screen direct UEIs and common placeholders without filling gaps from future DUNS mappings. A second distinct dated DUNS or UEI association marks conflict from the time it becomes observable. Exclude missing dates and calendar years more than one year from Award Year. Flag suspect II evidence from the later of fiscal year-end and its date if present. This is an uncertainty convention. Ignore standard II records without contract or with revision-like titles for counts, retaining uncertainty. Earlier pre-2004 II evidence can also prevent an emerging classification.

Sort each firm by date and deterministic event fields. Keep earliest phase-contract within firm, breaking same-day ties by sorted fields. For absent contracts where allowed, deduplicate identical event tuples. This can conflate separate actions. Keep distinct same-day awards. Direct II is counted separately. No amendments are reconstructed. A qualifying II establishes experience. Otherwise require the configured seven-year history threshold and no unresolved II evidence for emerging status. Conflict overrides both. Zero counts reflect the observable subset even if prior_ii is unknown.

## Mathematical choices

For age a days, weight = exp(-ln(2) a / (30.436875 L)), using mean Gregorian months for half-life L. An event contributes half its original weight after one half-life. Counts weight units and dollars weight nominal amounts. Missing events receive no invented dates or amounts. Calendar windows use actual month ends. Adjacent equal periods allow differences without assuming firm birth. Incomplete source windows are null. Firm-specific left truncation remains possible even with complete calendar exposure.

Sample dispersion divides centered sum of squares by n minus one. Pooled amounts mix phases of different scales. Compare phase-specific dispersion and quarterly variability separately. HHI uses observed shares only. Shannon entropy = negative sum of p ln p over positive category shares. The tested helper returns null without mass. No stable category crosswalk was identified, so entropy and topic breadth are withheld.

See the [dictionary](feature_dictionary.md) for every calculation. No imputation, scaling, winsorization or target encoding was fit. Keep unknown history separate. Later preprocessing must learn from each training fold only.

## Artifact contract

The command in the README writes data/features/3a.1/<source SHA>/ locally. keys.parquet supplies row order. Each retrospective_features_*m.parquet contains only allowlisted numeric columns. Align by ordinal with keys and the corresponding metadata_*m.parquet, then verify IDs before linking eligibility or split. Never sort one table independently. Outcomes stay in the separate processed release. The manifest records input version, config, schema allowlist, file hashes, sizes and timings. A stale or partially replaced set must fail checksum verification. Bump version before changing definitions. Diagnostics and the quality table describe development data only.

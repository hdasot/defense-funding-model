# Company outcomes · rules 2c.1

For a company $c$ with at least one eligible Phase I in month $m$, let $t_m$ be the end of the last calendar day of that month. Define $E_c$ as its qualifying publicly recorded standard Defense SBIR Phase II events. The estimand is

$$P\left(\sum_{e\in E_c}1\{t_m<d_e\leq \operatorname{EOM}(t_m+24\text{ months})\}\geq1\mid\mathcal F_{t_m},\,I_{cm}\geq1\right).$$

Information in $\mathcal F_t$ must be demonstrably available by the cutoff. The historical study substitutes contract performance starts for event dates. It estimates descriptive proxy prevalence from a single later vintage. It cannot establish which information was public at the historical cutoff. See [SBA definitions](https://www.sbir.gov/data-resources/data-dictionary). For an individual award sensitivity, use the award day and clip to the valid target day, retaining month-end if the origin was month-end.

## Entity and event rules

- Use the hash-pinned Phase 1 standard SBIR I/II export after whitespace-level record deduplication. Include all Defense components, including records with unknown component. No STTR or explicitly direct II records. Never join through a research topic, originating branch, investigator, project title or tracking number.
- Reuse the [company screening rules](entity_resolution_methodology.md). Primary requires a screened UEI outside a conflicting bridge. This is a supported research key, not verified legal ownership. Retain records under a changed name when the key remains stable. Flag shared normalized names as ambiguous without merging. The broader sensitivity permits screened DUNS and reciprocal bridges. The stricter sensitivity requires both IDs. No transfer between subsidiaries or successor firms without documentary continuity. Historical address drift and spelling can support review only. No full-snapshot identifier, bridge or quality flag is a predictor.
- Require a start year no more than one year from award FY and an end no earlier than start when present. This is a sanity check, not fiscal-year verification. Reject undated origins. Use starts from 2004 onward for origin construction. Preserve earlier identifiable II evidence for history.
- Require a nonblank, unique Phase II contract after trim and uppercase. Flag every occurrence of repeated contract strings, even if reused across entities. Exclude suspected revisions by title markers in company.py. A sequential II with its own unique instrument can qualify. A title is used only to screen funding type. This conservative procedure can miss new funding, and a distinct instrument can still represent an extension. Treat contract uniqueness as a proxy, not a verified transaction type.
- Keep doubtful II intervals separately. For missing dates use the fiscal year interval. For inconsistent starts extend that interval to include the reported date. For identity gaps flag plausible keys from the screened IDs and normalized name. A name can block a negative but cannot establish a positive. Unassignable records, backfilled IDs, corporate changes and erroneous FY values can still hide outcomes.

## Cohort and maturity

Established requires at least one accepted II through cutoff, including same-day and same-month events. With none, emerging requires seven years of source history from January 2004 and no associated doubtful earlier interval. Otherwise history is unknown. This lookback describes source coverage, not continuous observation of the company. Missing early awards and entry into the registry limit the first-observed interpretation. A company can move between cohorts. Unknown history can still yield a usable any-event outcome.

The provisional cap is September 30, 2025. Treat September as the last candidate month before a sharp decline. It is not certified complete. Reserve six further months within this cap after the horizon, testing zero, three, six and twelve months. The buffer is a stress assumption and not an observed lag. Delay scenarios shift the Phase I origin forward and truncate prior II history by the same number of months. They use changing cohort composition and cannot recreate actual release dates.

Disposition in order:

1. EXCLUDED for grouped origins after the cap. Earlier row-level exclusions remain in origin_audit.
2. OBSERVED_POSITIVE for one or more qualifying events strictly after cutoff through the earlier of deadline and cap. Retain known positives in incomplete windows but exclude the entire immature cohort from analysis.
3. RIGHT_CENSORED if the horizon plus buffer exceeds the cap without an observed event.
4. UNKNOWN if unresolved event intervals overlap the mature window or coverage is not assumed.
5. OBSERVED_NEGATIVE only under the stipulated snapshot coverage assumption with no qualifying or identifiable doubtful event. No inference about unreported awards, other funding or commercial performance.

For the primary binary proxy require January 2011 or later, mature status and positive or negative. Preserve every other row for auditing. Removing the coverage assumption makes all nominal negatives unknown. No production labels or feature permissions follow from these rules.

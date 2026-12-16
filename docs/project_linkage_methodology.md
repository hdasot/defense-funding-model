# Candidate evidence · 2a.1

Start with the pinned Phase 1 population, excluding direct awards and deduplicating whole trimmed rows. The agency is constant. Keep exact track, contract and normalized title routes across all years. Also parse standard hyphenated contract references from Phase II abstracts. Reference matching misses other formats and references may cite unrelated work. Use combinations of entity, company string, UEI, DUNS, street or PI with topic, PI or solicitation within six fiscal years either way. Missing keys never match. Non-tracking index buckets over 100 Phase I records are suppressed for workload control. These provisional caps can miss links. Count skipped lookups, preserve route names and rescue any missing original-screen pairs. No matching route guarantees completeness.

Each i,j pair appears once. The entity columns identify both hypotheses. Nullable flags distinguish absent data from disagreement. Preserve method union, conflicts, elapsed days, and first inclusive calendar boundary containing the gap (37 means beyond 36, not an exact month). Compute title token Jaccard, binary-term smoothed TF-IDF cosine, normalized character trigram Jaccard and sequence ratio, plus abstract token Jaccard. Scores describe evidence without a decision cutoff. Full-snapshot vocabulary belongs exclusively to linkage research.

Ordered disposition:

1. Nonpositive performance gap contradicts the proxy ordering only. Verify dates separately.
2. Quarantined or inconsistent company identifiers require conflict review. Missing or internally reversed dates otherwise imply insufficient evidence.
3. Same contract or title markers for special mechanisms trigger review. Markers are lexical hints and may describe research content.
4. Count all positive-gap nonconflicting alternatives per endpoint, including special awards and weak routes beyond the horizon. More than one on either side implies ambiguity. These counts include the pair when eligible. Retain the entire graph. No forced assignment or assumption that every extension starts another transition.
5. Strong inference requires supported common entity, same branch and topic, tracking agreement or abstract contract reference, plus same normalized title or PI. Otherwise preserve plausible anchors for review or mark insufficient evidence. Only authoritative case evidence could confirm a transition.

For projects, retain all retrieved edges. Within 36 months prioritize strong, ambiguous, conflict, review then insufficient. Separate no retrieval from only undated, reversed or late edges. This summary never establishes failure. A later reviewer must verify the earliest corresponding standard award and distinguish modifications, duplicates, supplemental and sequential awards. Competing edges can affect classification outside the nominal window.

The original A and B methods use overlapping evidence in one export. Screen membership and full-corpus distances are prohibited features. A and B capture the original implementation, including its older ID filters. The 2A ablation examines one gate at a time holding the discovery graph fixed. Review the impact of narrowing competition before changing the rules.

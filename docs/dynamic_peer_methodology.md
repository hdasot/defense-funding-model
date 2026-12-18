# Chronological research references | 4C.1

## Information boundary

The fixed estimator uses 4,081 training origins and scores 2,235 validation origins. Expanding annual assessments refit only before the corresponding assessment. The training label deadline must precede the first assessment cutoff by the approved 24-month horizon plus six months of reporting allowance. No dynamic feature uses a target, inferred negative or later Phase II receipt. Earlier 4B peer outcome experiments remain separate.

A monthly bank uses 8,828 original company-month triggers from January 2011 through December 2018, including 708 outside the labeled development cache. Company keys and raw Phase I offsets supply dates, dollars, component and masked documents. Access to earlier purge and assessment activity is conditional on the start-month proxy for publication. No original public release log exists. The 1, 3 and 6 month experiments delay historical references only. Current award information, company history and score timestamps stay fixed. They do not establish real-time observability of a current abstract.

An origin at month m can see only rows with month strictly less than m minus the extra delay. Raw events are sorted, and searchsorted slices the sparse index before multiplication. Encoding uses stateless hashing, so constructing the matrix in advance cannot learn future vocabulary. Exclude the same firm, uninformative peer text and identical masked documents or nonempty abstracts. Same-month awards never compete as history. A single primary bank serves all folds. Preprocessors and logistic models remain frozen within the fold.

## Dictionary

- Component position uses the empirical fraction of comparable company-month median awards at or below the current median over trailing 12, 24 and 36 months. At least ten rows are required. Branch is the recorded category, including Multiple. Report counts and the 24-month dollar gap from median.
- The 4B hash space has 262,144 dimensions, English stopwords, unsigned counts and unit normalization. Maximum cosine, average of up to ten positive scores and same-component maximum reproduce the M11 similarity block. One minus maximum is a novelty proxy. Cross-component maximum is retained separately. Zero overlap has missing best similarity.
- Density uses cosine at least 0.2, distinct peer firms and recent minus preceding 12-month counts. At least 0.9 flags possible near copies after exact exclusions. There was one such validation origin. These are similarity screens without human relevance labels.
- Area position and median gap use dense peers over 36 months. Component and technology momentum compare counts and summed company-month medians across adjacent trailing years with ten observations per period. This proxy for activity excludes dissimilar or unavailable documents and cannot measure total government spending. Delay truncates the recent window. Sparse growth and area summaries remain diagnostics.
- M16 uses the six M11 similarity and density terms. Position replaces frozen percentiles in M17. NoTiming adds similarity and density. NoPeers removes both families from M18. Missing continuous inputs use training medians and indicators where learned. Four first appearances lack usable safe text and three lack 24-month position. These tiny slices cannot support conclusions.

## Text and operations

Retain 4B title and abstract masking, including identity tokens, risky later-year and outcome exclusions. The refined channel removes fixed solicitation and Phase language, common administrative phrases, corporate suffixes and long mixed identifier tokens. English stopwords and a training-only 65% maximum document frequency filter complement minimum count three, sublinear TF, unigrams and bigrams with a 5,000 term ceiling. Identifiers may survive and technical codes may be lost. Do not publish terms tied to firms. The hash bank intentionally retains the old representation for comparability.

For future monthly updates append a sparse shard and associated dated keys, preserving stable identifiers or remapping shard-local codes. Query earlier shards and retain a separate time-stamped correction log. Rebuild affected downstream windows when backfills occur. Current implementation builds once per version and reuses the verified bank. Incremental scheduling and live serving remain unimplemented. The all-history similarity channel grows with corpus size. Use bounded query batches and monitor memory before scaling.

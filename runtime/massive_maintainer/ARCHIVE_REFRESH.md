# Exact-range archive adapter

Owned by existing B02/fetch.massive; archive_refresh.py reuses the established
Massive transport (raw persistence, request receipts, pacing and bounded backoff)
and writer lock. No new scheduler or canonical store is created.

Massive custom-bars supports millisecond from/to bounds:
https://massive.com/docs/rest/stocks/aggregates/custom-bars
The adapter sends inclusive minute-start bounds and rejects any returned minute
outside them. Dated reference identity, returned ticker, split-adjusted flag, page
status and complete pagination are validated. Empty intervals remain explicit
unclassified absences; no zero bars, market-open calendar or first-availability
timestamps are invented. DELAYED captures remain labeled, never qualified current.

Admission pins the exact known retained archive, original, staged and indexed/raw
input bytes. Existing records of every kind block absent-range admission; legacy
basis conflicts are never overwritten. Scope completeness is an owner assertion,
not discovery of all possible remote files. Explicit correction permits can apply
only to this adapter's already-qualified record family and matching dated identity.

Every capture and permit is immutable and content addressed. Publication verifies
capture/raw hashes and reconstructs normalized values from those raw responses.
Exact decimal numbers are emitted without binary float conversion. A new archive
record carries stable economic ID, supersedes, source-capture hash, observed minute
and ingestion time. Unknown first availability remains null. Unchanged captures add
zero rows. VWAP outside OHLC or absent VWAP remains retained but density-ineligible.
Price-only moments are neither filled into OHLC nor implicitly replaced.

Publication under the existing source lock retains the original archive and old
manifest as content-addressed recovery artifacts. New bytes are the original exact
prefix plus appended observations/revisions. Expected-head checks guard archive and
placement manifest; staging generation and pending journal precede atomic file
replacement. A crash between archive and manifest causes existing checksum lookup
to fail closed; recover() verifies pinned before/after hashes, completes the same
transaction and never selects an unrelated competing head. No multi-file atomicity
claim is made. Full refresh replay and local readback are required after application.

The requested NVDA.jsonl remains the operator-facing archive. Daily index partitions
remain separate and unchanged by this adapter. The archive is a revision ledger,
not a sorted unique bar array: consumers must select a specific economic head and
supported basis/session, then produce a bounded derived projection. This scoped
adapter does not alter B00's shared per-date storage schema or B06's importer.
The placement route remains archive_available_not_qualified for the mixed legacy
archive; new source-attested rows do not qualify its older content by association.

Private read transport is separate from checksum validation. Do not use a broad
writable workstation share as proof of safe Spark access. DOT must bind an
existing authenticated read-only mount/private transfer to an immutable snapshot
hash and receive a Spark-side checksum/read receipt. No raw GitHub publication,
new public listener, guessed credentials or permissive share is part of this lane.

## Explicit REST adjustment basis
Exact-range admission accepts split_adjusted (backward-compatible default) or unadjusted. The provider query, returned adjusted boolean, normalized rows and persisted permit/capture must agree. Verification rejects a substituted basis; no numeric conversion is performed. Dated instrument reference remains mandatory. Existing cross-basis or connector/legacy overlap cannot be silently superseded. A caller must still establish retained-range absence and supply owner authorization; this is not a generic acquisition permission or current-feed qualification.

# Local archive QC contract v1

Owner: existing B02 / fetch.massive. Implementation: archive_qc.py. Report version
`fetch.archive-qc@1`; row validation version `legacy.minute.validation@4`.
This is a read-only report producer, not a sanitizer that rewrites historical facts,
a source authenticator, a qualified-store publisher or an acquisition worker.

## Risk-based execution

1. Run `python -B -m runtime.massive_maintainer.archive_qc --manifest MANIFEST
   --output PRIVATE_ROSTER_REPORT` for cheap roster path/size admission. No file
   content hashes or record scans are implied by this metadata tier.
2. Select changed or requested high-value input (NVDA first), then run the same
   module with `--ticker NVDA --cache-dir PRIVATE_CACHE --output PRIVATE_REPORT`.
   The placement manifest supplies expected identity/path/hash. Exactly one selected
   file is scanned, never the entire roster implicitly.
3. Repeat unchanged requests reuse the report using expected input hash + QC/row
   version + ticker + request settings, then compare path/size/mtime/ctime. This is
   metadata-based reuse of a previously computed hash, not a fresh byte check.
   `--force` explicitly rehashes/rescans; use it for suspected metadata spoofing,
   unreliable filesystems or independent acceptance. Cache metadata is cooperative
   local evidence, not an adversarial authenticity boundary.
4. `--max-records N` limits parsing but still reads/hashes bytes and counts lines.
   Report inspected/uninspected records explicitly. A prefix scan never proves the
   remainder valid. No scheduled run or continuous service is installed here.

## Evidence tiers

| Tier | Evidence | What it does not establish |
| --- | --- | --- |
| T0 | User asserts Massive; archive source labels counted separately | Provider attestation, original response linkage or adjustment vintage |
| T1 | Exact symbol/grain; integer millisecond minute starts; aware ts agreement; decimal finite nonnegative OHLC/volume; OHLC bounds | Historical instrument continuity or corrected source truth |
| T2 | Numeric-equivalent duplicates; same-time distinct record fingerprints; ordering; anomaly counts and first 25 line hashes | Authoritative vintage selection or automatic repair |
| T3 | Unique observed timestamps, exchange-local dates, PRE/RTH/AH clock windows; optional inclusive requested interval | Exchange calendar, no-trade periods, closed sessions or missing vendor bars |
| T4 | Historical inspection available with diagnostics when input is hash-bound and stable | Qualified interval/as-of/latest eligibility or consumer adoption |

Supported timestamp domain is 2000–2100 UTC years in epoch milliseconds, minute
aligned; seconds and other unsupported eras are rejected rather than inferred.
Stored class labels bar and moment are accepted for structural minute-observation
checks while counted and preserved separately. Bars require complete OHLC. A moment
may carry price/volume with null OHLC; it is never promoted to an OHLC bar. No moment-to-bar semantic conversion
is performed; other classes are reported unsupported, not proven corrupt.
Volume aliases vol/v must agree if both appear. Decimal parsing and fingerprinting
never pass through float or round volume. Equal numeric representations such as
100 and 100.000 compare equal. Other distinct source/basis fields remain distinct.
No dividend/split factor, price vintage or volume unit is inferred. Source labels
and adjusted flags are observations about stored records, not attestation.

Bad rows and conflicts remain in their original files. The report records counts
and up to 25 hashed line references as quarantine diagnostics, not an exhaustive
quarantine extraction. Conflicted timestamps are excluded from interval observations.
Absent minutes mean unresolved absence, never fabricated zero-volume bars. Unknown
adjustment does not forbid historical inspection, but the runner cannot promote
inputs into the qualified resolver. Historical inspection never expires by age.
As-of availability, latest completion/recency, and qualified coverage remain governed
by PURPOSES.json and evidence from the relevant producer/consumer owners.

Reports/cache are private local data-plane artifacts. CLI output cannot target
input paths or the archive root; replacing a non-QC output is refused. Original
archives are opened for reads only, hashed during scan, and checked for metadata
change before/after. A changed or mismatched input blocks inspection eligibility.
No raw rows, private paths or report content belong in public source control.

## Receiver acknowledgment and route enforcement handoff

Existing _MAP and ticker owners should make this sequence the default: request with
purpose/interval/identity -> resolve an exact local route/hash -> record read receipt
with receiver identity and source head -> acknowledge receipt -> separately decide
qualification and integration. Acknowledgment is not adoption; adoption is not
qualified analysis or operational refresh. Parent-reported NVDA and _MAP reads now
acknowledge placement delivery; their turn references remain in the private receipt.
No shared templates, registry or receiver files are modified by this implementation.

Acceptance for shared adoption: reproduce the metadata tier, request NVDA QC,
observe unchanged-cache reuse, and record exact report/hash/version and purpose
limitations in the existing owner plan. Use independent probes for high-risk changes,
not repeated manual full-corpus audits. The same existing source writer remains
responsible for any later justified acquisition; this runner never fetches.


## Prior-work reuse and explicit adaptation

Read #207 ownership correction comment 6835830005 and existing refresh_qc checkout
at 7cf99d37811b259d5f95583e1cec1e1f8ea36aa9. Its ledger_binding.py reconciles
pinned request/apply artifacts; volume_guard.py compares source/candidate exact
volumes. Those are complementary gates, not an existing whole-archive runner.
This module adapts their exact-hash/policy receipt, duplicate-key refusal, bounded
Decimal parsing and fail-closed qualification separation. It does not copy an
unpublished old QC implementation or claim that ledger links were verified here.
No cross-branch import or write is introduced. Existing owned decimal_candidate
supplies timezone and nonfinite rejection; maintain supplies durable report writes;
relocate_legacy supplies the exact placement route. Each report and cache key pins
all four local implementation hashes, schema version and input SHA-256.
Numeric lexemes are bounded to 1024 characters, 1000 digits, adjusted exponent
[-308,308] and absolute exponent <=1000. Unsupported precision reports an anomaly;
it is never rounded. No QA-confirmed field is injected into original archives.

## Concrete refresh continuation within this owner

Target remains regular full-roster refresh, including PRE 04:00-09:30, RTH
09:30-16:00 and AH 16:00-20:00 America/New_York, subject to actual calendar and
provider entitlement. These clock windows alone do not prove open sessions.
1. Replace ticker-wide existing-history refusal with hash-bound interval admission:
   combine retained archive/QC and existing daily index inventory, explicitly
   distinguish observed ranges, unresolved gaps, authoritative closed/no-trade and
   demonstrated absent source ranges. Unknown is not acquisition permission.
2. Add a separately tested existing-day incremental refresh permit with expected
   head, exact requested range, entitlement evidence and owner authorization; never
   re-pull the old archive merely because its index is missing or its dates are old.
3. Reuse the single writer, immutable raw persistence and request provenance for
   every admitted fetch; bounded provider pacing/Retry-After deferral, catch-up
   cursor and crash recovery precede qualified atomic publication. Keep anomalous
   rows and conflicting vintages recoverable, with explicit gap dispositions.
4. Test an inactive Windows repeating task specification targeting five minutes,
   no-overlap lock and resume/catch-up; activate only after the range/admission and
   entitlement path passes and applicable approval is resolved. Independently
   verify actual run receipts; a trigger or supervisor wake is not refresh execution.
5. Ticker consumers use purpose-specific resolver enforcement: current use requires
   completed eligible coverage and bounded recency; historical observations have
   no wall-clock expiry. Delivery, route adoption, QC and current-use readiness stay
   separately evidenced.

Current inspected code require_admission blocks any legacy ticker and existing
indexed dates. No matching workstation task was found by task-name/action scan;
Windows exposes RepetitionInterval but no five-minute schedule was installed or
run. Next bounded repair is interval-aware admission with fake transport tests,
not a live fetch against a fabricated absent range. This is a concrete code/data
contract dependency, not a request for the user to repeat general authorization.

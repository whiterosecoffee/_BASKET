# Retained connector import profile

fetch.retained-connector@1 adapts the existing runtime/ticker_data.py massive_csv_observations CSV field contract. That helper is not called because it coerces floats and synthesizes an OK envelope. Exact raw CSV bytes/hash, decimal values and explicitly unadjusted basis are preserved instead.

This is restricted structural historical retention, not REST/provider attestation or current/point-in-time eligibility. Original response status, pagination, dated instrument identity, split equivalence and first availability remain unknown. Source request reference asserts ticker identity only. No source-family/basis mixing, relabeling or conversion. Overlap with legacy/REST/different identity is rejected; same-profile revisions require explicit correction authority and preserve prior bytes/IDs. Missing CSV minutes do not imply missing trades.

The existing archive_refresh publisher dispatches this explicit profile through immutable raw/capture verification, then uses its existing writer lock, expected-head CAS, manifest binding, backups, immutable generation, pending journal and recovery. It does not update the partition resolver index or automatically qualify consumers. No new poller/store or acquisition path. Capture authorization is owner-supplied evidence, not an authenticated authority service.

Acceptance: isolated negative/profile/precision/revision/CAS/lock/recovery/replay tests plus existing archive regressions. Production adoption requires exact source hash, declared interval/cutoff, owner authorization, unchanged canonical head and no conflicting observations. Prior original source and public/private publication restrictions remain.

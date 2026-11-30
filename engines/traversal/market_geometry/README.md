# Market geometry: supplied observations and bounded minute ranges

`compute_market_geometry(series, as_of, prior_closes=None, *, windows=..., range_start=None)`
is a deterministic B06 calculation over caller-qualified USD observations. It does
not fetch, persist, resolve ticker storage, choose an exchange calendar, or confirm
recovery/battle events. Each observation supplies UTC `t`, positive `low/high/close`
with `low <= close <= high`, and `complete: true` for eligibility.

`windows` is a nonempty iterable of distinct positive integer minute horizons.
Boolean, zero, negative, fractional and repeated horizons are rejected. An iterator
is consumed once and the same horizons are applied to all instruments and ratios.
Each return requires observations at exactly `as_of` and `as_of - N minutes`.
Missing interior minutes do not fabricate a price path or invalidate an otherwise
available two-endpoint return. This differs from #109's contiguous path metrics.

## Boundary supplied by the caller

- Omit `range_start` to describe the supplied observations only. Older sessions or
  premarket observations can affect extrema; this is not a session-recovery label.
- Supply `range_start` as the **inclusive first expected completed-minute label**.
  Both it and `as_of` must be exact UTC minute boundaries, with start <= as_of.
  Every expected minute is required for bounded low/high, distance from low and
  range position; a gap makes these null and emits `incomplete_observed_range`.
- For provider **start-labeled** one-minute bars, completion is start + 60 seconds
  only after completion and availability are established. Keep session membership
  tied to the interval's start. A premarket interval ending at regular open must
  not become the first regular-session interval.
- B02 supplies source qualification, timestamp semantics, approved calendars,
  early-close and extended-session definitions, adjustment basis and provenance.
  This module cannot establish those facts by accepting `complete: true`.

`test_session_contract.py` carries the recovered nine synthetic timestamp vectors,
including both DST offsets and an **assumed** 13:00 early close, plus distinct
interior-gap and missing-return-endpoint cases. These are contract examples, not
provider normalization or exchange-calendar acceptance.

## Consumer and integration boundaries

Range position and percentage distance from low are observations. A confirmed
recovery requires a separately accepted chronological rule. #145 battle events use
frozen discovery-time boundaries; changing extrema here cannot replace them.
`render_compact` retains the range basis and an unknown macro regime.

Use the approved canonical resolver; never copy bars into this subtree or silently
fall back to another archive. The previously reviewed NVDA-only resolver rejects
SPY/QQQ/RSP/IWM/SMH. Until B00/B02 #148 supplies approved anchor routes and actual
provider/calendar evidence, anchor integration remains `BLOCKED_CANONICAL_DATA`.
This is unknown accessible coverage, not proof all observations are absent.

Run from repository root:

```sh
python -m unittest discover -s engines/traversal/market_geometry -v
```

The original eight tests remain alongside the integrated caller-contract probes
and input-validation regressions. Hosted acceptance must name the new source SHA
and actual test count; the historical eight-test pass at `eade884` does not certify
later changes. Keep PR #150 draft while real-adapter and updated CI gates are open.

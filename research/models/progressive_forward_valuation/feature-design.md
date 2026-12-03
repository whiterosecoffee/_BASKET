# Progressive forward stock valuation

## Problem
Annual endpoint valuations do not answer when appreciation occurs. Separate mechanical rolling NTM earnings, conditional early recognition, estimate revisions and multiple changes. The price equation is underidentified: price alone cannot recover both recognition weight and multiple.

## Contract
Inputs, formulas, synthetic examples, and falsifiers are in model.json. Fiscal year-end is required for actual dates. Use dated next-four-quarter EPS where possible; annual interpolation is a proxy, not a literal accounting forecast. For negative EPS or incompatible bases, do not use P/E interpolation without a justified alternative. Model simple total return separately from price return; buybacks enter diluted share counts once. No personalized positions, live prices or consensus claims.

## Parent / prior work
Reuse B04 #328 / PR #316 `calendarize.py` and valuation tier math (pinned in model.json). Feed conditional time-to-target outputs to #297 rotation only after review. Do not duplicate NTM, price data or valuation bands. Compare with #126 portfolio horizons.

## Review
Check endpoint/midpoint arithmetic, monotonicity under rising EPS and constant positive multiple, raw implied weight outside [0,1], non-identifiability, stale data and consistency. In-session arithmetic checked; no external test runner or CI verified. Timing scenarios are assumptions; historical calibration remains pending. No engine or integration claim.

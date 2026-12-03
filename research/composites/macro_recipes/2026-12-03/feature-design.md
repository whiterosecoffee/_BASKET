# Macro compression recipes: contract and limitations

Problem: determine whether current weakness is broad macro repricing or sector
decompression, and whether relief survives an adverse combination of shocks.
Separate (1) recovery to old peaks, (2) retest of recent closing lows and
(3) a fresh loss from the decision price. Their denominators differ.

Input: synchronized positive split-adjusted daily closes/highs/lows for SPY,
QQQ, SMH, IWM, RSP, TLT, HYG, UUP, USO; dated macro/news evidence; a separate
intraday snapshot. Raw bytes and the SHA-256 input manifest remain private.
Output: `model.json` with assumed contributions/ranges and null forecast
probabilities; `backtest-results.json` with major episodes, recipe counts,
future relief and risk summaries, censoring and false alarms; a private daily
trace with a published hash. Keep the large trace outside the public repository.

Prior work: #141/PR142 measure register; #158/PR159 physical supply semantics;
#100 market-context definitions; #339/PR340 paired historical evaluation.
These references retain their existing owners and are pinned in `model.json`.
This is a dated research specialization, not a replacement signal engine.

## Replay

Run `python3 replay.py /approved/private/macro-bars.csv backtest-results.json
--trace-output /approved/private/daily-trace.json` (one command).
CSV contract: `ticker,date,c,h,l`; dates are provider ET session dates. All
nine calendars must match; duplicate ticker/date, nonpositive/nonfinite prices,
or close outside daily low/high fail. Source data must independently pass B02
calendar, corporate action and vintage qualification before forecast use.

Warm-up: December 1–31, 2025. Evaluate every completed session January 2–December
2, 2026 (231 sessions); 253 fetched sessions per ticker, 2,277 observations.
No unobserved December outcome is supplied. Price returns exclude dividends.

Hypothesis thresholds, declared December 3 after examining this year:
USO +10%/20 sessions; TLT -3%; UUP +2%; RSP/SPY -2%; SMH/QQQ -5%.
Macro-only alert = at least two of oil/duration/dollar. Candidate = macro-only
and breadth or semi weakness. Market-only arm = either market confirmation.
These are comparison arms, not optimized or adopted rules. One- and five-session
returns are recorded to expose impulse/regime disagreements; they do not alter
these fixed alert rules after seeing the result.

Primary evaluation samples every 20th session from January 2, on a fixed
calendar grid, so 20-session outcomes within an instrument do not overlap.
There are 12 decision dates and 11 resolved 20-session outcomes. At 60 sessions
these grid windows overlap. Secondary daily outcomes overlap at all horizons.
Do not pool correlated tickers as independent trials. Changing grid offset is
an untested sensitivity, not a favorable result to select after the fact.

For each ticker and horizon 5/20/60, future closes begin at t+1. Future minimum,
maximum and terminal returns are relative to t close. Deep-loss research labels:
SPY <=-5%, QQQ <=-8%, SMH <=-12%. Retest eligibility requires >=5% rebound above
the trailing 60-session closing low, inclusive of decision date; resolution is
a future close <=1.01 times that frozen low. Closing +/-5% first-barrier order
is recorded. Right-censored outcomes are omitted from resolved denominators.
No daily high/low first-touch ordering or executable fill is inferred.

Major episodes are running-peak to trough until the old peak is recovered;
retain SPY >=3%, QQQ >=5%, SMH >=10% drawdowns. An unrecovered episode can include
multiple secondary declines. This prevents inventing new independent episodes
at every local low, but does not enumerate all local selloffs. Narrative labels
at trough are retrospective; only observations through decision t enter
features. The closing trough's future relief return is hindsight description,
not an available trading entry.

## Contribution and range model

For a constant forward earnings horizon, P/P0 = (EPS/EPS0)*(PE/PE0).
Component shocks multiply; log contributions sum. For example, -5% earnings
and -10% P/E produce -14.5%, not -15%. EPS growth/margin, rate discount,
residual risk premium and liquidity assumptions are explicit in each scenario.
Current intraday prices anchor sensitivities; historical closing lows anchor
retests. The model does not subtract peak drawdowns again from current price.

Oil, inflation and policy expectations share a causal chain. Their rate effect
is represented once in the discount-rate assumption. Extra risk/liquidity terms
are residual assumptions, not estimated independent regressors. Joint low/high
endpoints are stress envelopes, not confidence intervals. No fitted causal
factor coefficients, calendar earnings roll, dividend return, or separate
buyback return is claimed. Unknown inputs are null/missing, never zero stress.

## Required next qualification

Preserve failed rules. B02/B03 supply archived releases and first-available
times, economic consensus surprises, real yields, spreads, shipping/insurance,
issuer EPS revisions, and qualified total-return series. B07 #93 freezes
recipe definitions on training years, reserves untouched chronological blocks,
purges cross-split horizons, clusters connected episodes jointly across assets,
and compares against unconditional and market-only baselines. Report precision,
recall, Brier/log loss only for genuine probabilities, interval coverage, false
alarms, delays, missing/censored counts and block uncertainty. Test grid offsets,
lookbacks, shock persistence and costs if making a trading claim. Thirty rows
are not thirty independent episodes. No recipe tuning on the final holdout.

Current confidence: arithmetic locally tested; 2026 price/proxy replay executed;
causal attribution, independent reproduction, historical vintage completeness,
out-of-sample probability skill and operational integration unverified.

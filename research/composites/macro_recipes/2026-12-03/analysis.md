# December 3 macro drawdown and relief assessment

**Retest risk is material, with greater price sensitivity in AI/semiconductors,
but the retrieved evidence does not establish a synchronized new broad-market
breakdown. A numerical probability is not supported by this backtest.** The most
dangerous recipe is lasting physical supply loss plus renewed tightening plus
earnings/funding deterioration. Repeated attacks without incremental supply loss
can coexist with relief, particularly after substantial sector compression.

Data cut-off: one Massive intraday snapshot December 3, 2026, 17:37:04 UTC /
10:37:04 Arizona; completed daily history through December 2. This is a dated
research snapshot, not a live feed. The complete analytical object is
[model.json](model.json); execution results are [backtest-results.json](backtest-results.json).

## What matters now

| Channel | Retrieved observation | Equity implication and uncertainty |
|---|---|---|
| Physical energy | Reuters reports renewed tanker attacks and threats against regional energy infrastructure | Threats are not completed damage. Track net supply after alternate routes and replacement production, not incident counts alone. |
| Buffers and shortages | EIA: crude stocks +3.3m barrels to 422.2m; crude 2% and distillates 8% below five-year norms; refinery utilization 97.8% | Stocks provide a buffer, but refined products and high refinery utilization leave a separate fragility. Crude abundance does not guarantee diesel/LNG availability. |
| Inflation | October PCE +3.8% YoY, core +3.3%; CPI +0.4% MoM after +0.6% | Disinflation is incomplete. October headline CPI YoY is not supplied because BLS identifies missing base-period data. |
| Policy and rates | October Fed minutes held 3.75–4.00% and discussed further tightening; December 3 Reuters put 10-year yields near 5% | Valuation faces an elevated discount-rate burden. Today's falling yield may reflect risk aversion; it does not prove policy relief. |
| Growth | October real consumption approximately flat; next jobs release December 4 | A softer report helps multiples only if earnings and financing remain intact. A demand shock creates a different downside recipe. |
| Dollar | UUP +3.27% over 20 completed sessions | USD translation and financing are headwinds. Yen intervention/deleveraging is a conditional risk, with no retrieved proof of a systemic unwind. |
| Breadth | RSP/SPY +2.26% over 20 sessions, while SMH/QQQ -9.66% | Broad participation has held better than semiconductor leadership. This argues against treating every AI decline as an economy-wide collapse. |
| Energy impulse | USO +7.41% over five completed sessions but -8.04% over 20 | A long lookback hides a renewed shock. Keep level, recent impulse and persistence separate; USO is not a barrel spot price. |
| Funding | HYG price -0.84% over 20 sessions; OAS/repo not retrieved | HYG includes rates and distribution effects. It cannot verify spread widening or a credit crisis. |

Sources: BEA October income/outlays (S01); BLS October CPI (S02); October Fed
minutes (S03); EIA weekly summary (S04); December 3 Reuters energy report (S05),
Iran threat report (S06), global markets report (S07); Massive (S14/S15).
Full URLs, publication/observation times and gaps are in `model.json.sources`.

## Immediate tape versus the retest distance

| ETF | Snapshot USD | Change vs prior close | Nov 20 closing low USD | Return to that low |
|---|---:|---:|---:|---:|
| SPY | 739.73 | +0.12% | 689.81 | -6.75% |
| QQQ | 674.11 | +1.18% | 608.45 | -9.74% |
| SMH | 470.98 | +3.42% | 400.06 | -15.06% |

USO was -2.64% and TLT -0.16% at this snapshot. AVGO was $345.21, +1.43%.
The rebound is observable. Durable resolution of supply, policy and AI earnings
risks is not. These are closing-low retests, not the exact intraday lows.

## Cumulative recipes and mechanisms

Escalation: additional net export/refinery/LNG loss -> higher oil/freight/
insurance -> household real-income and margin pressure -> inflation persistence
and rate repricing -> lower multiples; earnings cuts and refinancing stress can
then compound the price decline. Count the upstream energy/policy chain once,
not as several unrelated additive discounts.

Relief: supply stays mobile despite attacks -> inventories/production absorb
losses -> oil risk premium falls -> inflation expectations and rate pressure
stabilize -> multiples recover. If AI funding and estimate revisions hold,
semiconductors can rebound strongly from compression. Oil falling because demand
is collapsing is not this relief recipe.

Separate AI-specific route: export enforcement, management/regulatory concerns,
monetization disappointment or less certain capex funding -> semiconductor
earnings/risk-premium revision even while broad participation improves. November
is a counterexample to an explanation based on rising oil alone.

Representative exposure channels, not new company investment conclusions:
energy producers may benefit from prices if their own assets/shipments remain
available; refiners depend on actual margins and feedstock access. Airlines and
other energy-consuming cyclicals face cost and demand pressure. AVGO/NVDA and
semiconductor/memory/optics suppliers face rate sensitivity and customer-capex
risk; pass-through, contractual commitments and funding differ by issuer.
Leveraged neoclouds face financing and capacity-conversion risk. Hyperscalers
have larger funding buffers, but capex returns and USD translation matter.
No blanket haircut is applied to all these businesses.

## Scenario sensitivities, not probability forecasts

Ranges below are changes from the snapshot, over roughly 1–12 weeks depending
on the scenario. They are assumed EPS/multiple contributions multiplied together,
not confidence intervals, statistical forecasts, or guaranteed floors.

| Conditions | SPY | QQQ | SMH |
|---|---:|---:|---:|
| Containment, supply normalization, policy/earnings relief | +3% to +9% | +5% to +15% | +7% to +21% |
| Repeated attacks; little extra supply loss | -6% to -2% | -9% to -3% | -12% to -4% |
| Supply shock + tighter funding + AI revisions | -17% to -9% | -23% to -11% | -29% to -16% |
| Sustained regional outage + earnings contraction | -31% to -21% | -37% to -26% | -46% to -32% |

Each contribution assumption, exact endpoint and USD level is in `model.json`.
Severe cases require additional evidence and are not the current default call.
No scenario weights or expected-return average are supplied.

## Executed 2026 replay

2,277 provider rows; nine proxies, 253 sessions each including December 2025
warm-up; 231 evaluated 2026 sessions through December 2. No unobserved year-end
data are inferred. Major SPY episodes, using running closing peaks:

| Peak -> trough | SPY decline | Backdrop documented around trough | SPY relief 20 sessions after trough |
|---|---:|---|---:|
| Jan 27 -> Mar 30 | -9.13% | War expansion, oil shock, easing removed | +12.61% |
| Jun 2 -> Jun 10 | -4.49% | Renewed strikes, inflation, AI unwind | +4.07% |
| Aug 13 -> Sep 16 | -3.06% | Energy inflation and Fed hike | +2.06% |
| Oct 6 -> Nov 20 | -11.46% | AI valuation/monetization doubts and IPO disappointment | Unresolved; 5-session relief +6.25% |

Historical backdrop sources: Reuters S08–S11, retrieved December 3. These
are retrospective associations, not proof that each ingredient caused a measured
share of the decline. Later narrative text never enters historical predictors.
Full QQQ/SMH own-peak episodes are retained separately; their peaks need not
coincide with SPY's. Maximum fetched own-peak closing declines were QQQ 19.90%
and SMH 40.19%; corporate-action qualification remains a source gate.

**Failed hypothesis retained:** on the fixed 20-session grid, the two-of-three
macro rule (oil up, duration down, dollar up) issued two alerts, both false for
a subsequent SPY loss >=5%, and missed the one such grid outcome. Adding market
confirmation reduced alerts to one, still false, and still missed that outcome.
There were 11 resolved grid outcomes, not 211 independent trials. The secondary
overlapping daily sample generated 43 macro alerts, eight hits and 35 false
alarms. These overlapping counts cannot become today's probability.

The broad lesson is not to add stresses into an arbitrary risk score. Account
for timing, changes versus expectations, persistence, earnings resilience, and
whether markets have already repriced the shock. Full economic-release/event
vintage backtesting remains incomplete; this execution is the price/proxy layer.

## What would change this assessment

Raise concern on confirmed additional net supply loss lasting several sessions,
renewed energy/freight acceleration, higher expected/real rates, verified credit
deterioration, broad participation rolling over and AI estimates/funding weakening
together. Confidence in relief rises if throughput normalizes, input costs and
rate pressure ease without earnings cuts, and breadth holds through adverse news.

Upcoming Arizona times: jobs December 4 at 06:30; FOMC decision December 9 at
12:00; CPI December 10 at 06:30 (BLS/Fed calendars S12/S13).

Next: existing B07 #93 receives frozen recipes and this adverse result; B02/B03
must qualify historical vintages and missing variables before multi-year purged
holdout evaluation. Six local chronology/censoring/input/denominator tests pass.
Independent reproduction and calibrated retest probability remain pending.

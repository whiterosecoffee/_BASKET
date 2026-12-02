# Historical self-relative state: comparison and evaluation framework

This is the controlling research evaluation guide for B06 #154. It extends RESEARCH_CONTRACT.md, PAIRED_REPLAY.md and VALIDATION_AND_HANDOFF.md; it is not a canonical schema, second engine or trading score. Baseline reviewed: `c7baf54cd5b48746cda1813471c424014cacd8cf`. Operational status and method approval require live owner receipts.

## 1. Purpose and boundaries

Measure whether completed-daily historical state adds information beyond the existing traversal baseline. A usable finished outcome can be positive, null, negative or insufficient evidence. “Not run” is not a negative result. Better classification is not automatically useful execution or profitable trading.

Keep three independent axes:
- **Measurement:** what was observed/derived, in what units and at what cutoff.
- **Evidence:** whether source custody, arithmetic, replay and outcomes support the claim.
- **Decision relevance:** what a qualified consumer may do with it, under its own policy.

Neither an extreme percentile nor an evidence-support score is a rebound probability. No composite conviction score is introduced.

## 2. Concept review and integration of perspectives

| Perspective | Useful question | Reuse and interpretation | Remaining evidence |
|---|---|---|---|
| Self-relative geometry | How far is price from its own completed-session baseline? | SMA10/30/200 displacement; separate horizon alignment from market-relative returns | Held-out incremental information |
| Trend and approach | Is the baseline changing, and is price closing the distance? | Five-session MA slope and distance velocity; price drift and denominator drift are distinct | Redundancy and same-cohort comparison |
| Volatility and distribution | Is displacement large in ATR units or unusual in prior history? | Wilder ATR and past-only rank with ties/window count | Revision-consistent series; conditional value beyond distance |
| Path and participation | What occurred inside the range, with what turnover? | Existing #109 metrics, #150 geometry, #99 journal; no new polling or storage | Approved source-to-consumer composition |
| Event morphology | Which independent episode is being evaluated? | #145/#144 contact, stabilization, break/reclaim and ambiguity rules | Frozen episode IDs and label clock |
| Market context | Is movement common to benchmark/sector or ticker-specific? | B17 #100/#101; return spread is not causal or beta-neutral alpha | Same daily horizon, calendar, source vintage and estimation cutoff |
| Historical analogues | What happened after comparable past states? | B07 conditional cohorts and resolution records | Denominator, censoring, overlap control and uncertainty |
| Decision utility | Would the added information change a permitted action beneficially? | Separate cost/missed-rebound/downside study, only after feature evidence | Explicit user objective, feasible prices/costs and held-out policy |
| Data and contracts | Could this result have been known at the stated time? | B02 immutable manifests, revisions, adjustment/FX and calendar; B00 port | Real canonical corpus and exact-method ruling |
| Evolution and orchestration | Does a new observation justify another effect? | Existing improve-loop/Dot work identity and readback | Current source/owner receipt; no duplicate owner or invented progress |

Live dependency reconciliation at review: PR109 metrics and PR101 market context are merged. PR145 episode/UI research, PR150 geometry and PR99 producer/journal remain open drafts. Merged context does not establish this daily adapter. B00 #183 records a new-minute-file storage ruling, not enforcement or complete legacy/daily migration. Keep daily reader placement with B00/B02; never infer it from a minute-path ruling.

The offline eight-view range UI belongs to PR145, not PR160. Use it as a separate presentation consumer; do not copy it into the state calculator. Missing source availability must stay visible in the UI.

## 3. Smallest practical module boundaries

1. B02 reader resolves identity and completed exchange sessions, revisions, available/ingested cutoffs, homogeneous adjustment/currency, gaps and manifest hashes. Only its approved writer persists source observations.
2. B06 pure daily projection consumes the qualified bounded slice; returns descriptive values/nulls and method/input identity. The current oracle is a mathematical reference, not the production port.
3. Existing B06 traversal and event modules provide their own measured features and frozen episode references.
4. B17 supplies separately versioned aligned context.
5. B07 joins later outcomes and conducts incremental research/calibration. A feature calculation must not load future labels.
6. B01 independently verifies exact-source and composed behavior; Dot routes by existing owner and reads terminal receipts.

These are ownership boundaries, not six new services. Shared envelopes remain B00-owned. The research JSON worksheet is a document, not a new universal wire schema.

## 4. Critical comparison: novelty must survive simpler explanations

For a five-session slope and N-session average:

`SMA_N(t)-SMA_N(t-5) = (sum(P[t-j],j=0..4)-sum(P[t-N-j],j=0..4))/N`.

Thus slope encodes the difference between entering and leaving price blocks. If baseline inputs already reconstruct those blocks, feature novelty can disappear; nonlinear model capacity or normalization can still change fit without creating new raw information. Compare with a simpler lagged-price/momentum control when those inputs exist.

A discriminating arithmetic example: A has35 closes at100; B has5 closes at90 followed by30 at100. Both have today's SMA30=100, distance=0 and identical recent five closes. A's five-session SMA30 slope is0; B's prior SMA30 is2950/30, producing100/59 percent (about1.695%). This distinguishes slope from recent momentum, not from every possible traversal baseline. It establishes no future-outcome advantage.

Historical rank is deterministic given current displacement and its prior reference distribution. Across times/tickers the distribution may change, so rank need not be redundant with displacement alone. Test it conditional on displacement and reference-distribution/vintage information. Do not assert independent alpha from a monotone transform, and do not dismiss all context merely because rank is monotone at a fixed reference.

## 5. Comparison tools

| Tool | Inputs | Output | What it cannot establish |
|---|---|---|---|
| Existing30-case unittest suite | Synthetic source at a pinned SHA | Arithmetic and input-boundary regressions | Market lift, actual calendar/revisions, profitability |
| evaluation_matrix.json | Cited source/check/owner evidence | Evidence-support vector, candidate dispositions and missing gates | Production approval or a trading score |
| Primary paired T0/T1 study | One frozen, qualified episode cohort | Incremental metrics at matched alert budget | Causality or execution utility |
| M0–M5 ladder | Same cutoffs and disclosed eligible subsets | Interpretation and sensitivity to feature groups | Added value over traversal unless the paired control exists |
| Negative controls and ablations | Predeclared candidates and train-only transformations | Redundancy/leakage diagnosis | Proof from post-hoc cherry picking |
| Purged walk-forward/date-block intervals | Episode clusters, dates and outcome horizons | Dependence-aware uncertainty and stability | Reliable thin-sample probabilities |
| Independent composed replay | Real approved reader through output, revision cases | Source/temporal integration evidence | Entitled persistent operation |
| Receiver/Dot receipt | Exact assignment, result and source pins | Delivery, review and next-owner state | Completion from dispatch alone |

Reuse the current unittest runner and approved B07/B01 tooling. Maintained statistical libraries may be selected by those owners; this package adds no optimizer, dashboard, bootstrap service or script.

## 6. Evidence scoring matrix

The machine-readable matrix uses the existing _PATTERNS 0–3 anchors:0 no support/conflict;1 specified unresolved;2 reproducible concrete mapping/check;3 independently demonstrated reuse by a distinct second service. Unknown is null where a comparison cannot be made; it is never silently converted to zero.

The ten dimensions are separate evidence questions. Do not sum them into a completion percentage. Arithmetic/conformance currently have narrow level2 evidence; canonical custody, episode and composition contracts remain specified; empirical increment and decision utility have no demonstrated result. Exact citations and limits are in evaluation_matrix.json. These are support classifications against published artifacts, not new self-ratings.

The earlier 19/50 product diagnostic and execution audits remain dated historical planning judgments. They are not numerically comparable to this vector and cannot certify promotion.

Feature candidates carry null held-out lift until measured. Their priority is the registered study order, not an invented numerical ranking. Optional owner-defined weights may rank already-qualified research followups, but must be declared before results, sensitivity-tested, and must never override a failed source/temporal/ownership gate.

## 7. Experiment admission and preregistration

The worksheet deliberately leaves primary horizon, primary metric, minimum independent episodes, minimum useful effect and alert budget null. The B07/B06 owners must freeze these before reading holdout outcomes; no arbitrary minimum of30 ledger rows is sufficient by itself.

Admission requires:
- Stable instrument/venue and exchange calendar; regular/extended-session policy; original currency and dated FX if needed.
- Completed daily bars, source entitlement/class, original observed/effective/available/ingested times, correction identity, adjustment policy and immutable input manifest.
- Requested recent200–500-session slice. An input of 500 bars gives at most301 SMA200 distance values; a strict 252-prior rank requires 452 bars. The remaining values are correlated, not independent episodes.
- Label ontology, onset/resolution clock, horizon, breach/reclaim ordering, censoring and ambiguity policy.
- Chronological split across dates/tickers, purge outcomes crossing the boundary, keep each episode together, and freeze selection/tuning using training only.
- Same candidate universe and paired common eligible cohort; explicitly account for attrition by ticker, date, horizon and missingness.

Availability unknown permits separately labeled retrospective description, not strict point-in-time qualification. Later retrieved history cannot be backdated. Excluded observations and censored outcomes remain in the eligibility ledger with reasons.

## 8. Primary test and evaluation outputs

T0 = frozen existing traversal baseline. T1 = identical baseline plus only completed-daily SMA30 five-session slope. Hold model procedure, episode IDs, dates, alert budget and training-only threshold policy fixed. Apply later candidates one at a time before interactions.

Return:
1. Full candidate and eligible episode counts, disjoint train/test dates, class counts, censoring and exclusions.
2. Per-class precision/recall, false-reversal confirmations with denominator, detection delay, and MAE/MFE where the outcome definition supports them.
3. Paired metric deltas with date-block uncertainty; block length and resampling policy fixed from training/dependence analysis.
4. Stability across held-out periods/tickers/regimes only where sample support permits; ETF/equity and young-listing limitations explicit.
5. All candidate and threshold attempts, including failures; multiple-comparison control or clearly exploratory labels.
6. Prediction calibration only when actual probabilities are emitted under B07 approval. Classification improvement alone grants no probability interpretation.
7. Utility/cost findings only for separately approved executable policies; spread, slippage, fees and missed rebounds must be included.

A primary metric can be chosen from the documented per-class measures or a predeclared aggregate. It is not selected after observing which favors T1.

## 9. Decision table

| Result | Disposition |
|---|---|
| Source/temporal/ownership gate fails | BLOCKED; preserve evidence and route exact owner |
| Adequate conformance, no historical experiment | RESEARCH_REFERENCE; no lift claim |
| Insufficient independent episodes or uncertain effect | DEFER or descriptive-only with exact insufficiency |
| Candidate fails useful-effect/stability criterion | REJECT for signal promotion; retain explanatory metadata only if useful and labeled |
| Candidate robustly meets predeclared held-out criterion | PROPOSE_ADOPTION to B00/B06; not automatic deployment |
| Composition verified, explicit integration authorized, main checks pass | INTEGRATED for that bounded increment |
| Qualified persistent producer/consumer and entitlement proved | OPERATIONAL only for the evidenced scope |

A null/negative empirical result can close the research question. A green branch cannot close source custody, adoption, release or independent receiver gates.

## 10. Failure-oriented case catalogue

evaluation_matrix.json contains 12 cases. Cases already represented by synthetic tests are distinguished from designed integration/empirical cases. Especially important: gaps absent from supplied rows need the real calendar reader; calendar_validated=True is an attestation, not a calendar check. Missing ingested_at/revision resolution is delegated, not validated by the reference oracle. Per-feature reason codes and a qualified output envelope remain production-contract work.

The rater-coverage failure from W0 is analogous to, but not a market test of, missing analogue episodes. Empty evaluator inputs are unratable, not zero scores. The missing-then-published curation receipt demonstrates why stale blockers must be read back before another effect.

## 11. Research-worker instructions (complete task-scoped version)

1. Read live source issue/PR, root guidance, exact current head and existing owner claim. Apply Dot QUALIFY Q1–Q7; STOP is a valid evidenced outcome.
2. Identify one specific unresolved hypothesis, its baseline, candidate and discriminating case. Search existing measurement/provider contracts before creating anything.
3. Read evaluation_matrix.json and the registered comparison. Fill only fields supported by evidence; leave unknowns null with a reason.
4. Inventory approved inputs before fetching. Use B02's resolver; no raw bars in this research subtree, no unapproved archive fallback or second store.
5. Refuse source/time/adjustment gaps. Keep source-qualified replay separate from retrospective reconstruction.
6. Execute only the authorized check. Record exact command, SHA, inputs, test/episode count, skips, failures and output evidence. Tests that did not run remain unexecuted.
7. Compare the same cohort and alert budget. Diagnose redundancy/eligibility changes before attributing improvement. Do not tune thresholds on holdout.
8. Update the existing owning record; retain failed attempts and distinguish implementation, acceptance, integration, operation and receiver access.
9. Post a bounded receiver packet through the supported existing owner route. A posting or acknowledgment is not result acceptance. Do not claim a native session was launched.
10. Read terminal evidence before advancing. Same work key and unchanged inputs/receipt means maintain, not arbitrary new tests or repeated approval comments. A changed source or ruling reopens only affected gates.
11. Publish branch changes with expected-head protection and verify remote bytes. No merge/release without explicit authorization.
12. End with current item/state, next action, exact blocker/default and observed loop metrics. Do not inflate ratings or claim an unattended process that has not been verified.

## 12. Resolved and remaining work

Resolved in this formalization: stale blanket “independent tests not run” language; ambiguous use of the historical19/50 total; uncontrolled feature ranking; confusion between M0–M5 and the traversal-only paired control; missing comparison/receipt fields; undocumented redundancy and attrition checks.

Still external: B00 exact-method ruling; real canonical paired corpus and calendar/revision proof; frozen labels; B07 held-out results; B06 production adoption; independent composed/release/main evidence. Each retains its existing issue owner. No issue is closed merely because this guide records its gate.

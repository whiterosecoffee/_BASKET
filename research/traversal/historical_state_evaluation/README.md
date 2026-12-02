# Historical-state comparative evaluation workbench

B06 issue #339; dedicated branch work/339-historical-state-evaluation.
Scope: research/traversal/historical_state_evaluation/**. This complements
#154/PR160; it does not replace its oracle or promote its formulas.

## Concept review and integrated perspectives

| Perspective | Useful contribution | Invalid inference | Receiving owner |
|---|---|---|---|
| State mathematics | displacement, slope, persistence, ATR, prior rank | percentile equals rebound probability | B06 #154 |
| Traversal/path | range, turnover, directional efficiency | notional equals signed flow | B06 #108 |
| Event morphology | immutable boundaries, ordered breach/reclaim | hindsight boundary chosen from resolution | B06 #144 |
| Market context | independently aligned benchmark comparison | ratio return is beta-neutral alpha | B17 #100 |
| Source custody | revision/calendar/adjustment-qualified observations | retrieved later means available earlier | B02 #148/#183 |
| Evaluation | paired incremental discrimination | synthetic correctness proves historical lift | B07 #93 |
| Human presentation | interpretable range/context views | attractive chart proves calibration | B06 #144/PR145 |
| Architecture | one pure port and pinned evidence | structural acceptance approves exact math | B00 #103 |

## Scoring matrix

Score EACH dimension separately: 0 absent; 1 specified; 2 executed synthetically;
3 independently verified on qualified history; 4 repeated held-out evidence.
Use null when not inspected. Each score needs a pinned evidence reference,
count/denominator, evaluator identity, limitations and contrary cases.
Dimensions: provenance; point-in-time validity; arithmetic; event independence;
incremental discrimination; uncertainty; robustness; usability; modular reuse;
operational qualification. No average, weighted composite, deployment percentage
or trading score is defined. A historical score cannot be earned by CI alone.
Source provenance, leakage and episode independence are hard gates: a high score
elsewhere cannot compensate. Prior19/50 and40/50 assessments concern different
objects and scales; do not combine or silently rescore them.

## Comparison protocol

Primary arms: existing traversal baseline versus exactly the same baseline plus
five-session SMA30 change. Last available completed daily session only; identical
eligible episode IDs, labels, training procedure, dates and alert budgets.
Freeze thresholds and tie handling on training data. Split dates jointly across
tickers, retain connected episodes and purge training outcomes crossing splits.
Keep unresolved, censored, excluded-quality and ambiguous ordering counts outside
the resolved metric denominator. Score compression at observation; later classes
at their independently frozen resolution clocks. November2–4 inspected examples
remain exploratory. Add B17 as a separate arm; additional features individually,
with multiple-comparison accounting. Negative or unstable lift retains baseline.

For each class report TP/FP/FN, precision, recall, false reversal confirmations,
delay from onset, missingness and date-block uncertainty. Do not select only
reversals or successful stabilizations. Maintain a frozen input/config/source
manifest plus explicit raw-versus-adjusted policy and point-in-time revisions.

## Executable tool and limits

`python3 -m unittest discover -s research/traversal/historical_state_evaluation -v`

`python3 research/traversal/historical_state_evaluation/evaluate.py < derived.json`

Input is a nonempty JSON array. Each row has a unique episode_id and literal
boolean truth/baseline/candidate fields for ONE predeclared class. Same rows make
the cohort paired; equal alert counts are enforced. Missing labels, duplicate IDs
and numeric booleans fail closed. Run separately for each class after recording
all exclusions. Output has exact counts and null undefined denominators.
This minimal scorer does NOT fit thresholds, generate episodes, perform purging,
verify manifests, estimate uncertainty or compute delay. Those stay explicit
nulls until separately implemented and verified; never label this full replay.

## Improved receiver instructions / Dot development packet

1. Resolve current #154/PR160, #339 and exact source SHA; inspect ownership first.
2. Verify corpus and manifest through #148/#183 before any fetch or replay.
3. B00 #103 explicitly approve/revise/defer exact method, separately from research
   publication. Do not block mathematical review on unavailable historical lift.
4. B06 #144 returns frozen episode IDs, observation/resolution times, class rules,
   excluded/censored counts and source hashes. B07 #93 supplies held-out alerts.
5. Run the scorer on identical one-class rows and equal budgets; independently
   check leakage and denominator provenance. Acceptance includes adverse and
   null results, not a minimum positive gain.
6. B01 #98 reproduces source checks; record exact SHA, commands and real counts.
7. Keep #154 source math, PR145 visualization and this derived scorer distinct.

Valuable coordination insight: repeated concurrent saves and pushes raced on
#154. Use one active editor per branch and explicit source-head reconciliation;
reject non-fast-forward rather than force-pushing. Handoff availability, component
correctness, source qualification and production integration are separate states.

Outstanding external decisions are not resolved by these instructions: #103
method approval, #148/#183 history, #144 episode freeze, #93 empirical lift.
No market data fetched, probabilities invented, main merge or live service.

# Admission review, comparison and archive packet

Owner: existing B00 admission source worker; PR267. This is the user's requested
2026-12-02 review increment, confined to `orchestration/execution_admission/review/**`
on `work/local-20261112-execution-admission-portable`. It does not resume the parked
implementation writer or supersede the existing receiving continuation. Current
main was read at `840597e933cfe07282a4c6c6aaded0fb99d2af01`; 111 open PR inventories
showed no competing changes to this subtree. The implementation under review is
`f2deb11d2ac0e7b412ca0ba0f60064113729ccb1`, not an integrated main component.

## Concept review across perspectives

| Perspective | What works | Remaining failure boundary / acceptance |
| --- | --- | --- |
| User outcome | Clear scoped request and deterministic rejection reasons | A correct receipt must reach an accountable consumer; public posting alone is not delivery |
| Controller authority | Complete request hash, policy and identity pins | A caller can fabricate pins; authentic authority must originate outside this pure evaluator |
| Security | No execution, network, credential or data effects from evaluation | Separate collector authenticates evidence; executor enforces paths, junctions and permissions |
| Concurrency | New/transfer reject active writers; continuation matches one session/lease | Snapshot checks do not acquire locks; executor needs atomic fencing and immediate recheck |
| Data quality | Schema, hash and freshness dimensions are distinct | Hash equality does not prove semantic correctness, coverage, entitlement or observation truth |
| Recovery | Unknown prior effects block; replacement acknowledges exact request | Durable journal, checkpoint reread, schedule target, coalescing and crash recovery remain external |
| Protocol design | Strict field sets and explicit offline parking | Draft-v1 shape tightened during development; receiving adapters must pin schema bytes and reject drift |
| Review/QC | Negative and repeat tests; failed attempts retained | Initial broad tests missed invariants; require adversarial cases for every safety boundary |
| Privacy | Portable public branch excludes private state and original history | Scan full reachable publication history as well as final diff; keep routing and runtime records private |
| Operations | Concrete host/worktree/branch identity | No actual launcher enforcement, independent lease service or scheduled acceptance established |
| Governance | Owned folder, branch, PR, no merge | Public registration denial remains separate; do not use PR creation as evidence that registration succeeded |
| Efficiency | Reusable compact checkpoint and source pointers | Repeated unchanged polling/comments did not advance ownership; token/time savings remain unmeasured |

The source packet and orchestrator cross-reference are public and durable:
[source packet](https://github.com/whiterosecoffee/_BASKET/pull/267#issuecomment-7000012156),
[receiver request](https://github.com/whiterosecoffee/_BASKET/pull/264#issuecomment-7000086868).
They establish preparation and publication, not attributable receiver acceptance.

## Scoring matrix and reproducible evaluation

Scores are editorial maturity judgments with cited source evidence, not measured
reliability, completion probability or authorization. Anchors: **0** contradicted
or absent implementation; **1** documented/proposed; **2** partial implementation;
**3** repeatable local verification; **4** independent exact-revision and relevant
integration evidence. **null** means unknown, never neutral. Apply the anchor to
the dimension as a whole: passing unit tests cannot score runtime ownership 4.

| Dimension | Weight |
| --- | ---: |
| Contract | 15 |
| Authority | 15 |
| Ownership | 15 |
| Inputs | 10 |
| Recovery | 10 |
| Privacy | 10 |
| Verification | 15 |
| Delivery | 10 |

`assessment.json` is the dated owner assessment. The tool emits assessed score,
assessment coverage and lower/upper bounds across unknown dimensions. Coverage
means scored dimensions, not authenticated evidence. Known scores require evidence
references; hard-gate passes require matching revision and references. Neither
rule authenticates a citation. Hard gates remain visible even with a perfect
score. Comparison preserves candidate order and never selects a winner silently.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
python orchestration/execution_admission/review/evaluate.py orchestration/execution_admission/review/assessment.json
python -m unittest discover -s orchestration/execution_admission/review -p 'test_*.py'
python -m unittest discover -s orchestration/execution_admission -p 'test_*.py'
python -m unittest discover -s orchestration/tests -p 'test_worker_protocol.py'
```

To compare actual candidates, provide multiple independently assessed objects in
`candidates`, each with an exact revision and the same complete dimensions/gates.
Do not score a hypothetical integration as already implemented. Compare unknown
coverage and blocking gates alongside scores. The CLI reads one local JSON file
and writes JSON to stdout; it does not publish, launch, modify inputs or fetch refs.

## Alternatives and decision

| Option | Benefit | Cost/risk | Disposition |
| --- | --- | --- | --- |
| Continue pure validator only | Deterministic portable contract, low side effects | Cannot resolve runtime trust or delivery | Keep as reusable component; not an operational endpoint |
| Integrate through existing controller/adapter | Reuses actual ownership, identity and execution machinery | Requires authentic lease/run bindings and receiving owner | Preferred next step once owner acknowledges exact source |
| Build a second launcher here | Locally controllable implementation | Duplicate ownership, inconsistent leases and schedules | Reject absent explicit cross-domain allocation |
| Relax missing lease/authentication checks | Appears to unblock demonstrations | Turns unknown evidence into authority | Reject; use explicitly non-operational disposable demonstrations |
| Archive source with open handoff | Preserves work and prevents dual writers | Receiver may lack context unless packet is acknowledged | Source can be parked; completed transfer must remain unclaimed |

## Clarified operating instructions for this component

1. Read compact revision/scope/receipt fingerprints before full histories. If
   unchanged and blocked externally, do not rerun suites or repost unchanged status.
2. Separate requirement, declared intent, observation, authority and acceptance.
   Each claim names its source revision, evidence class and actual remaining gate.
3. Before writes verify the existing owner, own branch/worktree and exact paths.
   If receiver ownership is uncertain, keep implementation parked; review artifacts
   are not permission to resume that implementation or another owner's files.
4. Construct adversarial tests from invariants before implementation. Stop a
   dependent pipeline on any nonzero exit. Generate pass evidence only after the
   runner returns success; preserve failed attempts and correction lineage.
5. Pin request/schema bytes and collector identity; do not treat a trusted-looking
   identifier or hash as a signature. Recheck state under a real lease before effects.
6. Transfer requires separately recorded source retirement and receiver acknowledgement
   of exact revision, scope, available inputs and outstanding work. If transport is
   unavailable, record undelivered once and ask the controller for the existing route.
7. Public source gets portable code and sanitized evidence only. Private receipts,
   runtime registries, paths, credentials and conversation identifiers stay private.
8. Do not conflate component testing, independent review, merge, deployment,
   scheduled execution or operational acceptance. This component cannot grant any.
9. Do not retry denied registration/publication actions without the specific changed
   authority required by their gate. Do not substitute another object to hide denial.
10. Close out with exact revision, actual checks, blockers and one next action.
    Archive only after durable preservation; accepted handoff requires receiver proof.

These are local component instructions, not replacement global Project Instructions,
canonical schemas, shared policy or a newly assigned runtime role.

## Archive readiness and owner handoffs

Preserved: original eight implementation files, failure history, public PR267,
source retirement declaration, review matrix and runnable comparison tool.
Unresolved: receiver identity/acknowledgement, authentic observation adapter,
exclusive lease/fencing, scheduler binding and actual launcher acceptance,
public task registration, independent acceptance of this review increment,
composition with current main and any authorized merge. None is silently closed.

Existing destinations: Dot/B00 controls allocation; #32 controller and #78 adapter
owners handle the execution boundary; Handoff PR264 coordinates acknowledgement;
B08/#34 owns runtime/deployment; B01 owns shared CI/integration. These identify
domains, not verified active receiving sessions. No new worker is created here.

Direct parent notification was attempted during this review and returned HTTP 404
before invocation. That attempt is **not delivered**. The existing PR channels
remain the available public coordination route; do not publish private routing
details to compensate. UI access earlier timed out; approval was not inferred.

ONE next action: Dot/B00 reconciles the existing receiving continuation and returns
an attributable acknowledgement of the published review and implementation scope,
or explicitly records that the source is archived with transfer still unresolved.
This source session may remain parked; no tool here establishes actual session
archival, global writer cessation or receiver acceptance.

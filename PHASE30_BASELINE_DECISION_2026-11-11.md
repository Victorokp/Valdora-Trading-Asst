# PHASE-30 BASELINE DECISION — 2026-11-11

**Status: DECISION RECORDED (append-only).** This document is committed once and never amended.
Any correction, supersession or reversal must be a *new* record that cites this file's commit; this
text is not to be edited in place.

**Decision.** The historical Phase-31 execution remains tied to the original Phase-30 preregistration
commit `3831031f02938125fd34d9e18eb9ce2562fe992e`. The later G1–G4 amendment at
`9fb845db6aab62a6320257c0b84be976eab6230f` does **not** retroactively become the authorization
baseline for that execution. All three original production pins stay exactly as recorded in
`phase31/phase31_execute.py` and are not re-pointed by this decision.

## 1. The pins, as they stand

| Constant | Value | Meaning |
|---|---|---|
| `P30_COMMIT` | `3831031f02938125fd34d9e18eb9ce2562fe992e` | Phase-30 preregistration, 2026-09-26 14:03 |
| `P29_EXP_COMMIT` | `a3dc35ee9a51d42dd3c56f239deac9cd60d726e9` | Phase-29 experimental artifacts, Tier-1 manifest |
| `P29_DOC_COMMIT` | `2011d2385b525be92d5e39fcb214ee44661a7479` | Phase-29 Tier-2 documents |

Related commits, for the record:

- Phase-31 preregistration — `576bec1b`, 2026-09-26 14:13
- Phase-31 execution — `76e9c3eab3a179dd6d21c5556c74d97a9fa451a0`, 2026-09-26 **14:47**
- Phase-30 G1–G4 amendment — `9fb845db6aab62a6320257c0b84be976eab6230f`, 2026-09-28 **07:48**

## 2. Phase-30 documents: pinned baseline versus the amendment

| Document | Blob at `3831031f` (the pin) | SHA-256 of pinned content | Blob at `9fb845d` / current tree | SHA-256 of current content |
|---|---|---|---|---|
| `PHASE30_SPECIFICATION.md` | `719c2f62b09b90d96a7e822a673aeeb0baede25b` | `ab332a4ae92ea9306e15142901eca7d3947fe98ea53eefbf2d675f8534da44ba` | `d81c2d46e3636c11b3e9cbb15a742f5b221bb2f1` | `a7cf18fad23886cb62a524c6900aff7936ec0c889a6e2171b4c3199b20658272` |
| `PHASE30_EXPERIMENT_REGISTRY.md` | `d21f394bd04041e52635c6c6fa84fb64a682bf59` | `f7487337de0e02623c32a55be2a5a231a970d11ecaf7e4fae270f93baeb0a291` | `82923a35d89ad9c2c8139262b114ae1ec348f19f` | `db4b0e55661c676877789a7ce46a9df6595a8002a16dfe1ec75c51aa0d4df886` |

Those two mismatches are exactly what the pre-execution gate reports as `p30=False`. The gate is
correct: the working tree no longer matches the baseline the original run was gated against. This
decision keeps that mismatch visible rather than removing it by editing the pin.

## 3. What is decided, in order

1. The original Phase-31 execution remains **historically tied** to the original Phase-30 baseline
   `3831031f`. That is the only baseline against which the 2026-09-26 run was authorized.
2. The G1–G4 clarification addendum was authored **after** that execution (2026-09-28 vs
   2026-09-26) and is therefore not part of the original authorization.
3. The amended documents **may be considered** as the baseline for a *future, separately authorized*
   execution. Considering them grants nothing by itself.
4. **No retroactive authorization is granted.** The amendment neither validates nor invalidates the
   original Phase-31 result, and it does not restate that run under a newer baseline.
5. The existing Phase-31 result and its protocol deviations remain **unchanged**: the original B1
   artifacts and the separately recorded B1 corrective artifacts both stand, the C3 registry-defined
   recovery requirement remains 17 trades (18 inclusive), and D2 remains **UNKNOWN**.
6. A future rerun requires explicit authorization and produces a **new immutable execution record**;
   it may not be represented as a correction of, or replacement for, the original record.

## 4. What this decision does *not* mean

The Phase-31 executor now fails closed (§ `PHASE31_GATE_FAIL_CLOSED_REPAIR.md`), so a rerun no longer
destroys the historical runtime log. **That safety improvement is not validation.** The gate still
fails; no determinism evidence exists for Phase 31; nothing here upgrades any finding, and nothing
here is evidence that the strategy has an edge or is tradeable. The 115-trade sample, the
execution-timing fragility, the multiple-testing exposure and the absence of forward validation all
stand unchanged.

## 5. Minimum requirements for any future rerun

A rerun is not authorized by this document. If one is ever proposed, it must satisfy all of:

1. **Exact Phase-30 commit and document hashes** named in the authorization (the two documents in §2,
   by Git blob and by SHA-256), so it is unambiguous which baseline the run is gated against.
2. **Explicit authorization date and decision record** — a committed, append-only document naming the
   authorizing party and the date.
3. **Exact Phase-31 code commit** — the full SHA of `phase31/phase31_execute.py` (and any correction
   script) that will run.
4. **Frozen inputs, seeds and thresholds** — the Golden Reference, dataset and ledger hashes, the A1
   seeds, `B1_SEED`, and the resample/permutation counts, all stated up front and unchanged at run
   time.
5. **Defined scope** — which analyses are rerun, which are consumed read-only (B2), and which are
   explicitly out of scope.
6. **Separate output directory and runtime log** — a new path that is not `phase31/results/`, so the
   2026-09-26 artifacts cannot be overwritten even accidentally.
7. **Append-only record linking the new execution to its authorization** — authorization commit,
   code commit, environment, and artifact hashes, committed once and never amended.
8. **No overwriting of original Phase-31 evidence** — `phase31_runtime_log.json`, both B1 artifact
   sets and every other committed result file stay byte-identical; the new run writes only to its own
   directory.

Until such an authorization exists, the correct behaviour is the current one: the gate fails, the
diagnostic is written beside the run, and the historical evidence is left alone.

---

*Recorded 2026-11-11 on `main` at `770c361147c49a877b6c7fb16e7c4c60f079ee16`. No rerun was executed,
no pin was changed, and no historical artifact was touched in producing this record.*

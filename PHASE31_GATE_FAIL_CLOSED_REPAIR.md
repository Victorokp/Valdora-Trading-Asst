# Phase-31 integrity gate — fail-closed repair (2026-11-11)

**Scope:** safety of the Phase-31 executor. This note does not authorise a new Phase-31
experiment, does not re-open Phase 31, and does not start Phase 32 or Phase 33.

## 1. The original pin, and why it is unchanged

`phase31/phase31_execute.py` pins the Phase-30 documents to:

```python
P30_COMMIT = "3831031f02938125fd34d9e18eb9ce2562fe992e"   # 2026-09-26 14:03
```

That pin is part of the historical integrity basis of the 2026-09-26 Phase-31 execution. Re-pinning
it to a later commit would silently redefine the baseline against which the original run was gated,
so the pin is **preserved exactly**. The repair changes only what happens *after* the gate decides,
never what the gate compares.

## 2. The later Phase-30 amendment

`9fb845d` (2026-09-28 07:48, "Phase 30: resolve G1-G4 protocol clarifications and prepare
execution") is an authorised, append-only amendment of the Phase-30 specification and registry. It
post-dates both the Phase-31 preregistration (`576bec1b`, 2026-09-26 14:13) and the Phase-31
execution (`76e9c3e`, 2026-09-26 14:47). Its content is additive (G1–G4 clarification addendum; the
19-file Phase-29 Tier-1 manifest), and it does not alter any Phase-31 result.

## 3. The integrity-gate failure

Because the pin predates the amendment, the gate now returns:

```
[gate:pre-execution] pass=False tier1=True tier2=True p30=False
```

Reproduced in a clean clone of `main`:

```
$ git rev-parse 3831031:PHASE30_SPECIFICATION.md       719c2f62b09b
$ git hash-object PHASE30_SPECIFICATION.md             d81c2d46e363   (= 9fb845d)
$ git rev-parse 3831031:PHASE30_EXPERIMENT_REGISTRY.md d21f394bd040
$ git hash-object PHASE30_EXPERIMENT_REGISTRY.md       82923a35d89a   (= 9fb845d)
```

Tier-1 (19 Phase-29 artifacts @ `a3dc35e`) and Tier-2 (3 documents @ `2011d23`) both still pass, so
the failure is confined to the two Phase-30 documents.

## 4. The previous destructive behaviour

On breach, `gate()` wrote:

```python
with open(OUT / "phase31_runtime_log.json", "w") as fh:
    json.dump({"breach": result}, fh, indent=2)
```

Running the executor therefore replaced the committed **8,814-byte** execution record with a
**2,620-byte** breach stub, and then exited. Since the gate now fails on every run, this happened on
*every* rerun attempt, including via `test_08_deterministic_rerun_byte_identical`. That is why the
rerun test was excluded from CI and never executed against the working tree.

## 5. The new fail-closed behaviour

- `evaluate_gate(tag, *, p29_exp_commit=…, p29_doc_commit=…, p30_commit=…)` is a **pure** function:
  it performs the same Git blob comparisons and returns the same result dict, but writes nothing and
  never exits. The optional parameters exist only so tests can simulate a passing gate; production
  call sites pass nothing and keep the historical pins.
- `gate(tag)` calls it, prints the one-line gate summary, and on breach:
  1. writes the breach record to a **dedicated diagnostic file**,
     `phase31/results/phase31_gate_failure.json`;
  2. echoes a machine-readable summary to **stderr** (gate tag, per-tier booleans, the failing
     entries, the pins, the diagnostic path, and `historical_runtime_log_touched: false`);
  3. raises `SystemExit` with a non-zero code.
- `phase31_runtime_log.json` is **never opened** on the failure path — not truncated, not replaced,
  not rewritten.
- Statistical logic, seeds, thresholds, counts, artifact names, the B1/B2/C1/C2/C3 computations, the
  C3 evidence, and the D2 UNKNOWN status are untouched. The only behavioural change is the failure
  path.

## 6. Regression evidence

`phase31/tests/test_phase31_gate_failclosed.py` (7 tests):

| Test | Proves |
|---|---|
| `test_01_diagnostic_target_is_not_the_runtime_log` | the diagnostic path is a distinct file in `phase31/results/` |
| `test_02_failed_gate_exits_non_zero` | a failed pre-execution gate exits non-zero |
| `test_03_runtime_log_byte_identical_after_failure` | the runtime log keeps its bytes **and** its mtime |
| `test_04_no_other_artifact_modified_after_failure` | no other file in `phase31/results/` changes |
| `test_05_diagnostic_identifies_the_failed_gate` | the diagnostic names `pre-execution`, `phase30_all_ok=false`, the two Phase-30 files, and the untouched-log flag |
| `test_06_valid_gate_follows_existing_path_without_writing` | a passing evaluation returns the normal result and writes nothing |
| `test_07_production_pins_are_unchanged` | `P30_COMMIT`, `P29_EXP_COMMIT`, `P29_DOC_COMMIT` are exactly as before |

They are run in an isolated clone (Git history required), never against historical artifacts.

## 7. What this repair does **not** do

- It does **not** make the Phase-31 rerun pass. The gate still fails, by design, until someone
  explicitly decides whether the Phase-30 amendment should become part of the execution baseline.
- It does **not** authorise re-running Phase 31, regenerating artifacts, or interpreting the breach
  as evidence for or against the strategy.
- It does **not** change the committed `phase31_runtime_log.json`, which remains the authoritative
  record of the 2026-09-26 execution.
- It does **not** alter the B1 original/corrected separation or the C3 registry-defined recovery
  requirement (17 trades, 18 inclusive).

## 8. Second hardening pass (2026-11-11)

Four residual gaps found in review are now closed. Statistical logic, pins and evidence are still
untouched.

1. **Manifest guards.** `EXPECTED_MANIFEST_SIZES` pins the frozen sizes (19 Phase-29 artifacts,
   3 Phase-29 documents, 2 Phase-30 documents — the lists as frozen at the execution commit
   `76e9c3e`; `PHASE30_SPECIFICATION.md` §2 freezes the evidence by category, not by count).
   `_manifest_error()` rejects an empty list, a wrong-sized list and duplicate entries, because
   `all([])` is `True` and an emptied manifest would otherwise pass every tier vacuously.
2. **Pre-gate input errors are structured.** `_file_sha256()` converts `OSError` (missing file,
   unreadable file, directory-instead-of-file) into an `input_errors` entry; the gate fails and the
   diagnostic names the input. Only `OSError` is caught — programming errors still propagate.
3. **Deterministic breach fixture.** The fail-closed tests no longer rely on the live pins. They
   copy the tree into a temporary directory with **no `.git`**, so the gate cannot resolve the
   pinned commits and always stops before reading the ledger. CI therefore cannot drift into
   running A1/B1 statistics if a future re-pin would otherwise make the gate pass.
4. **Diagnostics carry the failure list.** The breach record (file and stderr) now includes
   `failed_entries`, `failures` and `input_errors`, so a failed command is distinguishable from a
   genuine blob mismatch without reading the code.

CI also runs all three gate suites in the throwaway clone and declares `permissions: contents: read`
(the jobs only read the repository). The suite count is no longer in the step label, since it drifts
with every added test.

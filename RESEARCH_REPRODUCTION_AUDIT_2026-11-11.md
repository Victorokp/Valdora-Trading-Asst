# RESEARCH REPRODUCTION AUDIT — 2026-11-11

**Scope:** verification of the recovered repository's research artifacts. No new strategy, no
parameter search, no optimization, no reinterpretation of any phase outcome. Reproduction is not
evidence of future or live-market profitability, and nothing here should be read that way.

- Repository HEAD at audit time: `8803a2e548e2b71cb293878e22463988ee02579e` (branch `main`)
- Interpreter used for all Python runs: **CPython 3.14.7** (from `uv.lock`), pandas **3.0.6**,
  numpy **2.5.3**, uv 0.12.5
- Node/Bun: bun 1.4.4, node v26.13.0
- Datasets and artifacts were never modified in the working repository; every regeneration ran in
  an isolated copy under `/tmp`.

## 1. Input hashes (verified before execution)

| Input | SHA-256 | Status |
|---|---|---|
| `phase21_historical_reference.py` | `b0d84b156674a2d81e646acdeae014324e85f9906ce3e1071718269612454e95` | PASS |
| `eurusd_d.csv` | `e0676d9232c87be36aed5db2317b0c80f3838b5e9d517afb319f092aa8fd0d52` | PASS |
| `phase21_experiment_results/phase21_trades.csv` | `30d22be417fbdd0d3db011bce4b0ac2f785f088d30a8dc10900905e7ae2f70d0` | PASS |

## 2. Test inventory — all 37 previously skipped tests

Classification keys: **V** = validates code/artifact integrity (read-only), **R** = reproduces a
documented historical result, **X** = recomputes/regenerates artifacts (writes), **N** = network,
**S** = subprocess.

| # | Test | Phase | Inputs | Writes | S/N | Class | Executed here |
|---|---|---|---|---|---|---|---|
| 1 | `test_phase21_historical_reference.test_01_regenerated_ledger_is_byte_identical` | 21 | `eurusd_d.csv`, Golden Reference | **`phase21_experiment_results/phase21_trades.csv`** | no | R+X | **Not as a test** — see §3: reproduced manually with isolated output |
| 2 | `…test_02_summary_statistics_match_benchmark` | 21 | committed ledger | none | no | V | Yes (isolated copy) — PASS |
| 3 | `…test_03_reference_module_is_frozen_byte_copy` | 21 | `phase21_reconciliation_experiment.py` | none | no | V | Yes — PASS |
| 4 | `p27 test_01_baseline_ledger_is_byte_identical_to_golden` | 27 | `phase27/results/phase27_baseline_trades.csv` | none | no | V | Yes — PASS |
| 5 | `p27 test_02_golden_reference_and_dataset_unchanged` | 27 | hashes | none | no | V | Yes — PASS |
| 6 | `p27 test_03_diagnostics_integrity` | 27 | `phase27_diagnostics.json` | none | no | V | Yes — PASS |
| 7 | `p27 test_04_candidate_set_matches_registry` | 27 | experiments JSON | none | no | V | Yes — PASS |
| 8 | `p27 test_05_gate_decisions_are_mechanical` | 27 | registry + JSON | none | no | V | Yes — PASS |
| 9 | `p27 test_06_no_final_evaluation_for_rejected_candidates` | 27 | JSON | none | no | V | Yes — PASS |
| 10 | `p28 test_01_golden_reference_hash_unchanged` | 28 | hashes | none | no | V | Yes — PASS |
| 11 | `p28 test_02_dataset_hash_unchanged` | 28 | hashes | none | no | V | Yes — PASS |
| 12 | `p28 test_03_historical_ledger_verification_passes` | 28 | hashes | none | no | V | Yes — PASS |
| 13 | `p28 test_04_oos_disjoint_from_train_validation` | 28 | walk-forward CSV | none | no | V | Yes — PASS |
| 14 | `p28 test_05_oos_equity_uses_oos_trades_only` | 28 | OOS CSVs | none | no | V | Yes — PASS |
| 15 | `p28 test_06_no_future_data_in_signal_features` | 28 | phase28 sources | none | no | V | Yes — PASS |
| 16 | `p28 test_07_walk_forward_windows_correct` | 28 | walk-forward CSV | none | no | V | Yes — PASS |
| 17 | `p28 test_09_randomized_analyses_use_recorded_seeds` | 28 | statistics JSON | none | no | V | Yes — PASS |
| 18 | `p28 test_10_results_are_deterministic` | 28 | reruns `phase28_statistics.py` | `phase28_statistics.json` | **S** | R+X | Yes, isolated copy — PASS, artifact byte-stable (`4f70d84c…`) |
| 19 | `p29 test_01_golden_reference_hash_unchanged` | 29 | hashes | none | no | V | Yes — PASS |
| 20 | `p29 test_02_dataset_hash_unchanged` | 29 | hashes | none | no | V | Yes — PASS |
| 21 | `p29 test_03_historical_ledger_verification_passes` | 29 | Golden Reference on dataset; temp `_gate03_ledger.csv` | temp only | no | R | Yes — PASS |
| 22 | `p29 test_04_control_baseline_matches_benchmark` | 29 | `phase29_control_baseline.csv` | none | no | V | Yes — PASS |
| 23 | `p29 test_05_preregistered_constants_match_registry` | 29 | script text + JSON | none | no | V | Yes — PASS |
| 24 | `p29 test_06_no_favorable_slippage` | 29 | script text | none | no | V | Yes — PASS |
| 25 | `p29 test_07_stochastic_seeds_recorded` | 29 | summary JSON | none | no | V | Yes — PASS |
| 26 | `p29 test_08_determinism` | 29 | reruns `phase29_stress.py` | all `phase29/results/*` | **S** | R+X | Yes, isolated copy — PASS in 4.5 s, artifacts byte-identical |
| 27 | `p29 test_09_cross_pair_reproduces_historical_benchmarks` | 29 | stress CSV | none | no | R | Yes — PASS |
| 28 | `p29 test_10_reports_exist_and_reference_control` | 29 | docs | none | no | V | Yes — PASS |
| 29 | `p31 test_01_inputs_immutable` | 31 | hashes | none | no | V | Yes — PASS |
| 30 | `p31 test_02_all_registered_artifacts_exist` | 31 | results dir | none | no | V | Yes — PASS |
| 31 | `p31 test_03_preregistered_seeds_and_counts` | 31 | runtime log | none | no | V | Yes — PASS |
| 32 | `p31 test_04_b1_interpretation_guard_present` | 31 | results | none | no | V | Yes — PASS |
| 33 | `p31 test_05_control_values_unchanged` | 31 | runtime log | none | no | V | Yes — PASS |
| 34 | `p31 test_06_b2_consumed_not_regenerated` | 31 | phase29 summary + log | none | no | V | Yes — PASS |
| 35 | `p31 test_07_c3_consistent_with_phase29_episodes` | 31 | runtime log | none | no | V | Yes — PASS |
| 36 | `p31 test_08_deterministic_rerun_byte_identical` | 31 | reruns `phase31_execute.py` | **all `phase31/results/*`** | **S** | R+X | **FAIL — blocked, see §5** |
| 37 | `p31 test_09_post_gate_pass_recorded` | 31 | runtime log | none | no | V | Yes — PASS |

**No test in this set accesses the network.** Only three spawn subprocesses (#18, #26, #36), all of
which regenerate committed artifacts and were therefore run only in copies.

## 3. Phase 21 reproduction — the primary target

The committed test #1 writes its output to `phase21_experiment_results/phase21_trades.csv`, i.e. it
overwrites the historical artifact even when it passes. It was therefore **not** run in place.
Instead the same frozen pipeline was executed against the same inputs with output redirected to
`/tmp/phase21_repro/`.

```bash
uv run --frozen python /tmp/p21_repro.py "$PWD" /tmp/phase21_repro
```

Result (2026-11-11T17:27:32Z, exit 0):

```
interpreter 3.14.7 | pandas 3.0.6 | numpy 2.5.3
rows=115
  trade_count=115.0      win_rate=0.426087     profit_factor=1.488854
  total_R=32.264365      max_drawdown_R=-12.0  worst_losing_streak=7.0
reproduced_sha256=30d22be417fbdd0d3db011bce4b0ac2f785f088d30a8dc10900905e7ae2f70d0
committed_sha256 =30d22be417fbdd0d3db011bce4b0ac2f785f088d30a8dc10900905e7ae2f70d0
BYTE_IDENTICAL=True
```

- **Byte-for-byte:** YES — the 115-row ledger is identical at the file level, not merely
  statistically close.
- **Numerical agreement with the documented benchmark:** trades 115/115, win rate 42.61% vs 42.6%,
  PF 1.489 vs 1.49, total R +32.264 vs +32.26, max drawdown −12R vs −12R.
- Historical artifact untouched: `phase21_experiment_results/phase21_trades.csv` still hashes to
  `30d22be4…f70d0` after all work.
- Output location: `/tmp/phase21_repro/phase21_trades.csv` (outside the repository).

## 4. Phases 27–31

| Phase | Verification | Result |
|---|---|---|
| 27 | 6/6 integrity tests: baseline ledger equals the Golden ledger; Golden Reference and dataset hashes unchanged; diagnostics, candidate set, mechanical gate decisions, and no-final-evaluation-for-rejected all pass | **PASS** — no candidate adopted; C3 frozen but weaker than control in the final period |
| 28 | 8/8 read-only gates + deterministic rerun of `phase28_statistics.py` | **PASS** — `phase28_statistics.json` byte-identical (`4f70d84c…`) after regeneration; STATE A unchanged |
| 29 | 9/9 read-only gates + deterministic rerun of `phase29_stress.py` (4.5 s) | **PASS** — `phase29_summary.json` and `phase29_control_baseline.csv` byte-identical; STATE A with execution-timing fragility unchanged |
| 30 | 66 preparation tests under CPython 3.14.7 | **PASS** — still `PREREGISTERED — WAITING FOR A1 ELIGIBILITY`; no experiment run |
| 31 | 8/8 read-only gates pass; **rerun gate FAILS** | **PARTIAL** — see §5 |

Independent corroboration of the Phase-31 gate's own trust anchors: in a clean full clone the gate
returned `tier1=True tier2=True` — i.e. all 19 Phase-29 Tier-1 artifacts are byte-identical to
`a3dc35e`, and the three Tier-2 documents to `2011d23`, exactly as the registry claims.

### B4 — Phase-31 special handling

- Original artifacts were **never** overwritten in the repository; `git diff` against `8803a2e`
  shows no research file changed.
- The B1 distinction is intact: `B1_sign_permutation.csv` / `B1_summary.json` (original,
  sign-randomized without shuffle) remain byte-identical to `76e9c3ea`, and
  `B1_sign_permutation_CORRECTED.csv` / `B1_summary_CORRECTED.json` (corrective rerun) are separate
  files, with `B1_CORRECTION_EXECUTION.md` recording the chain.
- C3: the test checks the registry-defined episode structure (10 episodes, −12R max drawdown, 89
  underwater trades) and passes; the defective `recovery_trades` column was **not** used as a
  source of truth. Registry-defined largest recovery remains **17 trades (18 inclusive)**, not 7.
- D2 remains **UNKNOWN**; no fact was upgraded by inference.

## 5. The Phase-31 reproduction failure — cause and consequence

`phase31/tests/test_phase31_execution.py::test_08_deterministic_rerun_byte_identical` **fails**, and
the cause is a real inconsistency in the frozen protocol, not an environment artefact.

`phase31/phase31_execute.py` runs a pre-execution gate that compares the *current* Phase-30
documents against the blob at:

```python
P30_COMMIT = "3831031f02938125fd34d9e18eb9ce2562fe992e"    # 2026-09-26 14:03
```

But the Phase-30 documents were legitimately amended afterwards by
`9fb845d` (2026-09-28 07:48, "resolve G1–G4 protocol clarifications"), i.e. **after** the Phase-31
execution commit `76e9c3e` (2026-09-26 14:47):

```
PHASE30_SPECIFICATION.md         pinned@3831031 = 719c2f62b09b   current = d81c2d46e363  (9fb845d)
PHASE30_EXPERIMENT_REGISTRY.md   pinned@3831031 = d21f394bd040   current = 82923a35d89a  (9fb845d)
```

Reproduced in a **fresh full clone** (`/tmp/valdora_clone3`, HEAD `8803a2e`, all gate commits
present):

```
[gate:pre-execution] pass=False tier1=True tier2=True p30=False
PHASE 31 STOP: integrity gate breach — see log.
exit 1
```

Consequences, all verified:

1. Any rerun of `phase31_execute.py` today **aborts** before doing any statistics.
2. On abort it writes a 2,620-byte breach stub over `phase31/results/phase31_runtime_log.json`,
   destroying the committed 8,814-byte execution record. Running test #36 **in the working tree
   would therefore be destructive** — which is why it was excluded from CI and never run here.
3. The breach log is not a research result; it is a gate verdict. The committed log remains the
   authoritative record of the 2026-09-26 execution.
4. The three gate anchors were verified independently: Tier-1 (Phase-29 artifacts @ `a3dc35e`) and
   Tier-2 (docs @ `2011d23`) both pass. Only the Phase-30 pin is stale.

**Classification:** not reproduced / **BLOCKED by a stale gate constant**. It is not evidence
against the strategy, and equally it is not a passing determinism proof.

## 6. Commands and exit codes

| # | Command (cwd) | Exit | Note |
|---|---|---|---|
| 1 | `uv sync --frozen` | 0 | CPython 3.14.7, 26 packages, pandas 3.0.6 / numpy 2.5.3 |
| 2 | `uv run --frozen python -m unittest -v tests.test_phase21_reconstruction` | 0 | 12 tests |
| 3 | `uv run --frozen python -m unittest discover -s phase30 -p 'test_*.py' -t .` | 0 | 66 tests |
| 4 | `uv run --frozen python /tmp/p21_repro.py … /tmp/phase21_repro` | 0 | byte-identical ledger |
| 5 | isolated copy run: phase27 suite | 0 | 6/6 |
| 6 | isolated copy run: phase28 suite `--exclude=test_10` | 0 | 8/8 |
| 7 | isolated copy run: phase28 `test_10` only | 0 | 1/1, artifact stable |
| 8 | isolated copy run: phase29 suite `--exclude=test_08` | 0 | 9/9 |
| 9 | isolated copy run: phase29 `test_08` only | 0 | 1/1, 4.5 s, artifacts stable |
| 10 | isolated copy run: phase31 suite `--exclude=test_08` | 0 | 8/8 |
| 11 | isolated copy run: phase21 `test_02`,`test_03` | 0 | 2/2 |
| 12 | fresh clone: `uv run --frozen python phase31/phase31_execute.py` | **1** | gate breach, `p30=False` |
| 13 | fresh clone: phase31 `test_08` only | **1** | consequence of #12 |

Coverage: 36 of 37 tests executed (35 pass, 1 fail), and the remaining one (#1) was reproduced
equivalently with byte-identical output and without touching the repository.

## 7. Outputs created

- `/tmp/phase21_repro/phase21_trades.csv` — reproduced ledger (byte-identical)
- `/tmp/valdora_iso/` — isolated copy used for phase 27/28/29/31 test runs (no `.git`)
- `/tmp/valdora_iso2/` — copy retaining the `.git` pointer (used to diagnose the gate)
- `/tmp/valdora_clone3/` — fresh full clone used for the faithful Phase-31 gate/rerun attempt
- `/tmp/run_suite.py`, `/tmp/p21_repro.py` — throwaway harnesses
- Repository: only `.gitignore`, `.github/workflows/ci.yml`, `README.md`, `.env.example`,
  `tests/__init__.py` and this document were added/changed. No research file was touched.

## 8. Differences, failures and unresolved evidence

1. **Phase-31 determinism could not be reproduced** — stale `P30_COMMIT` pin (§5). Fixing it is a
   protocol decision (re-pin to `9fb845d` vs treat the gate as historical), not something this
   audit may decide. Until then, the Phase-31 rerun path is unusable and destructive.
2. **Phase-31 `test_08` is unsafe to run in place** for the same reason: it overwrites
   `phase31_runtime_log.json` on breach.
3. **Phase-21 `test_01` writes the Golden ledger** when run; CI excludes it by design.
4. **Isolation caveat:** copies without `.git` cannot satisfy hash gates that use `git rev-parse`;
   this produced a false `p30=False` in `/tmp/valdora_iso` before being corrected in the clone.
5. **Not attempted:** live market-data probes (credentials/network), Phase-32T provider behaviour,
   and any new experiment. Research Phase 32/33 remain non-existent and were not started.

## 9. Statement on validity

The Phase-21 ledger reproduces byte-for-byte, and Phases 27–29 reproduce their committed artifacts
deterministically. That establishes **computational reproducibility**, nothing more. It does not
establish that the strategy has an edge, that Phase 28/29 "STATE A" implies tradability, that
Phase 30 will pass when A1 becomes eligible, or that Phase 31's B1/C3 defects are harmless. The
115-trade sample, the execution-timing fragility (+2 bar: +2.00R, PF 1.026), the multiple-testing
exposure and the absence of forward validation all still stand.

---

*Audit produced 2026-11-11. No commits, pushes, or research executions against the working
repository. Original artifacts verified unchanged against `8803a2e`.*

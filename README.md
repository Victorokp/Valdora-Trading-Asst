# Valdora Trading Assistant

Valdora is a trading **analysis assistant**: a React/TypeScript application for reviewing
markets, signals, risk and a trade journal, sitting on top of a Python research corpus that
documents how (and whether) the underlying strategy was validated.

Nothing in this repository is a live trading system, and nothing here demonstrates future
or live-market profitability.

## Two codebases, one repository

| Area | Path | What it is |
|---|---|---|
| Application | `src/`, `index.html`, `vite.config.ts` | Vite + React 19 + TypeScript SPA. UI surfaces only; the composition root serves an honest "not configured" market-data service rather than inventing data. |
| Research | `phase21_reconstruction.py`, `phase21_historical_reference.py`, `phase27/`–`phase31/`, `eurusd_d.csv`, `*_results*/` | Frozen Python studies: Phase 21 reconstruction and Golden Reference, Phase 27 candidate evaluation, Phase 28 walk-forward validation, Phase 29 robustness/stress, Phase 30 preregistration, Phase 31 evidence audit. |
| Market-data adapters | `src/services/market/providers/` | Provider adapters (Twelve Data, Massive, Alpha Vantage) plus a quarantined CurrencyFreaks draft. Isolated from the client bundle by rule; composed only by tests and, later, a server boundary. |
| Probes | `probes/` | One-off live contract checks that require server-side keys. Not part of CI. |

The application does **not** import the Python research code, and the research code does not
import the application. They share datasets and documentation conventions only.

## Toolchain

| Tool | Version | Source of truth |
|---|---|---|
| Bun | 1.4.4 (any recent Bun) | `bun.lock` |
| Node.js | v26.13.0 in the verified environment | runtime for Vite/Vitest/tsc via Bun |
| Python | **≥ 3.13** (lock resolves CPython 3.14.7) | `pyproject.toml`, `uv.lock` |
| uv | 0.12.5 | manages the locked Python environment |

## Install and run (application)

```bash
bun install --frozen-lockfile
bun run dev        # http://localhost:5173 (override with PORT)
bun run build      # production bundle in dist/
bun run preview    # serves the built bundle
```

## Application checks

These are exactly the steps in `.github/workflows/ci.yml`:

```bash
bun install --frozen-lockfile
bun run typecheck   # tsc -b --noEmit
bun run test        # vitest run
bun run build       # vite build
```

## Python checks

The Python suites run under the lockfile-pinned interpreter, so no global Python is required:

```bash
uv sync --frozen
uv lock --check

# Safe suites — these are the ones CI runs (78 tests)
uv run --frozen python -m unittest -v tests.test_phase21_reconstruction
uv run --frozen python -m unittest discover -s phase30 -p 'test_*.py' -t .
```

**Deliberately excluded from CI:** `tests/test_phase21_historical_reference.py`,
`phase27/tests/`, `phase28/tests/`, `phase29/tests/`, `phase31/tests/` (37 tests). Several of
them *regenerate committed research artifacts* — for example the Phase-21 ledger in
`phase21_experiment_results/` — so ordinary CI must not run them. See
`RESEARCH_REPRODUCTION_AUDIT_2026-11-11.md` for the per-test classification before running any
of them.

## Environment configuration

Copy `.env.example` to `.env.local` (gitignored) and fill in placeholders. The app reads only
`VALDORA_MARKET_DATA_CACHE_TTL_MS` (default 300000 ms) and
`VALDORA_MARKET_DATA_STALE_GRACE_MS` (default 900000 ms); provider keys
(`TWELVEDATA_API_KEY`, `MASSIVE_API_KEY`, `ALPHAVANTAGE_API_KEY`) are for server-side probes
only and must never reach the client bundle. `VALDORA_CURRENCYFREAKS_API_KEY` belongs to a
quarantined adapter that is not composed by the app.

## Research data and historical artifacts

Treat these as **immutable**:

| Artifact | SHA-256 |
|---|---|
| `phase21_historical_reference.py` (Golden Reference) | `b0d84b156674a2d81e646acdeae014324e85f9906ce3e1071718269612454e95` |
| `eurusd_d.csv` (authoritative dataset) | `e0676d9232c87be36aed5db2317b0c80f3838b5e9d517afb319f092aa8fd0d52` |
| `phase21_experiment_results/phase21_trades.csv` (115-trade ledger) | `30d22be417fbdd0d3db011bce4b0ac2f785f088d30a8dc10900905e7ae2f70d0` |

Do not edit datasets, seeds, thresholds, preregistrations or result files. Corrections are
appended and documented, never silently applied. `_archive/` holds a pre-recovery snapshot and
is intentionally untracked.

## Phase documentation index

| Phase | Document | Status |
|---|---|---|
| 21 | `PHASE21_CLOSURE_REPORT.md`, `PHASE21_UNRESOLVED.md`, `PHASE21_SPECIFICATION_RECOVERY.md`, `PHASE21_RECONCILIATION_EXPERIMENT.md` | **CLOSED** — historical implementation reproduced; Golden Reference designated |
| 22–26 | — | **No documentation exists** in this repository or its history |
| 27 | `PHASE27_SPECIFICATION.md`, `PHASE27_EXPERIMENT_REGISTRY.md`, `PHASE27_RESULTS.md`, `PHASE27_BASELINE_DIAGNOSTICS.md`, `PHASE27_DATA_DICTIONARY.md` | Executed; **no robust candidate adopted** |
| 28 | `PHASE28_SPECIFICATION.md`, `PHASE28_WALK_FORWARD_VALIDATION_REPORT.md`, `PHASE28_STATISTICS.md`, `PHASE28_DATA_AUDIT.md`, `PHASE28_DECISION.md` | **STATE A** — validation supports continuation, not proof |
| 29 | `PHASE29_SPECIFICATION.md`, `PHASE29_EXPERIMENT_REGISTRY.md`, `PHASE29_ROBUSTNESS_REPORT.md`, `PHASE29_DATA_AUDIT.md`, `PHASE29_DECISION.md` | **STATE A** with a material execution-timing fragility |
| 30 | `PHASE30_SPECIFICATION.md`, `PHASE30_EXPERIMENT_REGISTRY.md`, `VALDORA_PHASE30_PROTOCOL_RESOLUTION.md` | **PREREGISTERED ONLY** — A1 not yet eligible (≥ 60 qualifying days after 2026-09-25) |
| 31 | `PHASE31_SPECIFICATION.md`, `PHASE31_EXPERIMENT_REGISTRY.md`, `PHASE31_RESULTS.md`, `PHASE31_B1_CORRECTION_PROTOCOL.md` | **EXECUTED and CLOSED** — B1 protocol deviation and C3 recovery-duration defect documented; originals preserved |
| 32T | `src/services/market/providers/`, `probes/` | Product track (market-data plumbing) — **not** research Phase 32 |
| 32, 33 (research) | — | **Do not exist**; starting them is prohibited by the Phase-31 protocol |

## Software vs strategy

Passing tests prove the software works. They say nothing about whether the strategy is
profitable, robust, or tradable. The research record above — including a 115-trade historical
sample, execution-timing sensitivity, and the absence of forward validation — is the current
state of the evidence.

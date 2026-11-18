# Recovery archive manifest — pre-promotion snapshot (2026-11-11)

Tracked record for `_archive/pre_promotion_snapshot_20261111/`. Git deliberately does **not** track
the snapshot itself (see §6); this file is the durable, verifiable description of what exists, where
it lives, and how to check it.

## 1. Inventory

| Property | Value |
|---|---|
| Path | `_archive/pre_promotion_snapshot_20261111/` |
| Files | **30** (`files/` 25, `meta/` 5) |
| Total size | **5,182,499 bytes** (≈ 5.1 MB) |
| Tracked by Git | **0** files (the `_archive/` ignore rule is retained) |
| Snapshot subject | the pre-promotion workspace: 25 source/data files plus 5 metadata records |
| Duplication | **20 of 25** `files/` entries are byte-identical to files still tracked at HEAD |
| Unique content | **5** files exist only in this snapshot (older revisions, see §4) |
| Secrets / credentials | none found (scan in §5) |
| Binary/large | 2 × Git bundle (1,012,081 B each, identical), 8 market-data CSVs, `uv.lock` |

## 2. SHA-256 of every file

Relative to `_archive/pre_promotion_snapshot_20261111/`:

| File | Bytes | SHA-256 |
|---|---:|---|
| `files/.gitignore` | 109 | `ed7b84e816359d17276a801802de5c362c2c572ce3e50a8670c8362b08351380` |
| `files/.replit` | 63 | `925802262f38e95e985efe2b2fbddfcb70c8cf1496d2daa6e8b42bbeb3006d6b` |
| `files/PHASE21_UNRESOLVED.md` | 1966 | `d12cf18cb9f4bf9a722a1a21b60995867538706142bc0629fd14d50324bd01c4` |
| `files/README.md` | 22 | `54948f53438fb9ad2d2bcfbc9564a6ca976fc8fa7722dd9a28d8393f3dcac59f` |
| `files/audusd_d.csv` | 244867 | `f23247fde8ceaa024e069c031d939311800e4bf708a8c59c27dba4c3d97ed6e3` |
| `files/eurusd_d.csv` | 575347 | `e0676d9232c87be36aed5db2317b0c80f3838b5e9d517afb319f092aa8fd0d52` |
| `files/eurusd_daily.csv` | 521088 | `5b4d3c22dd8d57f7d1a0a753068749aca874857bb1a6b7f0ef3e45584d872368` |
| `files/forex_assistant.py` | 13394 | `5192554054dfbacc2bfd4eaf3047dfd3c6922544b437c3cc0b320dc463697ddd` |
| `files/forex_assistant.py.` | 1 | `01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b` |
| `files/forex_backtest.py` | 24818 | `d93e2f50cc4ec5c399367ac9800d8b32b4cdf09cd1b3cadfb151e2cc135631c5` |
| `files/gbpusd_d.csv` | 244968 | `e8f7c79ddf82409e623582b967d257a9d48b30e21db1081f21a8644235e8a189` |
| `files/main.py` | 29478 | `a632f5b9625d24e5412343afb9ba7c6e695936b2998ca5beabbd57763a20854d` |
| `files/phase21_reconstruction.py` | 20606 | `568050f85e8d596ca4cf05f85cb4fcf34bdaa4e1a320ee7158d77d46e8f31724` |
| `files/pyproject.toml` | 185 | `fda224f831fb805771381e01e515ea5c2213058c1af148c37c77a0ad2f8d2cb3` |
| `files/results.csv` | 55992 | `0e461ea8945483f521d675ec2feadd757d6e0feabbdc039081cc8a515bdecc73` |
| `files/results/forex_summary.txt` | 3972 | `1b7ebe3bbf94d5fa57001cac36b938f707deeec6077b04087e3637cb485ae682` |
| `files/results/forex_trades.csv` | 100427 | `2340154afacfda7c725b708bdbaa22ce89d572f31d64accf80bc9d3509376f4f` |
| `files/spy_prices.csv` | 807046 | `1b13b35fa5578a49f990ede584194d3d306a08cc3ef16d895479074256bdf5cd` |
| `files/summary.txt` | 5441 | `bc23e4013ce481d48ecc0dd82beaa06d84d856fb6bc744d1cb307161eb8bd6f1` |
| `files/tests/test_phase21_reconstruction.py` | 7061 | `adad13d7e1e90edb74daadd2d348546d0d41a4a62f9c24c0f4309eee2b15db38` |
| `files/trend_backtest.py` | 24532 | `76741ece304758168a5f4ebde6be537d876ce12b8bcec37f2ee2da2fb9f46335` |
| `files/trend_results.csv` | 53846 | `7450599d995bcc396ffa61bec7810ea7aea7b8b7b2f20347749ff3d8b337e63c` |
| `files/trend_summary.txt` | 4907 | `6b75cc04192abe4dfe39d1484d38b59610bf5c225c7889a82dcd50b8e3f8a367` |
| `files/usdjpy_d.csv` | 243915 | `03f49d95dae6d9c04879186ce4c189712d393963de20b479faaf3ad5f8718656` |
| `files/uv.lock` | 170789 | `3964a11f95d6105b5d457357c61a1b72caa3df378ba51050175b31469b6098b6` |
| `meta/COMMIT_INFO.txt` | 1017 | `6daf5cf3130bc9195fcbc2115d01a1a2854dda918ed42e8c0d669510fa229133` |
| `meta/SNAPSHOT_MANIFEST.sha256` | 2065 | `f1e19c4efef81a219babc0a2f893d73cd5eaeac33133812108275b1088163a96` |
| `meta/external_backup_history.bundle` | 1012081 | `fc8364cd66d6fcfd742c39c63c3a26df0d3cf4f90ddcf49df088947e69203998` |
| `meta/snapshot_history.bundle` | 1012081 | `fc8364cd66d6fcfd742c39c63c3a26df0d3cf4f90ddcf49df088947e69203998` |
| `meta/tracked_files.txt` | 415 | `697e35b40623fff539f40f44da79baa655a323f08c6b79106584a96eae3236e5` |

## 3. Preservation locations

| Location | Contents | Status |
|---|---|---|
| `_archive/pre_promotion_snapshot_20261111/` (this workspace) | all 30 files | verified, present |
| `<home>/valdora-recovery/backup_snapshot_20261111/full_copy/` | the 25 `files/` entries (22 names, incl. `results/`, `tests/`) | verified, 26 files / 0 manifest failures |
| `…/backup_snapshot_20261111/workspace_snapshot.tar.gz` | 29 entries — the `files/` snapshot | archive intact (`tar -tzf` OK) |
| `…/backup_snapshot_20261111/workspace_history.bundle` | Git history bundle | `git bundle verify` → "records a complete history" |
| `…/backup_snapshot_20261111/sha256_manifest_workspace.txt` | hashes of the 26 copied files | `sha256sum -c` → all OK |

**Coverage result.** All 25 `files/` entries are represented in the external backup (25/25 shared
hashes). **The 5 `meta/` records are not in the backup** — `COMMIT_INFO.txt`,
`SNAPSHOT_MANIFEST.sha256`, both bundles, `tracked_files.txt`. Of those, only the two bundles are
large; their content is already represented by the backup's own `workspace_history.bundle`
(same SHA-256, `fc8364cd…`), and the remaining three are small text records reproducible from this
document plus `meta/`.

## 4. The five files that exist only here

Byte-identical to nothing currently tracked, i.e. these are the historical revisions the snapshot
exists to preserve:

| File | Why it is distinct |
|---|---|
| `files/.gitignore` | pre-promotion ignore rules (before the packaging commit) |
| `files/PHASE21_UNRESOLVED.md` | superseded unresolved-issue note |
| `files/README.md` | 22-byte placeholder, since replaced |
| `files/phase21_reconstruction.py` | earlier reconstruction script |
| `files/tests/test_phase21_reconstruction.py` | earlier test module |

The other 20 entries duplicate tracked content, including the Golden dataset `eurusd_d.csv`
(`e0676d92…`, identical to `HEAD`).

## 5. Safety review

- **Secrets/credentials:** none. Scan for AWS keys, private-key headers, GitHub/Slack-style tokens,
  `password`/`secret` assignments and email addresses returned no hits.
- **Personal data:** none identified; the files are source code, market data and research notes.
- **Generated clutter:** one zero-byte-ish artefact survives from the original workspace
  (`files/forex_assistant.py.`, 1 byte, a newline) and a duplicated `.replit`; both are preserved
  as-is rather than curated, since altering a snapshot would defeat its purpose.
- **Size:** 5.1 MB total, of which 2.0 MB is two identical Git bundles and 2.6 MB is market-data CSVs
  already present in `HEAD`.

## 6. Why the archive is excluded from Git

The `_archive/` ignore rule is retained deliberately:

1. 20 of 25 payload files are byte-identical to tracked files, so committing them would add ~4.6 MB
   of duplicates to history that no clone needs.
2. The two Git bundles are 1 MB each and would become permanently embedded blobs of the repository's
   own history.
3. The snapshot is a *local convenience copy* for recovery, not a research artefact; the research
   evidence lives in tracked `phase21_experiment_results/`, `phase27/`–`phase31/`.

This document is therefore the tracked artefact: it makes the snapshot's content verifiable without
copying it into Git.

## 7. Verification procedure

```bash
# 1. Per-file hashes recorded by the snapshot itself (25 payload files):
cd _archive/pre_promotion_snapshot_20261111/files
sha256sum -c ../meta/SNAPSHOT_MANIFEST.sha256          # expect: 25 OK, 0 FAILED

# 2. Every file, against §2 of this document:
cd _archive/pre_promotion_snapshot_20261111
find . -type f -print0 | sort -z | xargs -0 sha256sum  # compare with the table above

# 3. External backup:
cd <home>/valdora-recovery/backup_snapshot_20261111/full_copy
sha256sum -c ../sha256_manifest_workspace.txt          # expect: 26 OK, 0 FAILED
tar -tzf ../workspace_snapshot.tar.gz > /dev/null && echo tar-ok
git bundle verify ../workspace_history.bundle
```

## 8. Durability — what is *not* claimed

The external backup is **not** offsite and **not** independently stored. It lives at
`/workspace/homes/6b97eac202f8836dc1da414b/valdora-recovery/backup_snapshot_20261111` on the
**same VM and the same account** as this workspace (filesystem `ext2/ext3`, uid 112919884). A host
loss, account loss or workspace reset would take both copies. It is a second *location*, not a
durable backup.

Consequently:

- This tracked manifest (plus the repository history on any Git remote, once pushed) is the only
  copy of the archive's *description* that would survive the loss of this machine.
- Genuine durability requires an off-host destination (a pushed Git remote for the tracked files, or
  an object-storage bucket) holding `workspace_snapshot.tar.gz` and `workspace_history.bundle`.
- **Do not delete the archive or the backup directory until such a copy is verified.** Neither is
  removed by this record.

---

*Created 2026-11-11 on `main` at `5d05c5b6fc6ac29e6a9459bfad8533f8a2ce3547`. No archived file was
modified, moved or deleted in producing this manifest.*

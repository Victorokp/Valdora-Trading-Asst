"""Fail-closed regression tests for the Phase-31 integrity gate.

Background: `phase31/phase31_execute.py` used to write a breach stub over
`phase31/results/phase31_runtime_log.json` whenever the pre-execution gate
failed. Because `P30_COMMIT` is pinned to `3831031f` (2026-09-26) while the
Phase-30 documents were later amended in `9fb845d` (2026-09-28), that gate now
fails on every rerun — so the old behaviour destroyed the historical execution
record on each attempt.

These tests prove the repaired behaviour and must never modify a historical
artifact themselves. They require a Git checkout that contains the pinned
commits, because the gate resolves blob hashes with `git rev-parse`.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "phase31" / "results"
LOG = RESULTS / "phase31_runtime_log.json"
DIAGNOSTIC = RESULTS / "phase31_gate_failure.json"
EXECUTOR = ROOT / "phase31" / "phase31_execute.py"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def snapshot() -> dict[str, str]:
    return {p.name: sha256_file(p) for p in sorted(RESULTS.iterdir())
            if p.is_file() and p.name != DIAGNOSTIC.name}


def load_executor():
    spec = importlib.util.spec_from_file_location("phase31_execute_mod", EXECUTOR)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class Phase31GateFailClosedTests(unittest.TestCase):
    def setUp(self) -> None:
        self.log_hash = sha256_file(LOG)
        self.log_bytes = LOG.read_bytes()
        self.log_mtime = LOG.stat().st_mtime_ns
        self.artifacts = snapshot()
        if DIAGNOSTIC.exists():
            DIAGNOSTIC.unlink()

    def tearDown(self) -> None:
        if DIAGNOSTIC.exists():
            DIAGNOSTIC.unlink()

    # ---------------------------------------------------------------- tests
    def test_01_diagnostic_target_is_not_the_runtime_log(self) -> None:
        module = load_executor()
        self.assertNotEqual(module.GATE_DIAGNOSTIC.name, LOG.name)
        self.assertEqual(module.GATE_DIAGNOSTIC.parent, RESULTS)

    def test_02_failed_gate_exits_non_zero(self) -> None:
        proc = subprocess.run([sys.executable, str(EXECUTOR)], cwd=ROOT,
                              capture_output=True, text=True, timeout=300)
        self.assertNotEqual(proc.returncode, 0,
                            "a failed pre-execution gate must exit non-zero")
        self.assertIn("integrity gate breach", proc.stderr)

    def test_03_runtime_log_byte_identical_after_failure(self) -> None:
        proc = subprocess.run([sys.executable, str(EXECUTOR)], cwd=ROOT,
                              capture_output=True, text=True, timeout=300)
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(LOG.read_bytes(), self.log_bytes,
                         "the historical runtime log must not be modified")
        self.assertEqual(sha256_file(LOG), self.log_hash)
        self.assertEqual(LOG.stat().st_mtime_ns, self.log_mtime,
                         "the historical runtime log must not even be rewritten")

    def test_04_no_other_artifact_modified_after_failure(self) -> None:
        subprocess.run([sys.executable, str(EXECUTOR)], cwd=ROOT,
                       capture_output=True, text=True, timeout=300)
        self.assertEqual(snapshot(), self.artifacts,
                         "no tracked or historical artifact may change on breach")

    def test_05_diagnostic_identifies_the_failed_gate(self) -> None:
        proc = subprocess.run([sys.executable, str(EXECUTOR)], cwd=ROOT,
                              capture_output=True, text=True, timeout=300)
        self.assertNotEqual(proc.returncode, 0)
        self.assertTrue(DIAGNOSTIC.exists(),
                        "a breach must leave a dedicated diagnostic file")
        data = json.loads(DIAGNOSTIC.read_text())["breach"]
        self.assertEqual(data["tag"], "pre-execution")
        self.assertFalse(data["gate_pass"])
        self.assertFalse(data["phase30_all_ok"],
                         "the stale Phase-30 pin is the known failure")
        self.assertTrue(data["tier1_all_ok"])
        self.assertTrue(data["tier2_all_ok"])
        failed = [e["file"] for e in data["phase30"] if not e["ok"]]
        self.assertEqual(sorted(failed),
                         ["PHASE30_EXPERIMENT_REGISTRY.md",
                          "PHASE30_SPECIFICATION.md"])
        self.assertIn("failed_entries", proc.stderr)
        self.assertIn("historical_runtime_log_touched", proc.stderr)
        # The diagnostic must name the pin that actually mismatched, so a
        # future baseline change cannot be mistaken for a passing gate.
        self.assertIn("3831031f02938125fd34d9e18eb9ce2562fe992e", proc.stderr)
        self.assertIn("PHASE30_SPECIFICATION.md", proc.stderr)
        self.assertIn("PHASE30_EXPERIMENT_REGISTRY.md", proc.stderr)
        self.assertIn(DIAGNOSTIC.name, proc.stderr)
        self.assertNotIn(LOG.name, proc.stderr)

    def test_06_valid_gate_follows_existing_path_without_writing(self) -> None:
        """A passing gate returns normally, writes nothing and computes no stats.

        `HEAD` is used as the Phase-30 pin here only for the unit test: at this
        commit the working-tree Phase-30 documents are the committed ones. The
        production pins are untouched.
        """
        check = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                               capture_output=True, text=True)
        if check.returncode != 0:
            raise unittest.SkipTest("git history unavailable")
        module = load_executor()
        result = module.evaluate_gate("unit-test", p30_commit="HEAD")
        self.assertTrue(result["gate_pass"], result)
        self.assertTrue(result["tier1_all_ok"])
        self.assertTrue(result["tier2_all_ok"])
        self.assertTrue(result["phase30_all_ok"])
        self.assertEqual(snapshot(), self.artifacts,
                         "a passing gate must not write any artifact")

    def test_07_production_pins_are_unchanged(self) -> None:
        """The repair must not re-pin the historical integrity basis."""
        module = load_executor()
        self.assertEqual(module.P30_COMMIT,
                         "3831031f02938125fd34d9e18eb9ce2562fe992e")
        self.assertEqual(module.P29_EXP_COMMIT,
                         "a3dc35ee9a51d42dd3c56f239deac9cd60d726e9")
        self.assertEqual(module.P29_DOC_COMMIT,
                         "2011d2385b525be92d5e39fcb214ee44661a7479")


if __name__ == "__main__":
    unittest.main()

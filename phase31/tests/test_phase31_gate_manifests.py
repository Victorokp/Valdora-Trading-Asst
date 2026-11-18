"""Manifest-integrity and pre-gate input tests for the Phase-31 gate.

``all([])`` is ``True``, so an emptied or silently shortened manifest list would
make every tier pass vacuously. These tests pin the guards: empty, wrong-sized
and duplicated manifests are gate failures, and a missing or unreadable pre-gate
input produces a structured diagnostic instead of a bare traceback.

Git is mocked so the tests never depend on the live pins or the repository state.
"""

from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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


def load_executor():
    spec = importlib.util.spec_from_file_location("phase31_execute_manifests", EXECUTOR)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class FakeProc:
    returncode = 0
    stdout = "cccccccccccccccccccccccccccccccccccccccc"
    stderr = ""


class Phase31ManifestGuardTests(unittest.TestCase):
    def setUp(self) -> None:
        self.log_bytes = LOG.read_bytes()
        self.log_hash = sha256_file(LOG)
        self.log_mtime = LOG.stat().st_mtime_ns
        if DIAGNOSTIC.exists():
            DIAGNOSTIC.unlink()

    def tearDown(self) -> None:
        if DIAGNOSTIC.exists():
            DIAGNOSTIC.unlink()

    def _evaluate(self, **patches) -> dict:
        module = load_executor()
        for name, value in patches.items():
            setattr(module, name, value)
        with mock.patch.object(module.subprocess, "run", return_value=FakeProc()):
            return module.evaluate_gate("unit-test")

    # ------------------------------------------------------------- manifests
    def test_01_empty_tier1_manifest_fails(self) -> None:
        result = self._evaluate(TIER1_MANIFEST=[])
        self.assertFalse(result["gate_pass"])
        self.assertFalse(result["tier1_all_ok"])
        self.assertIn("TIER1_MANIFEST is empty (expected 19 entries)",
                      result["tier1"][0]["diagnostic"])

    def test_02_shortened_tier1_manifest_fails(self) -> None:
        module = load_executor()
        result = self._evaluate(TIER1_MANIFEST=module.TIER1_MANIFEST[:-1])
        self.assertFalse(result["gate_pass"])
        self.assertIn("has 18 entries, expected 19",
                      result["tier1"][0]["diagnostic"])

    def test_03_extended_tier1_manifest_fails(self) -> None:
        module = load_executor()
        result = self._evaluate(TIER1_MANIFEST=module.TIER1_MANIFEST + ["extra.md"])
        self.assertFalse(result["gate_pass"])
        self.assertIn("has 20 entries, expected 19",
                      result["tier1"][0]["diagnostic"])

    def test_04_duplicate_entries_fail(self) -> None:
        module = load_executor()
        duplicated = list(module.TIER1_MANIFEST)
        duplicated[-1] = duplicated[0]
        result = self._evaluate(TIER1_MANIFEST=duplicated)
        self.assertFalse(result["gate_pass"])
        self.assertIn("duplicate entries", result["tier1"][0]["diagnostic"])

    def test_05_empty_tier2_and_phase30_manifests_fail(self) -> None:
        result = self._evaluate(TIER2_FILES=[], PHASE30_FILES=[])
        self.assertFalse(result["gate_pass"])
        self.assertFalse(result["tier2_all_ok"])
        self.assertFalse(result["phase30_all_ok"])
        self.assertIn("TIER2_FILES is empty (expected 3 entries)",
                      result["tier2"][0]["diagnostic"])
        self.assertIn("PHASE30_FILES is empty (expected 2 entries)",
                      result["phase30"][0]["diagnostic"])

    def test_06_intact_manifests_with_matching_blobs_pass(self) -> None:
        result = self._evaluate()
        self.assertTrue(result["gate_pass"], result)
        self.assertEqual(len(result["tier1"]), 19)
        self.assertEqual(len(result["tier2"]), 3)
        self.assertEqual(len(result["phase30"]), 2)

    def test_07_expected_sizes_match_the_frozen_lists(self) -> None:
        module = load_executor()
        self.assertEqual(module.EXPECTED_MANIFEST_SIZES,
                         {"TIER1_MANIFEST": 19, "TIER2_FILES": 3,
                          "PHASE30_FILES": 2})
        self.assertEqual(len(module.TIER1_MANIFEST), 19)
        self.assertEqual(len(module.TIER2_FILES), 3)
        self.assertEqual(len(module.PHASE30_FILES), 2)

    # ---------------------------------------------------------- input errors
    def test_08_missing_pre_gate_input_is_structured(self) -> None:
        module = load_executor()
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp)
            result = self._evaluate(ROOT=empty, LEDGER=empty / "missing.csv")
        self.assertFalse(result["gate_pass"])
        names = {e["file"] for e in result["input_errors"]}
        self.assertEqual(names, {"golden_reference", "dataset", "ledger"})
        self.assertTrue(all("FileNotFoundError" in e["reason"]
                            for e in result["input_errors"]), result["input_errors"])

    def test_09_unreadable_pre_gate_input_is_structured(self) -> None:
        module = load_executor()
        with tempfile.TemporaryDirectory() as tmp:
            result = self._evaluate(LEDGER=Path(tmp))  # a directory, not a file
        self.assertFalse(result["gate_pass"])
        ledger_errors = [e for e in result["input_errors"] if e["file"] == "ledger"]
        self.assertEqual(len(ledger_errors), 1)
        self.assertIn("IsADirectoryError", ledger_errors[0]["reason"])

    def test_10_input_error_never_reaches_statistics(self) -> None:
        module = load_executor()
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp)
            result = self._evaluate(ROOT=empty, LEDGER=empty / "missing.csv")
        self.assertFalse(result["gate_pass"])
        self.assertTrue(result["input_errors"])
        self.assertEqual(LOG.read_bytes(), self.log_bytes)
        self.assertEqual(LOG.stat().st_mtime_ns, self.log_mtime)

    def test_11_gate_reports_input_errors_in_the_diagnostic(self) -> None:
        module = load_executor()
        breach = {
            "tag": "unit-test", "hashes": {"ledger": ""},
            "input_errors": [{"file": "ledger",
                              "reason": "ledger unreadable at x (FileNotFoundError: missing)"}],
            "tier1_all_ok": True, "tier2_all_ok": True, "phase30_all_ok": True,
            "tier1": [], "tier2": [], "phase30": [], "gate_pass": False,
        }
        buffer = io.StringIO()
        with mock.patch.object(module, "evaluate_gate", return_value=breach):
            with contextlib.redirect_stderr(buffer):
                with self.assertRaises(SystemExit):
                    module.gate("unit-test")
        payload = json.loads(buffer.getvalue())
        self.assertEqual(payload["failed_entries"], ["ledger"])
        self.assertEqual(payload["input_errors"][0]["file"], "ledger")
        written = json.loads(DIAGNOSTIC.read_text())["breach"]
        self.assertEqual(written["input_errors"][0]["file"], "ledger")
        self.assertEqual(LOG.read_bytes(), self.log_bytes)
        self.assertEqual(LOG.stat().st_mtime_ns, self.log_mtime)


if __name__ == "__main__":
    unittest.main()

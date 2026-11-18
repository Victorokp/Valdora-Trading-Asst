"""Regression tests: the Phase-31 gate must fail closed when Git misbehaves.

The original comparison was ``stdout(rev-parse) == stdout(hash-object)``. When
both subprocesses fail they both print nothing, so ``"" == ""`` made every
entry "ok" and a broken or shallow repository produced a *passing* integrity
gate. These tests pin the hardened contract: a non-zero exit, empty output, a
timeout, a missing executable or a genuine mismatch is always a failed check,
and a breach never touches the historical runtime log.

Git is mocked here — the real repository is never corrupted.
"""

from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import subprocess
import sys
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


def snapshot() -> dict[str, str]:
    return {p.name: sha256_file(p) for p in sorted(RESULTS.iterdir())
            if p.is_file() and p.name != DIAGNOSTIC.name}


def load_executor():
    spec = importlib.util.spec_from_file_location("phase31_execute_hardened", EXECUTOR)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class FakeProc:
    def __init__(self, returncode: int, stdout: str = "", stderr: str = "") -> None:
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


class Phase31GateGitFailureTests(unittest.TestCase):
    def setUp(self) -> None:
        self.log_bytes = LOG.read_bytes()
        self.log_hash = sha256_file(LOG)
        self.log_mtime = LOG.stat().st_mtime_ns
        self.artifacts = snapshot()
        if DIAGNOSTIC.exists():
            DIAGNOSTIC.unlink()

    def tearDown(self) -> None:
        if DIAGNOSTIC.exists():
            DIAGNOSTIC.unlink()

    # ------------------------------------------------------------------ helpers
    def _evaluate(self, mode: str) -> dict:
        module = load_executor()

        def fake_run(cmd, **kwargs):
            verb = cmd[1]
            if mode == "rev_parse_fail":
                return (FakeProc(128, "", "fatal: bad object") if verb == "rev-parse"
                        else FakeProc(0, "d81c2d46e3636c11b3e9cbb15a742f5b221bb2f1"))
            if mode == "hash_object_fail":
                return (FakeProc(0, "d81c2d46e3636c11b3e9cbb15a742f5b221bb2f1")
                        if verb == "rev-parse"
                        else FakeProc(1, "", "fatal: not a git repository"))
            if mode == "empty":
                return FakeProc(0, "", "")
            if mode == "mismatch":
                return FakeProc(0, "aaaaaaaaaaaa" if verb == "rev-parse"
                                else "bbbbbbbbbbbb")
            if mode == "match":
                return FakeProc(0, "cccccccccccc")
            if mode == "timeout":
                raise subprocess.TimeoutExpired(cmd, 60)
            if mode == "oserror":
                raise FileNotFoundError(2, "No such file or directory", "git")
            if mode == "nonzero_with_stdout":
                return FakeProc(1, "dddddddddddd", "fatal: ambiguous argument")
            raise AssertionError(f"unexpected git invocation: {cmd}")

        with mock.patch.object(module.subprocess, "run", side_effect=fake_run):
            return module.evaluate_gate("unit-test")

    def _assert_all_failed(self, result: dict) -> None:
        self.assertFalse(result["gate_pass"])
        for tier in ("tier1", "tier2", "phase30"):
            self.assertTrue(result[tier], tier)
            for entry in result[tier]:
                self.assertFalse(entry["ok"], entry["file"])
                self.assertTrue(entry["diagnostic"], entry["file"])

    # -------------------------------------------------------------------- tests
    def test_01_rev_parse_failure_is_a_failed_check(self) -> None:
        result = self._evaluate("rev_parse_fail")
        self._assert_all_failed(result)
        reasons = {e["diagnostic"] for e in result["phase30"]}
        self.assertTrue(all("rev-parse failed" in r for r in reasons), reasons)
        self.assertTrue(all("exit 128" in r for r in reasons), reasons)

    def test_02_hash_object_failure_is_a_failed_check(self) -> None:
        result = self._evaluate("hash_object_fail")
        self._assert_all_failed(result)
        reasons = {e["diagnostic"] for e in result["phase30"]}
        self.assertTrue(all("hash-object failed" in r for r in reasons), reasons)
        self.assertTrue(all("exit 1" in r for r in reasons), reasons)

    def test_03_empty_output_is_a_failed_check(self) -> None:
        result = self._evaluate("empty")
        self._assert_all_failed(result)
        reasons = {e["diagnostic"] for e in result["phase30"]}
        self.assertTrue(all("empty output" in r for r in reasons), reasons)

    def test_04_hash_mismatch_is_a_failed_check(self) -> None:
        result = self._evaluate("mismatch")
        self._assert_all_failed(result)
        entry = result["phase30"][0]
        self.assertIn("blob mismatch", entry["diagnostic"])
        self.assertEqual(entry["expected"], "aaaaaaaaaaaa")
        self.assertEqual(entry["actual"], "bbbbbbbbbbbb")

    def test_05_successful_comparison_passes(self) -> None:
        result = self._evaluate("match")
        self.assertTrue(result["gate_pass"])
        self.assertTrue(result["tier1_all_ok"])
        self.assertTrue(result["tier2_all_ok"])
        self.assertTrue(result["phase30_all_ok"])
        for entry in result["phase30"]:
            self.assertTrue(entry["ok"])
            self.assertIsNone(entry["diagnostic"])
            self.assertEqual(entry["expected"], entry["actual"])

    def test_06_breach_preserves_runtime_log_bytes_and_mtime(self) -> None:
        module = load_executor()
        breach = {
            "tag": "unit-test", "hashes": {}, "input_errors": [],
            "tier1_all_ok": False, "tier2_all_ok": True, "phase30_all_ok": True,
            "tier1": [{"file": "TIER1_DOC.md", "ok": False,
                       "diagnostic": "git rev-parse failed for deadbeef:TIER1_DOC.md (exit 128: fatal)"}],
            "tier2": [], "phase30": [], "gate_pass": False,
        }
        with mock.patch.object(module, "evaluate_gate", return_value=breach):
            with self.assertRaises(SystemExit):
                module.gate("unit-test")
        self.assertEqual(LOG.read_bytes(), self.log_bytes)
        self.assertEqual(sha256_file(LOG), self.log_hash)
        self.assertEqual(LOG.stat().st_mtime_ns, self.log_mtime)
        self.assertTrue(DIAGNOSTIC.exists())
        self.assertEqual(json.loads(DIAGNOSTIC.read_text())["breach"]["tag"], "unit-test")

    def test_07_breach_modifies_no_other_result_file(self) -> None:
        module = load_executor()
        breach = {
            "tag": "unit-test", "hashes": {}, "input_errors": [],
            "tier1_all_ok": False, "tier2_all_ok": False, "phase30_all_ok": False,
            "tier1": [{"file": "A", "ok": False, "diagnostic": "empty output"}],
            "tier2": [{"file": "B", "ok": False, "diagnostic": "empty output"}],
            "phase30": [{"file": "C", "ok": False, "diagnostic": "empty output"}],
            "gate_pass": False,
        }
        with mock.patch.object(module, "evaluate_gate", return_value=breach):
            with self.assertRaises(SystemExit):
                module.gate("unit-test")
        self.assertEqual(snapshot(), self.artifacts)

    def test_08_timeout_is_a_failed_check(self) -> None:
        result = self._evaluate("timeout")
        self._assert_all_failed(result)
        reasons = {e["diagnostic"] for e in result["phase30"]}
        self.assertTrue(all("TimeoutExpired" in r for r in reasons), reasons)

    def test_09_missing_git_executable_is_a_failed_check(self) -> None:
        result = self._evaluate("oserror")
        self._assert_all_failed(result)
        reasons = {e["diagnostic"] for e in result["phase30"]}
        self.assertTrue(all("FileNotFoundError" in r for r in reasons), reasons)

    def test_10_nonzero_exit_with_stdout_still_fails(self) -> None:
        result = self._evaluate("nonzero_with_stdout")
        self._assert_all_failed(result)
        reasons = {e["diagnostic"] for e in result["phase30"]}
        self.assertTrue(all("exit 1" in r for r in reasons), reasons)
        self.assertTrue(all("ambiguous argument" in r for r in reasons), reasons)

    def test_11_failures_array_is_emitted(self) -> None:
        module = load_executor()
        breach = {
            "tag": "unit-test", "hashes": {},
            "input_errors": [{"file": "ledger", "reason": "ledger unreadable at x (IsADirectoryError)"}],
            "tier1_all_ok": False, "tier2_all_ok": True, "phase30_all_ok": True,
            "tier1": [{"file": "TIER1_DOC.md", "ok": False,
                       "diagnostic": "git hash-object failed for TIER1_DOC.md (empty output)"}],
            "tier2": [], "phase30": [], "gate_pass": False,
        }
        buffer = io.StringIO()
        with mock.patch.object(module, "evaluate_gate", return_value=breach):
            with contextlib.redirect_stderr(buffer):
                with self.assertRaises(SystemExit):
                    module.gate("unit-test")
        payload = json.loads(buffer.getvalue())
        self.assertFalse(payload["gate_pass"])
        self.assertIn("failures", payload)
        reasons = {f["reason"] for f in payload["failures"]}
        self.assertIn("git hash-object failed for TIER1_DOC.md (empty output)", reasons)
        self.assertTrue(any("ledger unreadable" in (r or "") for r in reasons))
        self.assertEqual(payload["input_errors"][0]["file"], "ledger")
        self.assertIn("failures", DIAGNOSTIC.read_text())


if __name__ == "__main__":
    unittest.main()

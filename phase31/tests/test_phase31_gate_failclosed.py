"""Fail-closed tests for the Phase-31 pre-execution gate.

Every test that must observe a breach runs the **real executor entry point** in a
throwaway copy of the repository that has no ``.git``. That failure is
deterministic and independent of the production pins: the gate cannot resolve
the pinned commits, so the process stops before the ledger is read. Even if a
future re-pin made the pinned hashes match the working tree again, this fixture
still fails — so CI can never drift into running A1/B1 statistics.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "phase31" / "results"
LOG = RESULTS / "phase31_runtime_log.json"
DIAGNOSTIC = RESULTS / "phase31_gate_failure.json"
EXECUTOR = ROOT / "phase31" / "phase31_execute.py"

IGNORE = shutil.ignore_patterns(".git", "node_modules", ".venv", "_archive",
                                "dist", "__pycache__", "*.pyc", ".pytest_cache")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def snapshot(results: Path) -> dict[str, str]:
    return {p.name: sha256_file(p) for p in sorted(results.iterdir())
            if p.is_file() and p.name != DIAGNOSTIC.name}


def load_executor():
    import importlib.util
    spec = importlib.util.spec_from_file_location("phase31_execute_failclosed", EXECUTOR)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class GitlessCopy:
    """A real checkout of the tree with the Git metadata removed."""

    def __init__(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="phase31_gitless_"))
        self.root = self.tmp / "repo"
        shutil.copytree(ROOT, self.root, symlinks=True, ignore=IGNORE)
        self.results = self.root / "phase31" / "results"
        self.log = self.results / "phase31_runtime_log.json"

    def run(self) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(self.root / "phase31" / "phase31_execute.py")],
            cwd=self.root, capture_output=True, text=True, timeout=300)

    def cleanup(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)


class Phase31GateFailClosedTests(unittest.TestCase):
    def setUp(self) -> None:
        self.log_bytes = LOG.read_bytes()
        self.log_hash = sha256_file(LOG)
        self.log_mtime = LOG.stat().st_mtime_ns
        self.artifacts = snapshot(RESULTS)
        if DIAGNOSTIC.exists():
            DIAGNOSTIC.unlink()
        self.copy = GitlessCopy()
        self.addCleanup(self.copy.cleanup)
        self.proc = self.copy.run()
        self.addCleanup(lambda: DIAGNOSTIC.exists() and DIAGNOSTIC.unlink())

    def breach(self) -> dict:
        return json.loads((self.copy.results / DIAGNOSTIC.name).read_text())["breach"]

    def stderr_json(self) -> dict:
        text = self.proc.stderr
        return json.loads(text[text.index("{"):text.rindex("}") + 1])

    # ---------------------------------------------------------------- tests
    def test_01_diagnostic_target_is_not_the_runtime_log(self) -> None:
        module = load_executor()
        self.assertNotEqual(module.GATE_DIAGNOSTIC.name, LOG.name)
        self.assertEqual(module.GATE_DIAGNOSTIC.parent, RESULTS)

    def test_02_failure_is_deterministic_without_git(self) -> None:
        """No repository → the gate cannot resolve pins → exit 1, never stats."""
        self.assertEqual(self.proc.returncode, 1, self.proc.stderr[-2000:])
        self.assertIn("integrity gate breach", self.proc.stderr)
        payload = self.stderr_json()
        self.assertFalse(payload["gate_pass"])
        self.assertFalse(payload["tier1_all_ok"])
        self.assertNotIn("a1", payload)

    def test_03_runtime_log_byte_identical_after_failure(self) -> None:
        self.assertEqual(self.proc.returncode, 1)
        self.assertEqual(self.copy.log.read_bytes(),
                         (ROOT / "phase31" / "results" / LOG.name).read_bytes())
        self.assertEqual(sha256_file(self.copy.log), self.log_hash)
        self.assertEqual(self.copy.log.stat().st_mtime_ns,
                         (ROOT / "phase31" / "results" / LOG.name).stat().st_mtime_ns)

    def test_04_no_other_artifact_modified_after_failure(self) -> None:
        self.assertEqual(snapshot(self.copy.results), self.artifacts,
                         "no researched artifact may change on breach")

    def test_05_diagnostic_identifies_the_failed_gate(self) -> None:
        data = self.breach()
        self.assertEqual(data["tag"], "pre-execution")
        self.assertFalse(data["gate_pass"])
        self.assertFalse(data["tier1_all_ok"])
        reasons = [e["diagnostic"] for e in data["tier1"]]
        self.assertTrue(all("rev-parse failed" in r for r in reasons), reasons)
        payload = self.stderr_json()
        self.assertTrue(payload["failures"])
        self.assertIn("3831031f02938125fd34d9e18eb9ce2562fe992e", self.proc.stderr)
        self.assertIn(DIAGNOSTIC.name, self.proc.stderr)
        self.assertNotIn(LOG.name, self.proc.stderr)

    def test_06_valid_gate_follows_existing_path_without_writing(self) -> None:
        """A passing evaluation returns normally, writes nothing, runs no stats."""
        module = load_executor()
        check = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                               capture_output=True, text=True)
        if check.returncode != 0:
            raise unittest.SkipTest("git history unavailable")
        result = module.evaluate_gate("unit-test", p30_commit="HEAD")
        self.assertTrue(result["gate_pass"], result)
        self.assertTrue(result["tier1_all_ok"])
        self.assertTrue(result["tier2_all_ok"])
        self.assertTrue(result["phase30_all_ok"])
        self.assertEqual(snapshot(RESULTS), self.artifacts)

    def test_07_production_pins_are_unchanged(self) -> None:
        module = load_executor()
        self.assertEqual(module.P30_COMMIT,
                         "3831031f02938125fd34d9e18eb9ce2562fe992e")
        self.assertEqual(module.P29_EXP_COMMIT,
                         "a3dc35ee9a51d42dd3c56f239deac9cd60d726e9")
        self.assertEqual(module.P29_DOC_COMMIT,
                         "2011d2385b525be92d5e39fcb214ee44661a7479")

    def test_08_passing_gate_is_never_reached_in_this_scenario(self) -> None:
        """The intentional failure cannot degrade into a successful run."""
        self.assertEqual(self.proc.returncode, 1)
        # The gate prints a one-line status; the statistics summary (a JSON
        # object keyed by "a1") is only emitted after a successful run.
        self.assertIn("[gate:pre-execution] pass=False", self.proc.stdout)
        self.assertNotIn('"a1"', self.proc.stdout)
        payload = self.stderr_json()
        self.assertFalse(payload["gate_pass"])
        self.assertEqual(payload["gate"], "pre-execution")
        self.assertEqual(
            sha256_file(self.copy.results / "A1_summary.json"),
            sha256_file(ROOT / "phase31" / "results" / "A1_summary.json"),
            "A1 statistics must not have been recomputed")
        self.assertFalse(DIAGNOSTIC.exists(),
                         "the workspace repository must not be touched")


if __name__ == "__main__":
    unittest.main()

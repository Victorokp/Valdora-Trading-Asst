"""Phase-21 test package.

Exists so the suite can be invoked by module path, which keeps the
repository root on ``sys.path`` (the tests import ``phase21_reconstruction``
as a top-level module):

    uv run --frozen python -m unittest -v tests.test_phase21_reconstruction

This package intentionally does not run discovery over the whole ``tests``
directory: ``tests/test_phase21_historical_reference.py`` regenerates the
historical ledger in ``phase21_experiment_results/`` and is excluded from
ordinary CI for that reason (see RESEARCH_REPRODUCTION_AUDIT_2026-11-11.md).
"""

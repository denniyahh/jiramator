"""Shared test fixtures for Jiramator."""

from pathlib import Path

import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"
CONFIGS_DIR = Path(__file__).parent.parent / "configs"


@pytest.fixture
def org_config_path():
    """Path to the example org config."""
    return CONFIGS_DIR / "org.example" / "example.yaml"


@pytest.fixture
def team_config_path():
    """Path to the Calcs team config fixture.

    Lives under tests/fixtures/ (tracked) rather than configs/teams/
    (gitignored, personal/team-specific) so the test suite is reproducible
    on a fresh clone regardless of local config state.
    """
    return FIXTURES_DIR / "teams" / "calcs.yaml"


@pytest.fixture(autouse=True)
def _isolate_runs_dir(tmp_path, monkeypatch):
    """Keep default-path run reports out of the repo's real ``.jiramator/runs``.

    Commands invoked without ``--report`` write to ``RUNS_DIR``; point it at a
    per-test temp dir (same ``.jiramator/runs`` suffix, so path-shape
    assertions still hold). Tests that set ``RUNS_DIR`` themselves override this.
    """
    monkeypatch.setattr(
        "jiramator.run_report.RUNS_DIR", tmp_path / ".jiramator" / "runs"
    )


# Hypothesis profiles for the property tests (tests/test_*_properties.py).
# On CI, Hypothesis loads its built-in "ci" profile by itself (fixed seeds,
# no deadline). HYPOTHESIS_PROFILE=nightly, set by the nightly
# property-tests run, adds more examples and random seeds. Hypothesis is
# only needed by those tests: without it, they are left out of the run.
try:
    from hypothesis import settings as _hypothesis_settings
except ImportError:
    # Without Hypothesis, leave the property tests out of this run instead
    # of failing on import; the property-tests job installs it.
    collect_ignore_glob = ["*_properties.py"]
else:
    import os as _os

    _hypothesis_settings.register_profile(
        "nightly",
        parent=_hypothesis_settings.get_profile("ci"),
        max_examples=2000,
        derandomize=False,
    )
    if "HYPOTHESIS_PROFILE" in _os.environ:
        _hypothesis_settings.load_profile(_os.environ["HYPOTHESIS_PROFILE"])

"""The workflow a church's copy runs on GitHub. It cannot be run here, so these hold it
to what its first real runs taught."""

import re

from kit import ROOT

WORKFLOW = ROOT / ".github" / "workflows" / "site.yml"


def jobs() -> dict[str, str]:
    """Each job's name and its text, read without a YAML library."""
    text = WORKFLOW.read_text(encoding="utf-8")
    body = text.split("\njobs:\n", 1)[1]
    parts = re.split(r"(?m)^  ([a-z][a-z-]*):\n", body)
    return {name: chunk for name, chunk in zip(parts[1::2], parts[2::2])}


def test_the_site_is_built_and_published_in_separate_jobs():
    # In one job, a publish that failed could not be run again: the build ran again
    # too and uploaded a second site, and GitHub refuses to choose between two.
    found = jobs()
    assert list(found) == ["build", "publish"]
    assert "upload-pages-artifact" in found["build"]
    assert "deploy-pages" not in found["build"]
    assert "deploy-pages" in found["publish"]
    assert "needs: build" in found["publish"]
    assert "checkout" not in found["publish"], "publishing needs nothing from the repository"


def test_the_data_is_checked_before_anything_is_built():
    build = jobs()["build"]
    assert build.index("uv run kit check") < build.index("uv run kit build")


def test_it_runs_on_a_push_or_by_hand_and_on_no_clock():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "workflow_dispatch" in text and "push:" in text
    assert "schedule" not in text.split("\njobs:\n", 1)[0].split("\non:\n", 1)[1]


def test_the_starter_itself_builds_nothing():
    assert "github.repository != 'solafide-dev/sermon-kit'" in jobs()["build"]

"""SERMONS_HOME: run against a site folder outside the repo."""

import json
import os
import subprocess
import sys

from sermons import TOOL

HOME = TOOL.parent.parent  # the church folder this copy of the tool sits in

SHOW = """
import json
import sermons
from sermons import config
print(json.dumps({
    "data": str(sermons.DATA), "sermons": str(sermons.SERMON_DIR),
    "transcripts": str(sermons.TRANSCRIPT_DIR), "dist": str(sermons.DIST),
    "bible": str(sermons.BIBLE_DIR), "site_toml": str(config.CHURCH_TOML),
}))
"""


def paths(home: str | None) -> dict:
    """The paths a fresh interpreter sees, with SERMONS_HOME set or unset."""
    env = {k: v for k, v in os.environ.items() if k != "SERMONS_HOME"}
    if home is not None:
        env["SERMONS_HOME"] = home
    out = subprocess.run([sys.executable, "-c", SHOW], cwd=TOOL, env=env, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def test_default_is_the_repo():
    p = paths(None)
    assert p["data"] == str(HOME / "data")
    assert p["dist"] == str(HOME / "dist")
    assert p["site_toml"] == str(HOME / "church.toml")
    assert p["bible"] == str(TOOL / "bible")


def test_empty_value_is_the_repo():
    assert paths("")["data"] == str(HOME / "data")


def test_site_folder(tmp_path):
    p = paths(str(tmp_path))
    home = tmp_path.resolve()
    assert p["site_toml"] == str(home / "church.toml")
    assert p["data"] == str(home / "data")
    assert p["sermons"] == str(home / "data" / "sermons")
    assert p["transcripts"] == str(home / "data" / "transcripts")
    assert p["dist"] == str(home / "dist")
    # The Bibles are shared, so they stay with the tool.
    assert p["bible"] == str(TOOL / "bible")


def test_config_reads_site_folder(tmp_path):
    (tmp_path / "church.toml").write_text(
        'schema = 1\n[church]\nname = "Elsewhere"\ntimezone = "UTC"\n'
        '[site]\ntitle = "T"\nurl = "https://example.org"\n'
        '[source]\ntype = "youtube"\nplaylist = "PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13"\n',
        encoding="utf-8",
    )
    env = {**os.environ, "SERMONS_HOME": str(tmp_path)}
    code = "from sermons.config import settings; print(settings()['church']['name'])"
    out = subprocess.run([sys.executable, "-c", code], cwd=TOOL, env=env, capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "Elsewhere"

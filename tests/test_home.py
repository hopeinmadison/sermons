"""KIT_HOME: run the kit against a church's folder that is somewhere else."""

import json
import os
import subprocess
import sys

from conftest import CHURCH_TOML, REPO

SHOW = """
import json
import kit
from kit import settings
print(json.dumps({
    "root": str(kit.ROOT), "data": str(kit.DATA), "sermons": str(kit.SERMON_DIR), "work": str(kit.WORK),
    "config": str(kit.CONFIG), "flows": str(kit.FLOWS), "dist": str(kit.DIST),
    "contracts": str(kit.CONTRACTS), "church_toml": str(settings.CHURCH_TOML),
    "tool_folders": [str(p) for p, _ in kit.tool_folders()],
}))
"""


def paths(home: str | None) -> dict:
    """The paths a fresh interpreter sees, with KIT_HOME set or unset."""
    env = {k: v for k, v in os.environ.items() if k != "KIT_HOME"}
    if home is not None:
        env["KIT_HOME"] = home
    out = subprocess.run([sys.executable, "-c", SHOW], cwd=REPO, env=env, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def test_default_is_the_folder_the_kit_is_in():
    p = paths(None)
    assert p["root"] == str(REPO)
    assert p["data"] == str(REPO / "data") and p["church_toml"] == str(REPO / "church.toml")
    assert p["tool_folders"] == [str(REPO / "tools"), str(REPO / "custom" / "tools")]


def test_empty_value_is_the_folder_the_kit_is_in():
    assert paths("")["root"] == str(REPO)


def test_another_churchs_folder(tmp_path):
    p = paths(str(tmp_path))
    home = tmp_path.resolve()
    assert p["church_toml"] == str(home / "church.toml")
    assert p["sermons"] == str(home / "data" / "sermons")
    assert (p["config"], p["flows"], p["work"], p["dist"]) == tuple(str(home / n) for n in ("config", "flows", "work", "dist"))
    # The contracts stay with the kit, and tools come from the kit and then the church.
    assert p["contracts"] == str(REPO / "contracts")
    assert p["tool_folders"] == [str(REPO / "tools"), str(home / "custom" / "tools")]


def test_settings_are_read_from_the_churchs_folder(tmp_path):
    (tmp_path / "church.toml").write_text(CHURCH_TOML.replace("Grace Chapel", "Elsewhere"), encoding="utf-8")
    env = {**os.environ, "KIT_HOME": str(tmp_path)}
    code = "from kit.settings import settings; print(settings()['church']['name'])"
    out = subprocess.run([sys.executable, "-c", code], cwd=REPO, env=env, capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "Elsewhere"

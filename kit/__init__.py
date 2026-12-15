"""Sermon Kit: one church's sermon data, and the tasks, tools and flows that work on it.

Paths only. Everything else asks for them from here.
"""

import os
from pathlib import Path

# The copy of the kit this code is in: contracts/, tools/ and the code itself.
KIT = Path(__file__).resolve().parent.parent

# One church's folder: church.toml, config/, flows/, data/ and the rest. The kit sits in
# the same folder in a church's own repository. KIT_HOME points at another church's
# folder instead, so several churches can be tried from one copy of the kit.
ROOT = Path(os.environ.get("KIT_HOME") or KIT).resolve()

DATA = ROOT / "data"
SERMON_DIR = DATA / "sermons"
TRANSCRIPT_DIR = DATA / "transcripts"
PICTURE_DIR = DATA / "pictures"
CONFIG = ROOT / "config"
RESOURCES = ROOT / "resources"
FLOWS = ROOT / "flows"
WORK = ROOT / "work"  # recordings and working files; never committed
DIST = ROOT / "dist"

CONTRACTS = KIT / "contracts"

# What this church has made for itself, in the kit's own formats: pieces, tasks, tools,
# checks and products. Each is called by its name with CUSTOM_PREFIX in front, so it can
# never be mistaken for the kit's, and an update of the kit never touches the folder.
CUSTOM = ROOT / "custom"
CUSTOM_PREFIX = "custom-"

# The data format this code reads and writes. data/kit.json records it.
FORMAT = 2


def tool_folders() -> list[tuple[Path, str]]:
    """Where tools are looked for, each with what goes in front of its tools' names: the
    kit's own, then the church's in custom/tools/."""
    return [(KIT / "tools", ""), (CUSTOM / "tools", CUSTOM_PREFIX)]


def product_folders() -> list[tuple[Path, str]]:
    """Where products are looked for: the kit's own, then the church's."""
    return [(KIT / "products", ""), (CUSTOM / "products", CUSTOM_PREFIX)]

"""Products: what is made from the sermon data for people to use.

A tool changes a sermon's data. A product only reads it: it takes every sermon's record
and makes something from them, and never writes to a record. The website (the Sermon
Indexer) is the first. A product is a folder in products/ with a product.toml that says
what it is, which pieces of sermon data it reads and the settings it takes, and a
product.py with a `build(job)` function. One the church made for itself is a folder in
custom/products/, and is called by its folder's name with "custom-" in front.

A product's settings work as a tool's do: the defaults in its product.toml, then the
church's config/<product>.toml.
"""

from __future__ import annotations

import importlib.util
import sys
import tomllib
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from . import CUSTOM_PREFIX, DIST, product_folders
from . import contracts, tools
from .settings import ConfigError
from .settings import settings as church_settings


@dataclass
class Product:
    name: str
    folder: Path
    title: str
    about: str
    best: str = ""
    cost: str = ""
    reads: tuple[str, ...] = ()
    settings: dict = field(default_factory=dict)
    setup: list = field(default_factory=list)
    problems: list = field(default_factory=list)
    # A product shares the settings and set-up code with tools, which look for these.
    place: str = ""
    service: bool = False
    kind: str = "product"

    @property
    def custom(self) -> bool:
        return self.name.startswith(CUSTOM_PREFIX)

    @property
    def where(self) -> str:
        return f"custom/products/{self.folder.name}" if self.custom else f"products/{self.folder.name}"


@dataclass
class Job:
    """What a product is given when it is built."""

    product: Product
    settings: dict
    church: dict
    base: str = "/"  # the path the site is served from
    search: bool = True  # whether to build the search index
    out: Path = DIST

    def log(self, message: str) -> None:
        print(f"  {message}", flush=True)


def _read(folder: Path, prefix: str) -> Product:
    called, problems = prefix + folder.name, []
    try:
        raw = tomllib.loads((folder / "product.toml").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as err:
        return Product(called, folder, folder.name, "", problems=[f"product.toml cannot be read ({err})."])
    if raw.get("name", folder.name) != folder.name:
        problems.append(f"'name' is {raw['name']!r} but its folder is {folder.name!r}. A product's name is its folder's name.")
    for key in ("title", "about"):
        if not raw.get(key):
            problems.append(f"missing '{key}'.")
    reads = tuple(raw.get("reads", ()))
    for piece in reads:
        if piece not in contracts.pieces():
            problems.append(f"reads a piece {piece!r} that is not a piece of sermon data. `uv run kit pieces` lists them.")
    settings = dict(raw.get("settings", {}))
    for key, spec in settings.items():
        if not isinstance(spec, dict) or not spec.get("about"):
            problems.append(f"setting '{key}' needs an 'about' that says what it is.")
    setup = list(raw.get("setup", []))
    for item in setup:
        if not isinstance(item, dict) or not item.get("what") or not item.get("check"):
            problems.append("each [[setup]] item needs 'what' and 'check'.")
    if not (folder / "product.py").exists():
        problems.append("a product needs a product.py beside its product.toml, with a build(job) function.")
    return Product(name=called, folder=folder, title=raw.get("title", folder.name), about=raw.get("about", ""),
                   best=raw.get("best", ""), cost=raw.get("cost", ""), reads=reads, settings=settings,
                   setup=setup, problems=problems)


@lru_cache(maxsize=1)
def every() -> dict[str, Product]:
    """Every product, by name: the kit's own, then the church's."""
    found: dict[str, Product] = {}
    for base, prefix in product_folders():
        if not base.is_dir():
            continue
        for folder in sorted(p for p in base.iterdir() if p.is_dir() and (p / "product.toml").exists()):
            found.setdefault(prefix + folder.name, _read(folder, prefix))
    return found


def get(name: str) -> Product:
    product = every().get(name)
    if product is None:
        raise ConfigError(f"there is no product named {name!r}. `uv run kit products` lists them.", "products")
    return product


def settings_for(name: str) -> dict:
    """A product's settings in force: its defaults, then config/<product>.toml."""
    return tools.settings_for(get(name))


def module(product: Product):
    """The product's product.py, loaded as a package so it can import the files beside it."""
    name = "kit_product_" + product.name.replace("-", "_")
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, product.folder / "product.py",
                                                  submodule_search_locations=[str(product.folder)])
    loaded = importlib.util.module_from_spec(spec)
    sys.modules[name] = loaded
    try:
        spec.loader.exec_module(loaded)
    except BaseException:
        del sys.modules[name]
        raise
    return loaded


def build(name: str, base: str = "/", search: bool = True) -> None:
    product = get(name)
    if product.problems:
        raise ConfigError("; ".join(product.problems), f"{product.where}/product.toml")
    job = Job(product=product, settings=tools.settings_for(product), church=church_settings(), base=base, search=search)
    module(product).build(job)

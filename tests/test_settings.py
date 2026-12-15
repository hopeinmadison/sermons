"""church.toml: the church's own details and its branding. Each tool's settings are
elsewhere (config/<tool>.toml) and are tested with the tools."""

import pytest

from conftest import CHURCH_TOML, REPO
from kit.settings import ConfigError, load


def write(tmp_path, text: str):
    path = tmp_path / "church.toml"
    path.write_text(text, encoding="utf-8")
    return path


def themed_css(css, branding):
    from conftest import tool_file

    return tool_file("sermon-index", "build").themed_css(css, branding)


def test_the_starters_own_file_loads():
    cfg = load(REPO / "church.toml")
    assert cfg["church"]["name"] == "Grace Community Church"
    assert cfg["branding"]["theme"] == "classic"


def test_the_starters_branding_leaves_the_stylesheet_as_it_is():
    css = (REPO / "products" / "sermon-index" / "static" / "style.css").read_text(encoding="utf-8")
    assert themed_css(css, load(REPO / "church.toml")["branding"]) == css


def test_a_small_file_gets_defaults(tmp_path):
    cfg = load(write(tmp_path, CHURCH_TOML.replace('location = "Springfield, Ohio"\n', "")))
    assert cfg["church"]["location"] == "" and cfg["branding"]["style"]["sermon_list"] == "rows"


@pytest.mark.parametrize(
    "change, message",
    [
        (lambda t: t.replace('timezone = "America/Chicago"\n', ""), r"missing required key 'timezone' in \[church\]"),
        (lambda t: t.replace("America/Chicago", "Central"), "is not a time zone name"),
        (lambda t: t.replace("schema = 2\n", ""), "schema"),
        (lambda t: t.replace("schema = 2", "schema = 3"), "schema 3 is not supported"),
        (lambda t: t + '\n[podcast]\nfeed = "x"\n', r"unknown section \[podcast\]"),
        (lambda t: t + '\n[branding]\ntheme = "neon"\n', "unknown \\[branding\\] theme 'neon'"),
        (lambda t: t + '\n[branding.style]\nsermon_list = "tiles"\n', "is not one of: rows, cards"),
        (lambda t: t + '\n[branding.style]\nsparkle = "yes"\n', "unknown key 'sparkle'"),
    ],
)
def test_a_problem_is_said_plainly(tmp_path, change, message):
    with pytest.raises(ConfigError, match=message):
        load(write(tmp_path, change(CHURCH_TOML)))


def test_a_missing_file(tmp_path):
    with pytest.raises(ConfigError, match="not found"):
        load(tmp_path / "church.toml")


@pytest.mark.parametrize("text", [
    'schema = 1\n[church]\nname = "A"\ntimezone = "UTC"\n[site]\ntitle = "T"\n',
    '[church]\nname = "A"\ntimezone = "UTC"\n[source]\ntype = "rss"\n',
])
def test_the_earlier_layout_points_to_migrate(tmp_path, text):
    with pytest.raises(ConfigError, match="uv run kit migrate"):
        load(write(tmp_path, text))


def test_a_tools_section_left_in_a_new_file_is_refused(tmp_path):
    with pytest.raises(ConfigError, match=r"\[site\] does not belong in church.toml any more"):
        load(write(tmp_path, CHURCH_TOML + '\n[site]\ntitle = "T"\n'))


def test_theme_colour_replaced():
    css = ":root {\n  --accent: #111;\n}\n@media (prefers-color-scheme: dark) {\n  :root {\n    --accent: #222;\n  }\n}\n"
    branding = {"colors": {"accent": "#abc", "dark": {"accent": "#def"}}, "fonts": {}}
    out = themed_css(css, branding)
    assert "--accent: #abc;" in out and "--accent: #def;" in out


@pytest.mark.parametrize("theme", ["classic", "midnight", "paper", "bold"])
def test_every_theme_applies_to_the_stylesheet(tmp_path, theme):
    cfg = load(write(tmp_path, CHURCH_TOML + f'\n[branding]\ntheme = "{theme}"\n'))
    css = themed_css((REPO / "products" / "sermon-index" / "static" / "style.css").read_text(encoding="utf-8"), cfg["branding"])
    assert css.count(":root {") == 3  # light, dark, and the print block the theme leaves alone
    if theme == "midnight":
        assert "--on-accent: #141204;" in css.split("@media (prefers-color-scheme: dark)")[1]


def test_a_churchs_own_colour_wins_over_its_theme(tmp_path):
    cfg = load(write(tmp_path, CHURCH_TOML + '\n[branding]\ntheme = "midnight"\n[branding.colors]\naccent = "#123456"\n'))
    assert cfg["branding"]["colors"]["accent"] == "#123456"
    assert cfg["branding"]["fonts"]  # the rest of the theme is still there

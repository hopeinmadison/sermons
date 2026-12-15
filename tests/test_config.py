import pytest

from sermons import TOOL
from sermons.build import themed_css
from sermons.config import ConfigError, inference_for, load
from sermons.transcription import prompt

REFERENCE = TOOL / "church.example.toml"


def write(tmp_path, text: str):
    path = tmp_path / "church.toml"
    path.write_text(text, encoding="utf-8")
    return path


MINIMAL = """schema = 1
[church]
name = "Grace Chapel"
timezone = "America/New_York"
[site]
title = "Grace Chapel Sermons"
url = "https://example.org"
[source]
type = "rss"
feed_url = "https://example.org/feed.xml"
"""


def test_loads_reference_file():
    cfg = load(REFERENCE)
    assert cfg["church"]["name"] == "Grace Community Church"
    assert cfg["source"]["type"] == "rss"
    assert cfg["bible"]["display"] == "bsb"
    assert cfg["bible"]["match"] == ["bsb", "kjv", "asv"]
    assert inference_for("summarize", cfg) == {"provider": "gemini", "model": cfg["inference"]["model"]}


def test_reference_whisper_prompt_is_unchanged():
    assert prompt(load(REFERENCE)) == (
        "A sermon from Grace Community Church in Springfield, Ohio. Turn in your Bibles to "
        "Romans 8:28, 1 Corinthians 13:4-7, and Psalm 23."
    )


def test_reference_theme_leaves_style_css_unchanged():
    css = (TOOL / "sermons" / "static" / "style.css").read_text(encoding="utf-8")
    assert themed_css(css, load(REFERENCE)["branding"]) == css


def test_minimal_file_gets_defaults(tmp_path):
    cfg = load(write(tmp_path, MINIMAL))
    assert cfg["church"]["location"] == ""
    assert cfg["transcription"]["provider"] == "whisper"
    assert prompt(cfg).startswith("A sermon from Grace Chapel. Turn")


def test_theme_colour_replaced():
    css = ":root {\n  --accent: #111;\n}\n@media (prefers-color-scheme: dark) {\n  :root {\n    --accent: #222;\n  }\n}\n"
    branding = {"colors": {"accent": "#abc", "dark": {"accent": "#def"}}, "fonts": {}}
    out = themed_css(css, branding)
    assert "--accent: #abc;" in out and "--accent: #def;" in out


def test_missing_file(tmp_path):
    with pytest.raises(ConfigError, match="not found"):
        load(tmp_path / "church.toml")


def test_missing_required_key(tmp_path):
    with pytest.raises(ConfigError, match=r"missing required key 'timezone' in \[church\]"):
        load(write(tmp_path, MINIMAL.replace('timezone = "America/New_York"\n', "")))


def test_missing_feed_url_for_rss(tmp_path):
    with pytest.raises(ConfigError, match="feed_url"):
        load(write(tmp_path, MINIMAL.replace('feed_url = "https://example.org/feed.xml"\n', "")))


def test_missing_schema(tmp_path):
    with pytest.raises(ConfigError, match="schema"):
        load(write(tmp_path, MINIMAL.replace("schema = 1\n", "")))


@pytest.mark.parametrize(
    "extra, kind",
    [
        ('[inference]\nprovider = "nope"\n', "inference"),
        ('[transcription]\nprovider = "nope"\n', "transcription"),
        ('[inference.tasks.summarize]\nprovider = "nope"\nmodel = "x"\n', "inference"),
    ],
)
def test_unknown_provider(tmp_path, extra, kind):
    with pytest.raises(ConfigError, match=f"unknown {kind} provider 'nope'"):
        load(write(tmp_path, MINIMAL + extra))


def test_unknown_source(tmp_path):
    with pytest.raises(ConfigError, match="unknown source provider 'vimeo'"):
        load(write(tmp_path, MINIMAL.replace('type = "rss"', 'type = "vimeo"')))


YOUTUBE = MINIMAL.replace(
    'type = "rss"\nfeed_url = "https://example.org/feed.xml"\n',
    'type = "youtube"\nplaylist = "PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13"\n',
)


def test_youtube_defaults(tmp_path):
    cfg = load(write(tmp_path, YOUTUBE))
    assert cfg["source"]["listen_label"] == "YouTube"
    assert cfg["source"]["listen_url"] == "https://www.youtube.com/playlist?list=PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13"
    assert cfg["source"]["speaker"] == ""


def test_youtube_playlist_url_and_own_listen_link(tmp_path):
    text = YOUTUBE.replace(
        'playlist = "PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13"',
        'playlist = "https://www.youtube.com/watch?v=PyBpWQ2Qz8I&list=PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13"\n'
        'listen_url = ""\nspeaker = "Sam Lee"',
    )
    cfg = load(write(tmp_path, text))
    assert cfg["source"]["listen_url"] == ""  # set empty on purpose: no footer link
    assert cfg["source"]["listen_label"] == "YouTube"
    assert cfg["source"]["speaker"] == "Sam Lee"


def test_youtube_missing_playlist(tmp_path):
    with pytest.raises(ConfigError, match="missing required key 'playlist'"):
        load(write(tmp_path, YOUTUBE.replace('playlist = "PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13"\n', "")))


def test_youtube_bad_playlist(tmp_path):
    with pytest.raises(ConfigError, match="not a YouTube playlist"):
        load(write(tmp_path, YOUTUBE.replace("PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13", "https://www.youtube.com/@church")))


def test_agent_provider_waits_then_reads_answer(tmp_path, monkeypatch):
    from sermons import inference
    from sermons.inference import agent

    monkeypatch.setattr(agent, "FOLDER", tmp_path / ".agent")
    model = agent.create("claude-sonnet")
    with pytest.raises(inference.Pending):
        model.generate("rules v1", "the sermon")
    (prompt,) = (tmp_path / ".agent").glob("*.prompt.md")
    assert "rules v1" in prompt.read_text(encoding="utf-8")
    prompt.with_name(prompt.name.replace(".prompt.", ".response.")).write_text("An answer.\n", encoding="utf-8")
    # The instructions may change between passes; the answer is still found.
    assert model.generate("rules v2", "the sermon") == "An answer."


@pytest.mark.parametrize("theme", ["classic", "midnight", "paper", "bold"])
def test_every_theme_applies_to_the_stylesheet(tmp_path, theme):
    from sermons.build import themed_css
    from sermons.config import load

    text = (TOOL / "church.example.toml").read_text(encoding="utf-8").replace('theme = "classic"', f'theme = "{theme}"')
    # Leave the reference file's own colours and fonts out, so the theme's show.
    head, _, rest = text.partition("[branding.colors]")
    text = head + "[source]" + rest.partition("[source]")[2]
    path = tmp_path / "church.toml"
    path.write_text(text, encoding="utf-8")
    css = themed_css((TOOL / "sermons" / "static" / "style.css").read_text(encoding="utf-8"), load(path)["branding"])
    assert css.count(":root {") == 3  # light, dark, and the print block the theme leaves alone
    if theme == "midnight":
        assert "--on-accent: #141204;" in css.split("@media (prefers-color-scheme: dark)")[1]


def test_unknown_theme_and_style_are_refused(tmp_path):
    from sermons.config import ConfigError, load

    text = (TOOL / "church.example.toml").read_text(encoding="utf-8")
    for old, new in [('theme = "classic"', 'theme = "neon"'), ('sermon_list = "rows"', 'sermon_list = "tiles"')]:
        path = tmp_path / "church.toml"
        path.write_text(text.replace(old, new), encoding="utf-8")
        with pytest.raises(ConfigError):
            load(path)


def test_title_from_must_be_a_known_choice():
    from sermons.config import DEFAULTS, TITLE_SOURCES

    assert DEFAULTS["summarize"]["title_from"] in TITLE_SOURCES and "image" in TITLE_SOURCES

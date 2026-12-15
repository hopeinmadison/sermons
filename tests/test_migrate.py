"""kit migrate: a church in the earlier layout is brought to this one, and nothing it had
is lost. The church here is a small one written the way the earlier version wrote it."""

import json
import tomllib

import pytest

OLD_CHURCH = '''# This church's settings.
schema = 1

# Who the church is.
[church]
name = "Grace Chapel"
location = "Springfield, Ohio"
timezone = "America/Chicago"

# Who runs the weekly job.
[weekly]
run_by = "actions"

[site]
title = "Grace Chapel Sermons"
url = "https://sermons.example.org"

# How the site looks.
[branding]
wordmark_bold = "Grace"
wordmark_plain = "Chapel"
templates = "tools/sermon-index/sermons/templates/"

[source]
type = "rss"
feed_url = "https://example.org/podcast/feed.xml"
listen_label = "Spotify"
listen_url = "https://open.spotify.com/show/abc"
speaker = "John Smith"

[bible]
display = "kjv"

[bible.link]
label = "ESV"
url = "https://www.esv.org/{ref}/"

[transcription]
model = "medium"
hint = "Pastor John preaches."

[summarize]
preacher = "as Pastor John"
'''
FIRST, SECOND, THIRD = "2026-03-01-the-door", "2026-03-08-the-good-shepherd", "2026-03-15-untitled"


def old_record(sermon_id: str, **more) -> dict:
    return {
        "id": sermon_id, "guid": f"guid-{sermon_id}", "title": "The Good Shepherd", "date": sermon_id[:10],
        "published": f"{sermon_id[:10]}T17:30:00+00:00", "speaker": "", "passage": "John 10", "summary": "From the feed.",
        "duration": 1800, "audio_url": f"https://example.org/{sermon_id}.mp3", "audio_bytes": 1234,
        "link": f"https://example.org/{sermon_id}", "image": "http://example.org/art.jpg", **more,
    }


@pytest.fixture
def old(church):
    """The church as the earlier version left it."""
    church.records.MARKER.unlink()
    church.write("church.toml", OLD_CHURCH)
    put = lambda where, value, **how: church.write(where, json.dumps(value, **how))  # noqa: E731
    put(f"data/sermons/{FIRST}.json", old_record(FIRST, title="The Door", speaker="Jane Doe", youtube_id="abc12345678",
                                                 published_to={"youtube": "https://youtu.be/abc12345678", "facebook": "https://www.facebook.com/x/videos/1"},
                                                 source_file="2026-03-01_The-Door.mp4", campus="North"))
    put(f"data/sermons/{SECOND}.json", old_record(SECOND, title="Good Shepherd (corrected)", transcript_note="The first minute is missing."))
    put(f"data/sermons/{THIRD}.json", old_record(THIRD, title="Untitled", passage="", hidden=True))
    # Transcripts as the earlier version wrote them: every number on its own line.
    segments = [[0.0, 2.5, "Good morning."], [3.0, 5.0, "Turn to John 10."]]
    for sermon_id in (FIRST, SECOND):
        put(f"data/transcripts/{sermon_id}.json", {"model": "large-v3-turbo", "duration": 1800.0, "segments": segments}, indent=2)
    put(f"data/summaries/{FIRST}.json", {"model": "gemini-4-hydrogen", "summary": "Jesus is the door.", "topics": ["Grace"],
                                         "anchor": "John 10:1-10", "title": "I Am the Door",
                                         "sections": [{"topic": "Prayer", "start": 60, "end": 300, "note": ""}, {"topic": "Grace", "start": 9, "end": 9}]})
    put(f"data/summaries/{SECOND}.json", {"model": "gemini-4-hydrogen", "summary": "Jesus is the shepherd.", "topics": ["Grace"],
                                          "anchor": "John 10:11-18", "title": "A Title The Reader Wrote", "sermon": {"start": 10, "end": 900}})
    put("data/overrides.json", {SECOND: {"title": "Good Shepherd (corrected)"}, "2020-01-01-gone": {"hidden": True}})
    # What merging the newer kit brings with it: the kit's example settings for the website.
    church.write("config/sermon-index.toml", 'title = "Grace Community Church Sermons"\nurl = "https://sermons.example.org"\n'
                                             'listen_url = "https://open.spotify.com/show/your-show-id"\n')
    church.write("agent/flow.md", "# How the work is done\n")
    church.write("agent/tools/post.py", "print('posted')\n")
    return church


def reload(church):
    """The kit read the settings before they moved; read them again."""
    church.settings.settings.cache_clear()
    church.tools.config.cache_clear()
    return church


def test_the_earlier_layout_is_refused_until_it_is_moved(old, capsys):
    code, said = old.kit("check", capsys=capsys)
    assert code == 1 and "Run `uv run kit migrate`" in said


def test_a_dry_run_says_what_would_change_and_changes_nothing(old, capsys):
    before = {p: p.read_bytes() for p in old.home.rglob("*") if p.is_file()}
    code, said = old.kit("migrate", "--dry-run", capsys=capsys)
    assert code == 0
    assert "would: replace config/sermon-index.toml, which holds the kit's examples" in said and "would: write config/import-podcast.toml" in said
    assert "would: move 3 sermon records to the new format (2 with their summary folded in)" in said
    assert "would: rewrite 2 transcripts" in said and "Nothing was changed." in said
    assert {p: p.read_bytes() for p in old.home.rglob("*") if p.is_file()} == before


def test_a_church_is_moved(old, capsys):
    code, said = old.kit("migrate", capsys=capsys)
    assert code == 0, said
    assert "note: data/overrides.json names 2020-01-01-gone, which has no record" in said
    assert "docs/on-a-schedule.md" in said  # GitHub ran the weekly job, and the kit ships no schedule now
    assert "note: agent/flow.md described the work step by step" in said and "note: agent/tools/ holds tools the agent wrote" in said
    church = reload(old)
    home = church.home

    # Settings: the church and its look stay; each tool's settings are its own file.
    text = (home / "church.toml").read_text(encoding="utf-8")
    moved = tomllib.loads(text)
    assert moved["schema"] == 2 and set(moved) == {"schema", "church", "branding"}
    assert "# Who the church is." in text and "# How the site looks." in text and "weekly" not in text
    assert moved["branding"]["templates"] == "products/sermon-index/templates/"
    config = lambda tool: tomllib.loads((home / "config" / f"{tool}.toml").read_text(encoding="utf-8"))  # noqa: E731
    assert config("sermon-index") == {
        "title": "Grace Chapel Sermons", "url": "https://sermons.example.org", "listen_label": "Spotify",
        "listen_url": "https://open.spotify.com/show/abc",
        "bible": {"display": "kjv", "link": {"label": "ESV", "url": "https://www.esv.org/{ref}/"}},
    }
    assert config("import-podcast") == {"feed": "https://example.org/podcast/feed.xml", "speaker": "John Smith"}
    assert config("transcribe") == {"model": "medium", "hint": "Pastor John preaches."}
    assert config("read-transcript") == {"preacher": "as Pastor John", "answered_by": "gemini"}
    assert not (home / "config" / "import-youtube.toml").exists()

    # The job the church was doing is a flow, with its page.
    flow = church.flows.get("website")
    assert [step.tool for step in flow.steps.values()] == ["import-podcast", "fetch-recording", "transcribe", "read-transcript", "push-to-github"]
    assert (home / "flows" / "website.md").exists() and (home / "flows" / "README.md").exists()

    # Data: summaries folded in, corrections applied as a person's word, the old files gone.
    assert not (home / "data" / "summaries").exists() and not (home / "data" / "overrides.json").exists()
    assert church.records.data_format() == 2

    first = church.records.read(FIRST)
    assert first["title"] == "I Am the Door"  # the reader's title, and the record says what it replaced
    assert first["filled"]["title"] == {"by": "agent", "tool": "read-transcript", "at": first["filled"]["title"]["at"],
                                        "model": "gemini-4-hydrogen", "was": "The Door"}
    assert first["speaker"] == "Jane Doe"
    assert first["passage"] == "John 10:1-10" and first["filled"]["passage"]["was"] == "John 10"  # narrowed from the transcript
    assert first["description"] == "From the feed." and first["summary"] == "Jesus is the door."
    assert first["topics"] == ["Grace"]
    assert first["sections"] == [{"topic": "Prayer", "start": 60, "end": 300, "note": ""}]  # the empty one is dropped
    assert first["picture"] == {"url": "https://example.org/art.jpg"}
    assert first["places"] == {
        "podcast": {"id": f"guid-{FIRST}", "url": f"https://example.org/{FIRST}", "audio": f"https://example.org/{FIRST}.mp3",
                    "bytes": 1234, "at": "2026-03-01T17:30:00+00:00"},
        "youtube": {"id": "abc12345678", "url": "https://youtu.be/abc12345678"},
        "facebook": {"url": "https://www.facebook.com/x/videos/1"},
    }
    assert first["filled"]["places.podcast"]["tool"] == "import-podcast" and first["filled"]["places.youtube"]["by"] == "agent"
    assert first["recording"] == {"file": "2026-03-01_The-Door.mp4", "original": "2026-03-01_The-Door.mp4", "kind": "video"}
    assert first["transcript"] == {"file": f"transcripts/{FIRST}.json", "model": "large-v3-turbo", "duration": 1800.0}
    assert first["campus"] == "North"  # a key the kit does not know is carried over
    assert not any(key in first for key in ("guid", "audio_url", "link", "image", "youtube_id", "published_to", "source_file"))
    assert set(first["flow"]["steps"]) == {"import", "fetch", "transcribe", "read", "publish"}
    assert church.flows.finished(flow, first)
    assert first["flow"]["finished"]  # so a step added to the flow later does not reach back to it

    second = church.records.read(SECOND)
    assert second["title"] == "Good Shepherd (corrected)"  # a person's word beats the reader's title
    assert "title" not in second["filled"] and church.records.filled_by(second, "title") == "person"
    assert second["speaker"] == "John Smith" and second["note"] == "The first minute is missing."
    assert "bounds" not in second  # finding the sermon in a whole service was off

    third = church.records.read(THIRD)
    assert third["hidden"] is True and "summary" not in third and "transcript" not in third
    assert set(third["flow"]["steps"]) == {"import"}
    assert {step: where["state"] for step, where in church.flows.state(flow, third).items()}["fetch"] == "ready"

    # Transcripts have one sentence on a line, and hold what they held.
    written = (home / "data" / "transcripts" / f"{FIRST}.json").read_text(encoding="utf-8")
    assert '  [0.0, 2.5, "Good morning."],\n' in written
    assert json.loads(written)["segments"] == [[0.0, 2.5, "Good morning."], [3.0, 5.0, "Turn to John 10."]]

    report = church.check.check()
    assert report.errors == []
    assert [w for w in report.warnings if "campus" not in w and "to be confirmed" not in w] == []


def test_a_second_run_does_nothing(old, capsys):
    assert old.kit("migrate", capsys=capsys)[0] == 0
    church = reload(old)
    before = {p: p.read_bytes() for p in church.home.rglob("*") if p.is_file()}
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 0 and "Nothing to move: this church is already in the new layout." in said
    assert {p: p.read_bytes() for p in church.home.rglob("*") if p.is_file()} == before


def test_a_run_that_stopped_after_the_settings_is_finished_by_the_next(old, capsys):
    """church.toml is rewritten last, so this is the other way round: the settings files are
    there from a first try, and the data is still to be moved."""
    old.write("config/import-podcast.toml", 'feed = "https://example.org/other.xml"\n')
    code, said = old.kit("migrate", capsys=capsys)
    assert code == 0 and "leave config/import-podcast.toml as it is (it already exists)" in said
    assert (old.home / "config" / "import-podcast.toml").read_text(encoding="utf-8") == 'feed = "https://example.org/other.xml"\n'
    assert reload(old).records.read(FIRST)["title"] == "I Am the Door"


def test_the_settings_file_the_kit_comes_with_is_known_as_its_example(church):
    """The migration replaces that file with the church's own settings, and no other."""
    from kit import KIT, migrate

    assert migrate.is_example("sermon-index", KIT / "config" / "sermon-index.toml")
    church.write("config/sermon-index.toml", 'title = "Grace Chapel Sermons"\nurl = "https://sermons.example.org"\n')
    assert not migrate.is_example("sermon-index", church.home / "config" / "sermon-index.toml")
    assert not migrate.is_example("import-podcast", church.home / "config" / "sermon-index.toml")


def test_a_youtube_church_is_moved(old, capsys):
    church = old
    church.write("church.toml", OLD_CHURCH.replace('type = "rss"', 'type = "youtube"\nplaylist = "https://www.youtube.com/playlist?list=PLabc123"')
                 .replace('listen_label = "Spotify"\nlisten_url = "https://open.spotify.com/show/abc"\n', "")
                 + "\n[features]\nsermon_only = true\n\n[inference]\nprovider = \"agent\"\n")
    for sermon_id in (FIRST, THIRD):
        (church.home / "data" / "sermons" / f"{sermon_id}.json").unlink()
    (church.home / "data" / "overrides.json").write_text(json.dumps({SECOND: {"sermon": {"start": 30, "end": 1000}}}), encoding="utf-8")
    record = old_record(SECOND, guid="abc12345678", audio_url="", audio_bytes=0, link="https://www.youtube.com/watch?v=abc12345678")
    church.write(f"data/sermons/{SECOND}.json", json.dumps(record))
    assert church.kit("migrate", capsys=capsys)[0] == 0
    church = reload(church)
    config = lambda tool: tomllib.loads((church.home / "config" / f"{tool}.toml").read_text(encoding="utf-8"))  # noqa: E731
    assert config("import-youtube") == {"playlist": "https://www.youtube.com/playlist?list=PLabc123", "speaker": "John Smith"}
    assert config("sermon-index")["listen_label"] == "YouTube"
    assert config("sermon-index")["listen_url"] == "https://www.youtube.com/playlist?list=PLabc123"
    assert config("read-transcript") == {"preacher": "as Pastor John", "whole_service": True}
    moved = church.records.read(SECOND)
    assert moved["places"] == {"youtube": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678", "at": "2026-03-08T17:30:00+00:00"}}
    assert moved["bounds"] == {"start": 30, "end": 1000} and church.records.filled_by(moved, "bounds") == "person"
    assert moved["title"] == "A Title The Reader Wrote"
    assert church.flows.get("website").steps["import"].tool == "import-youtube"
    assert church.check.check().errors == []

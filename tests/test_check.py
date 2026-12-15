"""kit check: what would break the website, lose a sermon or stop a flow is an error;
anything odd but harmless is a warning. And nothing private in a folder anyone can read."""

import json

import pytest

from conftest import SEGMENTS

ID = "2026-03-08-the-good-shepherd"
RECORD = {
    "id": ID,
    "title": "The Good Shepherd",
    "date": "2026-03-08",
    "speaker": "John Smith",
    "passage": "John 10:1-18",
    "summary": "A sermon.",
    "topics": ["Grace"],
    "sections": [{"topic": "Prayer", "start": 70, "end": 140, "note": ""}],
    "duration": 204,
    "published": "2026-03-08T17:30:00+00:00",
    "places": {"podcast": {"id": "abc", "url": "https://example.org/a", "audio": "https://example.org/a.mp3"}},
    "transcript": {"file": f"transcripts/{ID}.json", "model": "test", "duration": 204.0},
    "filled": {"title": {"by": "tool", "tool": "import-podcast", "at": "2026-03-08T18:00:00+00:00"},
               "places.podcast": {"by": "tool", "tool": "import-podcast", "at": "2026-03-08T18:00:00+00:00"},
               "summary": {"by": "agent", "tool": "read-transcript", "at": "2026-03-08T18:00:00+00:00"}},
}
TRANSCRIPT = {"model": "test", "duration": 204.0, "segments": SEGMENTS}


def put(church, where: str, value) -> None:
    church.write(where, value if isinstance(value, str) else json.dumps(value))


def add(church, record=RECORD, transcript=TRANSCRIPT, name: str = "") -> None:
    name = name or record["id"]
    put(church, f"data/sermons/{name}.json", record)
    if transcript is not None:
        put(church, f"data/transcripts/{name}.json", transcript)


def test_good_data_passes(church, capsys):
    add(church)
    report = church.check.check()
    assert report.errors == [] and report.warnings == []
    code, said = church.kit("check", capsys=capsys)
    assert code == 0 and "checked 1 sermons (1 on the website), 1 transcripts" in said and "0 errors, 0 warnings" in said


def test_an_empty_church_passes(church):
    report = church.check.check()
    assert report.errors == [] and report.warnings == []


@pytest.mark.parametrize(
    "change, message",
    [
        ({"id": "other"}, "but the file is named"),
        ({"date": "March 8"}, "'March 8' is not a date"),
        ({"published": "soon"}, "'soon' is not a date-time"),
        ({"title": " "}, "title: is empty"),
        ({"summary": ""}, "summary: is empty"),
        ({"duration": "204"}, "duration: '204' should be a number"),
        ({"places": {"youtube": {"url": "youtu.be/x"}}}, "'youtu.be/x' is not an https address"),
        ({"bounds": {"start": 500, "end": 100}}, "'start' must come before 'end'"),
        ({"sections": [{"topic": "Grace", "start": 300, "end": 60}]}, "sections[0]: 'start' must come before 'end'"),
        ({"transcript": "yes"}, "'transcript' should point to its file"),
        ({"transcript": {"file": "transcripts/nowhere.json"}}, "which is not in data/"),
        ({"picture": {"file": "pictures/none.jpg"}}, "'picture' points to pictures/none.jpg, which is not in data/"),
        ({"picture": {"url": "http://example.org/p.jpg"}}, "'picture' should hold either"),
        ({"recording": {"file": "a.mp3"}}, "'recording' should hold the file's name"),
        ({"hidden": "yes"}, "'hidden' should be true or false"),
        ({"flow": "weekly"}, "'flow' should hold the flow's name"),
        ({"filled": {"title": {"by": "robot"}}}, "should say who filled it"),
    ],
)
def test_a_broken_record_is_an_error(church, capsys, change, message):
    add(church, {**RECORD, **change}, name=ID)
    errors = church.check.check().errors
    assert any(message in line for line in errors), errors
    assert all(line.startswith(f"data/sermons/{ID}.json: ") for line in errors)
    assert church.kit("check", capsys=capsys)[0] == 1


@pytest.mark.parametrize(
    "change, message",
    [
        ({"passage": "the whole Bible"}, "is not read as a Scripture reference"),
        ({"topics": ["Unlisted"]}, "topic 'Unlisted' is not in data/topics.json"),
        ({"sections": [{"topic": "Unlisted", "start": 70, "end": 140, "note": ""}]}, "section topic 'Unlisted' is not in data/topics.json"),
        ({"flow": {"name": "gone", "steps": {}}}, "is on the flow 'gone', which is not in flows/"),
        ({"filled": {"shoe": {"by": "person"}}}, "'filled' names 'shoe'"),
        ({"colour": "red"}, "has a key 'colour' that the kit does not know"),
        ({"id": "sermon-one"}, "'id' does not start with the sermon's date"),
    ],
)
def test_a_harmless_oddity_is_a_warning(church, change, message):
    record = {**RECORD, **change}
    add(church, {**record, "transcript": {**RECORD["transcript"], "file": f"transcripts/{record['id']}.json"}})
    report = church.check.check()
    assert any(message in line for line in report.warnings), report.warnings
    assert [e for e in report.errors if "should look like" not in e] == []


def test_a_record_from_the_earlier_format_is_named(church, capsys):
    church.records.MARKER.unlink()
    put(church, f"data/sermons/{ID}.json", {"id": ID, "guid": "abc", "title": "T", "date": "2026-03-08", "audio_url": "https://example.org/a.mp3"})
    report = church.check.check()
    assert report.errors == ["data: is in the earlier data format. Run `uv run kit migrate`."]
    church.records.mark_format()
    assert any("is in the earlier data format (it has 'guid')" in e for e in church.check.check().errors)
    put(church, "data/kit.json", {"format": 3})
    assert any("says format 3; this version of the kit reads format 2" in e for e in church.check.check().errors)


def test_summaries_left_from_the_earlier_format_stop_the_check(church):
    add(church)
    put(church, f"data/summaries/{ID}.json", {"model": "m", "summary": "A sermon."})
    assert church.check.check().errors == ["data: is in the earlier data format. Run `uv run kit migrate`."]


def test_one_sermon_recorded_twice_is_an_error(church):
    second = "2026-03-08-the-good-shepherd-2"
    add(church, {**RECORD, "recording": {"file": "a.mp4", "original": "a.mp4", "kind": "video"}})
    add(church, {**RECORD, "id": second, "recording": {"file": "b.mp4", "original": "a.mp4", "kind": "video"},
                 "places": {"youtube": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678"}},
                 "transcript": {**RECORD["transcript"], "file": f"transcripts/{second}.json"}})
    errors = church.check.check().errors
    assert errors == [f"data/sermons/{ID}.json: has the same original recording as {second}.json, so one sermon is recorded twice."]
    add(church, {**RECORD, "id": second, "transcript": {**RECORD["transcript"], "file": f"transcripts/{second}.json"}})
    assert church.check.check().errors == [f"data/sermons/{ID}.json: has the same id in place podcast as {second}.json, so one sermon is recorded twice."]


def test_unreadable_json_is_an_error(church):
    put(church, "data/sermons/2026-03-08-x.json", "{")
    put(church, "data/sermons/2026-03-15-y.json", "[]")
    errors = "\n".join(church.check.check().errors)
    assert "2026-03-08-x.json: cannot be read as JSON" in errors and "2026-03-15-y.json: should hold an object" in errors


@pytest.mark.parametrize(
    "transcript, message",
    [
        ({"duration": 10, "segments": [[0, 1, "Hi."]]}, "missing 'model'"),
        ({"model": "m", "segments": [[0, 1, "Hi."]]}, "missing 'duration'"),
        ({"model": "m", "duration": 10, "segments": []}, "and not empty"),
        ({"model": "m", "duration": 10, "segments": [[0, "1", "Hi."]]}, "segment 0 should be [start seconds, end seconds, text]"),
        ({"model": "m", "duration": 10, "segments": [[5, 2, "Backwards."]]}, "segment 0 ends before it starts"),
    ],
)
def test_a_broken_transcript_is_an_error(church, transcript, message):
    add(church, transcript=transcript)
    assert any(message in line for line in church.check.check().errors)


def test_files_nothing_points_to_are_warnings(church):
    add(church)
    put(church, "data/transcripts/2020-01-01-gone.json", {"model": "m", "duration": 3, "segments": [[2, 3, "Hi."], [0, 1, "Out of order."]]})
    (church.home / "data" / "pictures").mkdir()
    (church.home / "data" / "pictures" / "2020-01-01-gone.jpg").write_bytes(b"\xff\xd8" + b"0" * 100)
    report = church.check.check()
    warnings = "\n".join(report.warnings)
    assert report.errors == []
    assert "transcripts/2020-01-01-gone.json: no sermon's record points to it" in warnings
    assert "segment 1 starts before the one before it" in warnings
    assert "pictures/2020-01-01-gone.jpg: no sermon's record points to it" in warnings


def test_a_picture_too_large_to_keep_is_an_error(church):
    (church.home / "data" / "pictures").mkdir()
    (church.home / "data" / "pictures" / f"{ID}.jpg").write_bytes(b"\xff\xd8" + b"0" * 450_000)
    add(church, {**RECORD, "picture": {"file": f"pictures/{ID}.jpg"}})
    assert any("is larger than 400 KB" in line for line in church.check.check().errors)


def test_the_topic_list_is_checked(church):
    put(church, "data/topics.json", [{"group": "Knowing God", "topics": [{"name": "Grace"}, {"name": "Grace"}, {"about": "No name."}]}, "odd"])
    errors = "\n".join(church.check.check().errors)
    assert "topic 'Grace' is listed twice" in errors and "has no 'name'" in errors and 'each entry should be {"group": name' in errors
    (church.home / "data" / "topics.json").unlink()
    assert any("data/topics.json: not found" in line for line in church.check.check().errors)


def test_tool_settings_and_files_are_checked(church):
    put(church, "config/transcribe.toml", 'colour = "red"\n')
    put(church, "config/no-such-tool.toml", "a = 1\n")
    put(church, "config/notes.txt", "Remember the milk.\n")
    put(church, "resources/no-such-tool/logo.txt", "A logo.\n")
    report = church.check.check()
    errors, warnings = "\n".join(report.errors), "\n".join(report.warnings)
    assert "config/transcribe.toml: 'colour' is not a setting of transcribe" in errors
    assert "config/no-such-tool.toml: is named for 'no-such-tool', which is not a tool or a product" in errors
    assert "config/notes.txt: is not a settings file" in warnings
    assert "resources/no-such-tool: is named for 'no-such-tool', which is not a tool or a product" in warnings


def test_flows_are_checked(church, capsys):
    church.flow("good", 'title = "Good"\nexpects = ["transcript"]\n[steps.subtitles]\ntool = "make-subtitles"\n')
    report = church.check.check()
    assert report.errors == []
    assert any("flows/good.md" in line and "Run `uv run kit flows write`" in line for line in report.warnings)  # no page yet
    assert church.kit("flows", "write", capsys=capsys)[0] == 0
    assert church.check.check().warnings == []
    put(church, "flows/bad.toml", 'title = "Bad"\n[steps.a]\ntool = "no-such-tool"\n')
    assert any(line.startswith("flows/bad.toml: ") and "no-such-tool" in line for line in church.check.check().errors)


def test_a_broken_church_toml_stops_the_check_with_a_plain_message(church, capsys):
    church.write("church.toml", 'schema = 2\n[church]\nname = ""\n')
    church.settings.settings.cache_clear()
    code, said = church.kit("check", capsys=capsys)
    assert code == 1 and "church.toml" in said


# --- Nothing private in a folder anyone can read ----------------------------------------

PRIVATE_LINES = [
    "Gemini key AIza" + "x" * 35,
    "token ghp_" + "a1" * 20,
    "The sign-in code is 483920",
    "password: hunter2024",
    "API_KEY=abc123def456",
    "Codes arrive at pastor.john@firstchurch.org",
    "Call 256-555-0143 if it fails",
    "Call (256) 555-0143 if it fails",
    "Upload folder: https://drive.google.com/drive/folders/1gNAtExample",
    "The form is https://forms.gle/abc123",
]
PLAIN_LINES = [
    "Posted to YouTube: https://youtu.be/eGIWKk1LMQ0",
    "Publish run 49166781387 succeeded on 2026-12-13 at 20:09:24.",
    "The sign-in code is read from the church mailbox; it is never written here.",
    "The key is in .env as GEMINI_API_KEY. The token is stored by the connector.",
    "Co-Authored-By: An Agent <noreply@example.com>",
    "Transcribe took 1844 s for 378 segments (large-v3-turbo, int8).",
    "Spotify episode 621ZTYxLyQrl5zmdGTnqvx; guid 3da887a3-c8ad-47c1-bec1-22acfdfb8d4d.",
]


@pytest.mark.parametrize("line", PRIVATE_LINES)
def test_a_private_detail_in_the_agents_notes_is_an_error(church, line):
    church.write(f"agent/log/{ID}.md", f"# A run\n\n{line}\n")
    report = church.check.check()
    assert len(report.errors) == 1
    assert f"agent/log/{ID}.md: line 3" in report.errors[0]
    # The report says where and what kind, and never repeats the thing itself.
    assert line.split()[-1] not in report.errors[0]


@pytest.mark.parametrize("where", ["config/post-youtube.toml", "flows/weekly.toml", "resources/slide-designed/brief.md"])
def test_every_folder_a_church_writes_in_is_read(church, where):
    comment = "# " if where.endswith(".toml") else ""
    church.write(where, f"{comment}Codes arrive at pastor.john@firstchurch.org\n")
    assert any(line.startswith(f"{where}: line 1 has an email address") for line in church.check.check().errors)


def test_ordinary_notes_pass(church):
    church.write("agent/flow.md", "\n".join(PLAIN_LINES) + "\n")
    (church.home / "agent" / "tools").mkdir()
    (church.home / "agent" / "tools" / "slide.png").write_bytes(b"\x89PNG\xff\xfe\x00")  # not text: skipped
    assert church.check.check().errors == []

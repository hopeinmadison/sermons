"""check: data files that would break the site are errors; odd but harmless ones are warnings."""

import json

import pytest

from sermons import check, sync

RECORD = {
    "id": "2026-03-08-the-good-shepherd",
    "guid": "abc",
    "title": "The Good Shepherd",
    "date": "2026-03-08",
    "published": "2026-03-08T17:30:00+00:00",
    "speaker": "John Smith",
    "passage": "John 10:1-18",
    "summary": "",
    "duration": 1800,
    "audio_url": "https://example.org/a.mp3",
    "audio_bytes": 0,
    "link": "https://example.org/a",
    "image": "",
}
TOPICS = [{"group": "Knowing God", "topics": [{"name": "Grace", "about": "", "synonyms": []}]}]


@pytest.fixture
def site(tmp_path, monkeypatch):
    """An empty church folder that check, and sync, read and write."""
    data = tmp_path / "data"
    for name, value in (("ROOT", tmp_path), ("DATA", data), ("SERMON_DIR", data / "sermons"),
                        ("TRANSCRIPT_DIR", data / "transcripts"), ("SUMMARY_DIR", data / "summaries")):
        monkeypatch.setattr(check, name, value)
    monkeypatch.setattr(check, "settings", lambda: {})
    monkeypatch.setattr(sync, "SERMON_DIR", data / "sermons")
    monkeypatch.setattr(sync, "OVERRIDES", data / "overrides.json")
    monkeypatch.setattr(sync, "settings", lambda: {"source": {"speaker": ""}})
    put(data / "topics.json", TOPICS)
    return data


def put(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj), encoding="utf-8")


def add(data, record=RECORD, transcript=True, summary=True):
    put(data / "sermons" / f"{record['id']}.json", record)
    if transcript:
        put(data / "transcripts" / f"{record['id']}.json",
            {"model": "large-v3-turbo", "duration": 1800.0, "segments": [[0.0, 2.5, "Hello."], [3.0, 5.0, "Welcome."]]})
    if summary:
        put(data / "summaries" / f"{record['id']}.json",
            {"model": "m", "summary": "A sermon.", "topics": ["Grace"],
             "sections": [{"topic": "Grace", "start": 60, "end": 300, "note": ""}]})


def test_good_data_passes(site):
    add(site)
    report = check.check()
    assert report.errors == [] and report.warnings == []


def test_a_record_with_publisher_keys_passes(site):
    add(site, {**RECORD, "audio_url": "", "youtube_id": "gXysadB3TbI", "source_file": "2026-03-08_Good-Shepherd.mp4",
               "published_to": {"youtube": "https://www.youtube.com/watch?v=gXysadB3TbI", "spotify": ""}})
    assert check.check().errors == []


@pytest.mark.parametrize(
    "change, message",
    [
        ({"id": "other"}, "but the file is named"),
        ({"date": "March 8"}, "is not a date"),
        ({"published": "soon"}, "is not a time"),
        ({"title": " "}, "'title' is empty"),
        ({"duration": "1800"}, "'duration' has the wrong type"),
        ({"audio_url": ""}, "nothing to play"),
        ({"published_to": {"youtube": "youtu.be/x"}}, "not an https address"),
        ({"sermon": {"start": 500, "end": 100}}, "start before end"),
    ],
)
def test_a_broken_record_is_an_error(site, change, message):
    put(site / "sermons" / f"{RECORD['id']}.json", {**RECORD, **change})
    assert any(message in line for line in check.check().errors)


def test_a_missing_key_is_an_error(site):
    put(site / "sermons" / f"{RECORD['id']}.json", {k: v for k, v in RECORD.items() if k != "guid"})
    assert any("missing 'guid'" in line for line in check.check().errors)


def test_one_file_recorded_twice_is_an_error(site):
    add(site, {**RECORD, "source_file": "a.mp4"})
    add(site, {**RECORD, "id": "2026-03-08-the-good-shepherd-2", "guid": "def", "source_file": "a.mp4"})
    assert any("recorded twice" in line for line in check.check().errors)


def test_broken_transcript_and_summary_are_errors(site):
    add(site)
    put(site / "transcripts" / f"{RECORD['id']}.json", {"model": "m", "duration": 10, "segments": [[5, 2, "Backwards."]]})
    put(site / "summaries" / f"{RECORD['id']}.json", {"model": "m", "summary": "", "anchor": "nowhere"})
    errors = "\n".join(check.check().errors)
    assert "ends before it starts" in errors
    assert "'summary' is missing or empty" in errors
    assert "'anchor'" in errors


def test_unreadable_json_is_an_error(site):
    (site / "sermons").mkdir()
    (site / "sermons" / "2026-03-08-x.json").write_text("{", encoding="utf-8")
    assert any("cannot be read as JSON" in line for line in check.check().errors)


def test_harmless_oddities_are_warnings(site):
    add(site, {**RECORD, "passage": "the whole Bible"})
    put(site / "transcripts" / "2020-01-01-gone.json", {"model": "m", "duration": 1, "segments": [[0, 1, "Hi."]]})
    put(site / "summaries" / f"{RECORD['id']}.json", {"model": "m", "summary": "A sermon.", "topics": ["Unlisted"]})
    put(site / "overrides.json", {"2020-01-01-gone": {"hidden": True}})
    report = check.check()
    warnings = "\n".join(report.warnings)
    assert report.errors == []
    assert "not read as a Scripture reference" in warnings
    assert "has no sermon record" in warnings
    assert "'Unlisted' is not in data/topics.json" in warnings
    assert "is not a sermon in data/sermons/" in warnings


def test_sync_keeps_what_a_publishing_agent_added(site):
    places = {"youtube": "https://www.youtube.com/watch?v=x"}
    add(site, {**RECORD, "source_file": "a.mp4", "published_to": places}, transcript=False, summary=False)
    episode = {k: v for k, v in RECORD.items() if k != "id"} | {"title": "The Good Shepherd, Part 1"}
    assert sync.sync([episode]) == (0, 1)
    saved = json.loads((site / "sermons" / f"{RECORD['id']}.json").read_text(encoding="utf-8"))
    assert saved["title"] == "The Good Shepherd, Part 1"
    assert saved["source_file"] == "a.mp4" and saved["published_to"] == places


# --- agent/: nothing private in a folder anyone can read -------------------------------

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
def test_agent_folder_private_detail_is_an_error(site, line):
    log = site.parent / "agent" / "log" / "2026-03-08-the-good-shepherd.md"
    log.parent.mkdir(parents=True)
    log.write_text(f"# A run\n\n{line}\n", encoding="utf-8")
    report = check.check()
    assert len(report.errors) == 1
    assert "agent/log/2026-03-08-the-good-shepherd.md: line 3" in report.errors[0]
    # The report says where and what kind, and never repeats the thing itself.
    assert line.split()[-1] not in report.errors[0]


def test_agent_folder_ordinary_notes_pass(site):
    flow = site.parent / "agent" / "flow.md"
    flow.parent.mkdir(parents=True)
    flow.write_text("\n".join(PLAIN_LINES) + "\n", encoding="utf-8")
    (flow.parent / "tools").mkdir()
    (flow.parent / "tools" / "slide.png").write_bytes(b"\x89PNG\xff\xfe\x00")  # not text: skipped
    assert check.check().errors == []


def test_no_agent_folder_is_fine(site):
    assert check.check().errors == []

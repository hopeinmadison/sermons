"""Tools that begin sermons: a podcast feed, a YouTube playlist, a folder of old
recordings, and a file handed over. No network: feeds and video details are canned."""

from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from conftest import tool

TZ = "America/Chicago"
# 03:00 UTC on 16 November is still the evening of the 15th in Chicago.
LATE_SUNDAY = int(datetime(2026, 11, 16, 3, 0, tzinfo=timezone.utc).timestamp())

FEED = b"""<rss xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"><channel>
  <item><guid>abc-123</guid><title> The Good Shepherd </title>
    <pubDate>Mon, 16 Nov 2026 03:00:00 GMT</pubDate>
    <description>&lt;p&gt;John Smith - John 10:1-18&lt;/p&gt;&lt;p&gt;In this sermon on John 10, we see that Jesus knows his sheep and that his sheep know his voice.&lt;/p&gt;</description>
    <link>http://example.org/episodes/1</link>
    <itunes:duration>28:29</itunes:duration>
    <itunes:image href="https://example.org/art.jpg"/>
    <enclosure url="http://example.org/a.mp3" length="12345"/></item>
  <item><guid>no-audio</guid><title>A post with no recording</title>
    <pubDate>Mon, 16 Nov 2026 03:00:00 GMT</pubDate></item>
</channel></rss>"""


def test_a_podcast_episode_becomes_pieces():
    (found,) = tool("import-podcast").parse_feed(FEED, TZ)  # the item with no recording is left out
    assert found["match"] == {"place": "podcast", "id": "abc-123"}
    pieces = found["pieces"]
    assert pieces["title"] == "The Good Shepherd"
    assert pieces["date"] == "2026-11-15"  # the church's day, not the UTC one
    assert (pieces["speaker"], pieces["passage"], pieces["description"]) == ("John Smith", "John 10:1-18", "In this sermon on John 10, we see that Jesus knows his sheep and that his sheep know his voice.")
    assert pieces["duration"] == 28 * 60 + 29
    assert pieces["picture"] == {"url": "https://example.org/art.jpg"}
    assert pieces["places"] == {"podcast": {
        "id": "abc-123", "audio": "https://example.org/a.mp3", "at": "2026-11-16T03:00:00+00:00",
        "url": "https://example.org/episodes/1", "bytes": 12345,
    }}  # http addresses are made https: an https page cannot play plain http


def test_a_podcast_import_begins_records_and_a_second_run_changes_nothing(church, capsys, monkeypatch):
    church.write("config/import-podcast.toml", 'feed = "https://example.org/feed.xml"\n')
    flow = church.flow("website", 'title = "Website"\n[steps.import]\ntool = "import-podcast"\n')
    monkeypatch.setattr(church.tool("import-podcast"), "fetch_feed", lambda url: FEED)
    code, said = church.kit("go", "--flow", "website", "--start", capsys=capsys)
    assert code == 0 and "1 new, 0 updated" in said
    (record,) = church.records.every()
    assert record["id"] == "2026-11-15-the-good-shepherd"
    assert record["filled"]["title"] == {"by": "tool", "tool": "import-podcast", "at": record["filled"]["title"]["at"]}
    assert church.records.is_public(record)  # a title, a date and somewhere to play
    before = church.records.path_for(record["id"]).read_text(encoding="utf-8")
    code, said = church.kit("go", "--flow", "website", "--start", capsys=capsys)
    assert "0 new, 0 updated" in said
    assert church.records.path_for(record["id"]).read_text(encoding="utf-8") == before


def test_an_import_refreshes_its_own_pieces_and_leaves_a_persons(church, capsys, monkeypatch):
    church.write("config/import-podcast.toml", 'feed = "https://example.org/feed.xml"\n')
    church.flow("website", 'title = "Website"\n[steps.import]\ntool = "import-podcast"\n')
    monkeypatch.setattr(church.tool("import-podcast"), "fetch_feed", lambda url: FEED)
    church.kit("go", "--flow", "website", "--start", capsys=capsys)
    church.kit("set", "2026-11-15", "speaker", "Jonathan Smith", capsys=capsys)
    changed = FEED.replace(b" The Good Shepherd ", b"The Good Shepherd, Part 1").replace(b"28:29", b"30:00")
    monkeypatch.setattr(church.tool("import-podcast"), "fetch_feed", lambda url: changed)
    code, said = church.kit("go", "--flow", "website", "--start", capsys=capsys)
    assert "0 new, 1 updated" in said
    (record,) = church.records.every()
    assert record["id"] == "2026-11-15-the-good-shepherd"  # its address on the website does not move
    assert record["title"] == "The Good Shepherd, Part 1" and record["duration"] == 1800
    assert record["speaker"] == "Jonathan Smith"  # a person's word stands


def test_a_podcast_import_leaves_out_what_was_posted_before_since(church, capsys, monkeypatch):
    older = FEED.replace(b"</channel>", b"""<item><guid>old-1</guid><title>An Older Sermon</title>
    <pubDate>Mon, 02 Nov 2026 03:00:00 GMT</pubDate>
    <enclosure url="https://example.org/old.mp3" length="1"/></item></channel>""")
    church.write("config/import-podcast.toml", 'feed = "https://example.org/feed.xml"\nsince = "2026-11-10"\n')
    church.flow("website", 'title = "Website"\n[steps.import]\ntool = "import-podcast"\n')
    monkeypatch.setattr(church.tool("import-podcast"), "fetch_feed", lambda url: older)
    code, said = church.kit("go", "--flow", "website", "--start", capsys=capsys)
    assert "1 new, 0 updated" in said and "1 left out: posted before 2026-11-10" in said
    assert [r["id"] for r in church.records.every()] == ["2026-11-15-the-good-shepherd"]
    # A sermon that already has a record is still refreshed, however old it is.
    church.write("config/import-podcast.toml", 'feed = "https://example.org/feed.xml"\nsince = "2026-12-01"\n')
    church.tools.config.cache_clear()  # the settings file changed under a running church
    changed = older.replace(b"28:29", b"30:00")
    monkeypatch.setattr(church.tool("import-podcast"), "fetch_feed", lambda url: changed)
    code, said = church.kit("go", "--flow", "website", "--start", capsys=capsys)
    assert "0 new, 1 updated" in said and len(church.records.every()) == 1


def test_a_since_that_is_not_a_day_is_refused(church, capsys, monkeypatch):
    church.write("config/import-podcast.toml", 'feed = "https://example.org/feed.xml"\nsince = "last month"\n')
    church.flow("website", 'title = "Website"\n[steps.import]\ntool = "import-podcast"\n')
    monkeypatch.setattr(church.tool("import-podcast"), "fetch_feed", lambda url: FEED)
    code, said = church.kit("start", "website", capsys=capsys)
    assert code != 0 and "'since' is 'last month'. Write a day like 2026-12-01" in said
    assert church.records.every() == []


# --- YouTube ---------------------------------------------------------------------------


def info(video_id="PyBpWQ2Qz8I", **extra):
    return {
        "id": video_id,
        "title": "How to Defend Yourself Against Spiritual Attacks (Ephesians 6) ",
        "description": "Are you experiencing spiritual attacks and wondering how to defend yourself? "
        "The Bible gives us a step-by-step guide to spiritual warfare in Ephesians 6.\n\nCHAPTERS:\n00:00 Intro",
        "availability": "public",
        "live_status": "not_live",
        "duration": 1709,
        "timestamp": LATE_SUNDAY,
        "release_timestamp": None,
        "upload_date": "20261116",
        **extra,
    }


def test_a_video_becomes_pieces():
    yt = tool("import-youtube")
    found = yt.found(info(), TZ)
    pieces = found["pieces"]
    assert found["match"] == {"place": "youtube", "id": "PyBpWQ2Qz8I"}
    assert pieces["title"] == "How to Defend Yourself Against Spiritual Attacks (Ephesians 6)"
    assert pieces["date"] == "2026-11-15" and pieces["published"] == "2026-11-16T03:00:00+00:00"
    assert pieces["passage"] == "Ephesians 6" and pieces["speaker"] == "" and pieces["duration"] == 1709
    assert "description" not in pieces  # a video's description is not the church's words about the sermon
    assert pieces["picture"] == {"url": "https://i.ytimg.com/vi/PyBpWQ2Qz8I/hqdefault.jpg"}
    assert pieces["places"] == {"youtube": {"id": "PyBpWQ2Qz8I", "url": "https://www.youtube.com/watch?v=PyBpWQ2Qz8I",
                                            "at": "2026-11-16T03:00:00+00:00"}}


def test_a_videos_date_and_details():
    yt = tool("import-youtube")
    later = LATE_SUNDAY + 2 * 86400
    assert yt.found(info(release_timestamp=later), TZ)["pieces"]["date"] == "2026-11-17"  # a stream's start time wins
    only_a_day = yt.found(info(timestamp=None), TZ)["pieces"]
    assert (only_a_day["date"], only_a_day["published"]) == ("2026-11-16", "2026-11-16T06:00:00+00:00")
    assert yt.found(info(), TZ, speaker="Sam Lee")["pieces"]["speaker"] == "Sam Lee"
    described = yt.found(info(title="Free Indeed", description="John Smith - John 8:31-36\nA sermon on freedom."), TZ, speaker="Sam Lee")
    assert (described["pieces"]["speaker"], described["pieces"]["passage"]) == ("John Smith", "John 8:31-36")
    # A passage in the title wins over one in the description.
    assert yt.found(info(description="John Smith - John 8:31-36"), TZ)["pieces"]["passage"] == "Ephesians 6"
    assert yt.found(info(), TZ, place="stream")["pieces"]["places"].keys() == {"stream"}


@pytest.mark.parametrize(
    "entry, reason",
    [
        ({"title": None}, "unavailable"),
        ({"title": "[Private video]"}, "unavailable"),
        ({"title": "[Deleted video]"}, "unavailable"),
        ({"title": "x", "availability": "private"}, "private"),
        ({"title": "x", "availability": "subscriber_only"}, "members-only"),
        ({"title": "x", "live_status": "is_upcoming"}, "upcoming"),
        ({"title": "x", "live_status": "is_live"}, "live"),
        ({"title": "x", "live_status": "post_live"}, "live"),
        ({"title": "x", "availability": None, "live_status": None}, ""),
        ({"title": "x", "availability": "public", "live_status": "was_live"}, ""),
    ],
)
def test_skip_reason(entry, reason):
    assert tool("import-youtube").skip_reason(entry) == reason


@pytest.mark.parametrize(
    "message, reason",
    [
        ("ERROR: [youtube] abc: Sign in to confirm you’re not a bot.", "blocked"),
        ("ERROR: [youtube] abc: Video unavailable. This content isn't available, try again later.", "blocked"),
        ("ERROR: [youtube] abc: Join this channel to get access to members-only content", "members-only"),
        ("ERROR: [youtube] abc: Private video. Sign in if you've been granted access", "private"),
        ("ERROR: [youtube] abc: This live event will begin in 3 hours.", "upcoming"),
        ("ERROR: [youtube] abc: Video unavailable. This video has been removed by the uploader", "unavailable"),
        ("ERROR: something else", "error"),
    ],
)
def test_error_reason(message, reason):
    assert tool("import-youtube").error_reason(message) == reason


@pytest.mark.parametrize(
    "value, expected",
    [
        ("PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13", "PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13"),
        ("https://www.youtube.com/playlist?list=PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13", "PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13"),
        ("youtube.com/playlist?list=PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13", "PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13"),
        ("https://www.youtube.com/@church", ""),
        ("not a playlist", ""),
        ("", ""),
    ],
)
def test_playlist_id(value, expected):
    assert tool("import-youtube").playlist_id(value) == expected


def playlist(church, monkeypatch, entries, details):
    """The church's playlist flow, with yt-dlp replaced by canned answers. Returns the ids asked about."""
    yt_dlp = pytest.importorskip("yt_dlp")
    church.write("config/import-youtube.toml", 'playlist = "PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13"\npause = 0\n')
    church.flow("website", 'title = "Website"\n[steps.import]\ntool = "import-youtube"\n')
    yt, asked = church.tool("import-youtube"), []

    def one(video_id):
        asked.append(video_id)
        answer = details[video_id]
        if isinstance(answer, str):
            raise yt_dlp.utils.DownloadError(answer)
        return answer

    monkeypatch.setattr(yt, "listing", lambda playlist: entries)
    monkeypatch.setattr(yt, "details", one)
    return asked


def test_a_playlist_import_skips_and_only_looks_up_new_videos(church, capsys, monkeypatch):
    entries = [
        {"id": "known000001", "title": "Old sermon"},
        {"id": "gone0000001", "title": None},
        {"id": "new00000001", "title": "New sermon"},
        {"id": "members0001", "title": "Members"},
        {"id": "upcoming001", "title": "Next week", "live_status": "is_upcoming"},
        {"id": "new00000002", "title": "Another"},
    ]
    details = {
        "new00000001": info("new00000001"),
        "members0001": "ERROR: [youtube] members0001: Join this channel to get access to members-only content",
        "new00000002": info("new00000002", live_status="is_live"),
    }
    church.sermon("2026-01-04-old-sermon", title="Old sermon", date="2026-01-04",
                  places={"youtube": {"id": "known000001", "url": "https://www.youtube.com/watch?v=known000001"}})
    asked = playlist(church, monkeypatch, entries, details)
    code, said = church.kit("start", "website", capsys=capsys)
    assert asked == ["new00000001", "members0001", "new00000002"]  # the known video cost no request
    assert "6 in the playlist: 1 known, 1 new, 4 skipped" in said
    for reason in ("unavailable", "members-only", "upcoming", "live"):
        assert reason in said
    assert {r["id"] for r in church.records.every()} == {"2026-01-04-old-sermon", "2026-11-15-how-to-defend-yourself-against-spiritual-attacks-ephesians-6"}


def test_a_playlist_import_stops_when_youtube_refuses(church, capsys, monkeypatch):
    entries = [{"id": f"new0000000{n}", "title": "x"} for n in range(3)]
    details = {
        "new00000000": info("new00000000"),
        "new00000001": "ERROR: [youtube] new00000001: Sign in to confirm you're not a bot",
        "new00000002": info("new00000002"),
    }
    asked = playlist(church, monkeypatch, entries, details)
    code, said = church.kit("start", "website", capsys=capsys)
    assert asked == ["new00000000", "new00000001"]  # no more requests once refused
    assert "stopped" in said and "2 new videos are left for the next run" in said
    assert len(church.records.every()) == 1


def test_a_playlist_import_with_a_limit(church, capsys, monkeypatch):
    entries = [{"id": f"new0000000{n}", "title": "x"} for n in range(4)]
    details = {f"new0000000{n}": info(f"new0000000{n}", title=f"Sermon {n}") for n in range(4)}
    asked = playlist(church, monkeypatch, entries, details)
    code, said = church.kit("start", "website", "--limit", "2", capsys=capsys)
    assert asked == ["new00000000", "new00000001"] and "2 left for later (limit)" in said
    assert len(church.records.every()) == 2


def test_a_playlist_import_asks_once_about_a_video_from_before_since(church, capsys, monkeypatch):
    entries = [{"id": "old00000001", "title": "x"}, {"id": "new00000001", "title": "x"}]
    early = int(datetime(2026, 6, 7, 16, 0, tzinfo=timezone.utc).timestamp())
    details = {"old00000001": info("old00000001", title="An Older Sermon", release_timestamp=early),
               "new00000001": info("new00000001")}
    asked = playlist(church, monkeypatch, entries, details)
    church.write("config/import-youtube.toml", 'playlist = "PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13"\npause = 0\nsince = "2026-11-01"\n')
    code, said = church.kit("start", "website", capsys=capsys)
    assert asked == ["old00000001", "new00000001"]
    assert "1 new, 1 skipped (1 posted before 2026-11-01)" in said
    assert len(church.records.every()) == 1
    asked.clear()
    code, said = church.kit("start", "website", capsys=capsys)
    assert asked == []  # the old one is remembered, the new one has its record
    assert "1 known, 0 new, 1 skipped (1 posted before 2026-11-01)" in said


# --- A folder of old recordings, and a file handed over -------------------------------------


@pytest.mark.parametrize(
    "stem, pattern, date_format, expected",
    [
        ("2019-04-21 - He Is Risen", "{date} - {title}", "%Y-%m-%d", ("2019-04-21", "He Is Risen", "", "")),
        ("2019-04-21 - He Is Risen - John Smith", "{date} - {title} - {speaker}", "%Y-%m-%d", ("2019-04-21", "He Is Risen", "John Smith", "")),
        ("04-21-19 He Is Risen (Luke 24)", "{date} {title}", "%m-%d-%y", ("2019-04-21", "He Is Risen (Luke 24)", "", "Luke 24")),
        ("He_Is_Risen_2019-04-21", "{date} - {title}", "%Y-%m-%d", ("2019-04-21", "He Is Risen", "", "")),  # does not fit, but holds a date
        ("John Smith - Luke 24.1-12 - 2019.04.21", "{speaker} - {passage} - {date}", "%Y.%m.%d", ("2019-04-21", "", "John Smith", "Luke 24:1-12")),
        # The hyphen inside a word or a range is not the " - " between two parts of the name.
        ("2019-04-21 - Spirit-Filled Living - John Smith", "{date} - {title} - {speaker}", "%Y-%m-%d", ("2019-04-21", "Spirit-Filled Living", "John Smith", "")),
        ("2019-04-21_-_Spirit-Filled_Living_-_John_Smith", "{date} - {title} - {speaker}", "%Y-%m-%d", ("2019-04-21", "Spirit-Filled Living", "John Smith", "")),
        ("2019-04-21-He Is Risen-John Smith", "{date} - {title} - {speaker}", "%Y-%m-%d", ("2019-04-21", "He Is Risen", "John Smith", "")),  # written with no spaces
        # A file's name cannot hold a colon; an underscore or a full stop stands in for it.
        ("2019-04-21 - Romans 8_28-30", "{date} - {title}", "%Y-%m-%d", ("2019-04-21", "Romans 8:28-30", "", "Romans 8:28-30")),
        ("2019-04-21 - Luke_24_1-12 - John Smith", "{date} - {passage} - {speaker}", "%Y-%m-%d", ("2019-04-21", "", "John Smith", "Luke 24:1-12")),
        ("2019-04-21 - Part 2_3 of Hope", "{date} - {title}", "%Y-%m-%d", ("2019-04-21", "Part 2 3 of Hope", "", "")),  # not a chapter and verse
    ],
)
def test_reading_a_recordings_name(stem, pattern, date_format, expected):
    archive = tool("import-archive")
    got = archive.read_name(stem, archive.pattern_regex(pattern, date_format), date_format)
    assert (got["date"], got["title"], got["speaker"], got["passage"]) == expected


def test_a_name_with_no_date_is_left_alone():
    archive = tool("import-archive")
    assert archive.read_name("Easter sermon final FINAL", archive.pattern_regex("{date} - {title}"), "%Y-%m-%d") is None
    assert archive.read_name("2019-13-45 - Not a day", archive.pattern_regex("{date} - {title}"), "%Y-%m-%d") is None


def test_an_unknown_word_in_the_name_pattern_is_refused():
    with pytest.raises(SystemExit, match="knows {date}, {title}, {speaker} and {passage}"):
        tool("import-archive").pattern_regex("{date} - {series}")


@pytest.mark.parametrize("name, day", [
    ("2026-03-08 Sunday.mp4", "2026-03-08"), ("service_20260308.mov", "2026-03-08"), ("2026.03.08.wav", "2026-03-08"),
    ("Sunday morning.mp3", ""), ("IMG_20261345.mp4", ""), ("take 12345678.mp3", ""),
])
def test_a_date_in_a_handed_over_files_name(name, day):
    assert tool("take-in").date_in(name) == day

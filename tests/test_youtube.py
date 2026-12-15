"""The YouTube source, with canned yt-dlp info dicts (no network)."""

from datetime import datetime, timezone

import pytest

from sermons.sources import rss, youtube
from sermons.sources.youtube import YouTubeSource, error_reason, playlist_id, record, skip_reason

TZ = "America/Chicago"
# 03:00 UTC on 16 November is still the evening of the 15th in Chicago.
LATE_SUNDAY = int(datetime(2026, 11, 16, 3, 0, tzinfo=timezone.utc).timestamp())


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


def test_record_keys_match_rss_plus_youtube_id():
    feed = b"""<rss><channel><item><guid>g</guid><title>T</title>
      <pubDate>Sun, 15 Nov 2026 15:00:00 GMT</pubDate><description>x</description>
      <enclosure url="https://example.org/a.mp3" length="1"/></item></channel></rss>"""
    rss_keys = list(rss.parse_feed(feed, TZ)[0])
    assert list(record(info(), TZ)) == rss_keys + ["youtube_id"]


def test_record_mapping():
    r = record(info(), TZ)
    assert r["guid"] == r["youtube_id"] == "PyBpWQ2Qz8I"
    assert r["title"] == "How to Defend Yourself Against Spiritual Attacks (Ephesians 6)"
    assert r["date"] == "2026-11-15"  # the church's day, not the UTC one
    assert r["published"] == "2026-11-16T03:00:00+00:00"
    assert r["passage"] == "Ephesians 6"
    assert r["speaker"] == ""
    assert r["summary"] == ""
    assert r["duration"] == 1709
    assert r["audio_url"] == "" and r["audio_bytes"] == 0
    assert r["link"] == "https://www.youtube.com/watch?v=PyBpWQ2Qz8I"
    assert r["image"] == "https://i.ytimg.com/vi/PyBpWQ2Qz8I/hqdefault.jpg"


def test_record_prefers_live_start_time():
    later = LATE_SUNDAY + 2 * 86400
    assert record(info(release_timestamp=later), TZ)["date"] == "2026-11-17"


def test_record_with_only_upload_date():
    r = record(info(timestamp=None), TZ)
    assert r["date"] == "2026-11-16"
    assert r["published"] == "2026-11-16T06:00:00+00:00"


def test_record_speaker_default_and_description():
    assert record(info(), TZ, speaker="Sam Lee")["speaker"] == "Sam Lee"
    described = info(title="Free Indeed", description="John Smith - John 8:31-36\nA sermon on freedom.")
    r = record(described, TZ, speaker="Sam Lee")
    assert r["speaker"] == "John Smith"
    assert r["passage"] == "John 8:31-36"


def test_record_title_passage_wins():
    r = record(info(description="John Smith - John 8:31-36"), TZ)
    assert r["passage"] == "Ephesians 6"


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
    assert skip_reason(entry) == reason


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
    assert error_reason(message) == reason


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
    assert playlist_id(value) == expected


class FakeSource(YouTubeSource):
    """The source with yt-dlp replaced by canned answers."""

    def __init__(self, entries, details):
        super().__init__("PLtest00000", TZ, speaker="", pause=0)
        self.entries, self.answers, self.asked = entries, details, []

    def listing(self):
        return self.entries

    def details(self, video_id):
        from yt_dlp.utils import DownloadError

        self.asked.append(video_id)
        answer = self.answers[video_id]
        if isinstance(answer, str):
            raise DownloadError(answer)
        return answer


def test_episodes_skips_and_only_looks_up_new_videos(capsys):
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
    known = {"known000001": {"id": "2026-01-04-old-sermon", "guid": "known000001", "title": "Old sermon"}}
    source = FakeSource(entries, details)
    out = source.episodes(known)
    assert source.asked == ["new00000001", "members0001", "new00000002"]
    assert [e["guid"] for e in out] == ["known000001", "new00000001"]
    assert "id" not in out[0]  # sync gives it back its id
    line = capsys.readouterr().out
    assert "6 in playlist: 1 known, 1 new, 4 skipped" in line
    for reason in ("unavailable", "members-only", "upcoming", "live"):
        assert reason in line


def test_episodes_stops_when_blocked(capsys):
    entries = [{"id": f"new0000000{n}", "title": "x"} for n in range(3)]
    details = {
        "new00000000": info("new00000000"),
        "new00000001": "ERROR: [youtube] new00000001: Sign in to confirm you're not a bot",
        "new00000002": info("new00000002"),
    }
    source = FakeSource(entries, details)
    out = source.episodes({})
    assert source.asked == ["new00000000", "new00000001"]  # no more requests once refused
    assert [e["guid"] for e in out] == ["new00000000"]
    text = capsys.readouterr().out
    assert "stopped" in text and "2 new videos left for the next run" in text


def test_create_reads_playlist_url():
    settings = {
        "source": {"playlist": "https://www.youtube.com/playlist?list=PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13", "speaker": "A B"},
        "church": {"timezone": TZ},
    }
    source = youtube.create(settings)
    assert source.playlist == "PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13"
    assert source.speaker == "A B"


def test_episodes_limit_looks_up_only_the_first_new_videos(capsys):
    entries = [{"id": "known000001", "title": "Old"}] + [{"id": f"new0000000{n}", "title": "x"} for n in range(4)]
    details = {f"new0000000{n}": info(f"new0000000{n}") for n in range(4)}
    known = {"known000001": {"id": "2026-01-04-old", "guid": "known000001", "title": "Old"}}
    source = FakeSource(entries, details)
    out = source.episodes(known, limit=2)
    assert source.asked == ["new00000000", "new00000001"]
    assert [e["guid"] for e in out] == ["known000001", "new00000000", "new00000001"]
    assert "2 left for later (--limit)" in capsys.readouterr().out

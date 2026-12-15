"""The website, built from a small church's data and read back as pages."""

import json
import re

import pytest

AUDIO, STREAM, HIDDEN, UNREADY = "2026-03-08-the-good-shepherd", "2026-03-15-the-vine", "2026-03-22-hidden", "2026-03-29-not-yet"
SITE = 'title = "Grace Chapel Sermons"\nurl = "https://sermons.example.org"\nlisten_label = "Spotify"\nlisten_url = "https://open.spotify.com/show/abc"\n'
SHEPHERD = [
    [0.0, 4.0, "Good morning, church."],
    [4.5, 9.0, "Turn with me to John 10, and then to Psalm 23."],
    [70.0, 78.0, "I am the good shepherd. The good shepherd lays down his life for the sheep."],
    [140.0, 146.0, "Grace is a gift, and we pray because we trust the one who gives it."],
    [200.0, 204.0, "Let us pray."],
]
SERVICE = [
    [0.0, 5.0, "Welcome to our service."],
    [100.0, 108.0, "Our sermon this morning is from John 15."],
    [400.0, 409.0, "Abide in me, and I in you."],
    [900.0, 905.0, "Please stand for the closing hymn."],
]


@pytest.fixture
def site(church):
    church.write("config/sermon-index.toml", SITE)
    records = church.records

    def add(sermon_id, title, segments, **pieces):
        record = {"id": sermon_id, "title": title, "date": sermon_id[:10], **pieces}
        if segments:
            records.put(record, "transcript", {"model": "test", "duration": segments[-1][1], "segments": segments}, by="tool", tool="transcribe")
        records.save(record)
        return record

    add(AUDIO, "The Good Shepherd", SHEPHERD, speaker="John Smith", passage="John 10:1-18", summary="Jesus knows his sheep.",
        topics=["Grace"], sections=[{"topic": "Prayer", "start": 140, "end": 200, "note": "Why we pray."}],
        places={"podcast": {"id": "abc", "url": "https://example.org/a", "audio": "https://example.org/a.mp3"},
                "youtube": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678"}})
    stream = add(STREAM, "The Vine", SERVICE, speaker="Jane Doe", passage="John 15:1-11", description="The words the church posted with it.",
                 bounds={"start": 100, "end": 900},
                 places={"youtube": {"id": "xyz12345678", "url": "https://www.youtube.com/watch?v=xyz12345678"}})
    from PIL import Image

    slide = church.home / "slide.png"
    Image.new("RGB", (1920, 1080), "#1a7fc8").save(slide)
    records.put(stream, "picture", {"file": str(slide)}, by="tool", tool="slide-plain")
    records.save(stream)
    add(HIDDEN, "Hidden", None, hidden=True, places={"youtube": {"id": "hid12345678", "url": "https://www.youtube.com/watch?v=hid12345678"}})
    add(UNREADY, "Not Yet", None)  # nowhere to play
    return church


def page(church, where: str) -> str:
    return (church.home / "dist" / where).read_text(encoding="utf-8")


def players(html: str) -> list[tuple[str, bool]]:
    """Each player on a sermon's page: its kind, and whether it starts hidden."""
    return [(kind, bool(hidden)) for kind, hidden in re.findall(r'<div class="player[^"]*" data-player="(\w+)" data-offset="[^"]*"( hidden)?>', html)]


def test_the_site_is_built(site, capsys):
    code, said = site.kit("build", "--base", "/sermons/", "--no-pagefind", capsys=capsys)
    assert code == 0, said
    dist = site.home / "dist"
    for where in ("index.html", "all/index.html", "scripture/index.html", "scripture/john/index.html", "topics/index.html",
                  "topics/grace/index.html", "topics/prayer/index.html", "speakers/index.html", f"sermon/{AUDIO}/index.html",
                  f"sermon/{STREAM}/index.html", "refs/john.json", "bible/john/10.json", "assets/style.css", "assets/sermon.js"):
        assert (dist / where).is_file(), where
    assert not (dist / "sermon" / HIDDEN).exists() and not (dist / "sermon" / UNREADY).exists()

    home = page(site, "index.html")
    assert "Grace Chapel Sermons" in home and 'href="/sermons/sermon/2026-03-15-the-vine/"' in home
    assert "Hidden" not in home and "Not Yet" not in home
    assert "Listen on Spotify" in home or "Spotify" in home

    sermon = page(site, f"sermon/{AUDIO}/index.html")
    assert "<h1" in sermon and "The Good Shepherd" in sermon and "John Smith" in sermon
    assert players(sermon) == [("audio", False), ("youtube", True)]  # audio first, and a way to change to the video
    assert 'src="https://example.org/a.mp3"' in sermon and 'data-video="abc12345678"' in sermon
    assert "Watch the video" in sermon and "Listen to the audio" in sermon
    assert "Jesus knows his sheep." in sermon and 'href="/sermons/topics/grace/"' in sermon
    assert 'href="/sermons/scripture/john/' in sermon
    assert "Why we pray." in sermon  # a section, marked in the transcript and listed above it
    assert '<button class="ts" data-t="70"' in sermon and "I am the good shepherd." in sermon
    assert 'class="reading"' in sermon  # Scripture read aloud is tinted
    assert "Psalm 23" in sermon  # a passage that was only mentioned
    assert "%BASE%" not in sermon

    # A recording of a whole service: only the sermon is shown, and the rest is folded away.
    stream = page(site, f"sermon/{STREAM}/index.html")
    assert players(stream) == [("youtube", False)]
    assert 'data-start="100"' in stream and "The words the church posted with it." in stream
    before, _, rest = stream.partition('id="t100"')
    assert "Welcome to our service." in before and "Please stand for the closing hymn." in rest
    assert (dist / "pictures" / f"{STREAM}.jpg").is_file()
    assert f'content="https://sermons.example.org/pictures/{STREAM}.jpg"' in stream  # what a shared link shows

    # Who preached from each chapter, for a search like "John 10".
    refs = json.loads(page(site, "refs/john.json"))
    assert "10" in refs and "15" in refs
    assert len(json.loads(page(site, "bible/john/10.json"))) == 42
    topic = page(site, "topics/prayer/index.html")
    assert "The Good Shepherd" in topic and "Why we pray." in topic
    assert "Jane Doe" in page(site, "speakers/index.html")


def test_the_church_chooses_which_player_comes_first(site, capsys):
    site.write("config/sermon-index.toml", SITE + 'player = "video"\n')
    assert site.kit("build", "--no-pagefind", capsys=capsys)[0] == 0
    assert players(page(site, f"sermon/{AUDIO}/index.html")) == [("youtube", False), ("audio", True)]
    assert 'href="/sermon/2026-03-15-the-vine/"' in page(site, "index.html")  # served from the top of a domain


def test_the_switch_can_be_turned_off(site, capsys):
    site.write("config/sermon-index.toml", SITE + "switch = false\n")
    assert site.kit("build", "--no-pagefind", capsys=capsys)[0] == 0
    sermon = page(site, f"sermon/{AUDIO}/index.html")
    assert players(sermon) == [("audio", False)] and "Watch the video" not in sermon


def test_a_place_holding_a_longer_recording_plays_from_its_offset(site, capsys):
    record = site.records.read(AUDIO)
    record["places"]["youtube"]["offset"] = 600
    site.records.save(record)
    assert site.kit("build", "--no-pagefind", capsys=capsys)[0] == 0
    assert 'data-player="youtube" data-offset="600"' in page(site, f"sermon/{AUDIO}/index.html")


def test_nothing_ready_is_said_plainly(church, capsys):
    church.write("config/sermon-index.toml", SITE)
    church.sermon()  # a title and a date, and nowhere to play
    code, said = church.kit("build", "--no-pagefind", capsys=capsys)
    assert code == 1 and "No sermon is ready for the website yet" in said


def test_the_website_needs_its_title_and_address(church, capsys):
    church.sermon(places={"youtube": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678"}})
    code, said = church.kit("build", "--no-pagefind", capsys=capsys)
    assert code == 1 and "config/sermon-index.toml" in said and "missing 'title'" in said

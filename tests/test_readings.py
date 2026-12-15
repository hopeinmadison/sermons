"""Scripture read aloud is told apart from preaching, and a transcript is grouped into
the paragraphs the website shows."""

from conftest import tool_file
from kit.bible import find_refs
from kit.text import clock, marked, paragraphs, slugify

SEGMENTS = [
    [0, 1, "So if you would turn with me in your Bibles to Matthew 12."],
    [1, 2, "Matthew writes, Jesus, aware of this, withdrew from there, and many followed Him and healed them all."],
    [2, 3, "And ordered them not to make him known."],
    [3, 4, "This was to fulfill what was spoken by the prophet Isaiah."],
    [4, 5, "Behold, my servant whom I have chosen, my beloved with whom my soul is well pleased."],
    [5, 6, "Now I think a lot of us treat hope like the weather forecast for tomorrow afternoon."],
]


def test_finds_reading_and_ignores_preaching():
    find_readings = tool_file("sermon-index", "readings").find_readings
    readings = find_readings(SEGMENTS, find_refs("Matthew 12:15-21", strict=True))
    assert sorted(readings) == [1, 2, 3, 4]
    assert readings[4].label == "Matthew 12:18"


def test_no_refs_no_readings():
    assert tool_file("sermon-index", "readings").find_readings(SEGMENTS, []) == {}


def test_a_long_pause_or_enough_words_starts_a_new_paragraph():
    sentence = "The shepherd knows his sheep, and his sheep know his voice and follow him. "  # 75 characters
    close = [[i * 5.0, i * 5.0 + 4.5, sentence] for i in range(12)]  # half a second between sentences
    assert [p["segs"] for p in paragraphs(close)] == [list(range(0, 10)), [10, 11]]  # 700 characters, then the rest
    paused = [[0.0, 4.0, "Good morning."], [11.0, 15.0, "Turn to John 10."], [15.5, 19.0, "Let us read."]]
    assert paragraphs(paused) == [{"t": 0, "segs": [0]}, {"t": 11, "segs": [1, 2]}]  # six seconds of quiet
    assert marked(paused) == "[0:00] Good morning.\n[0:11] Turn to John 10. Let us read."


def test_times_and_names():
    assert [clock(t) for t in (0, 59, 61, 3599, 3600, 3725)] == ["0:00", "0:59", "1:01", "59:59", "1:00:00", "1:02:05"]
    assert slugify("The Good Shepherd: John 10!") == "the-good-shepherd-john-10"
    assert slugify("???") == "sermon"
    assert len(slugify("word " * 40)) <= 60

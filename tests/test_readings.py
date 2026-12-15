from sermons.bible import find_refs
from sermons.readings import find_readings

SEGMENTS = [
    [0, 1, "So if you would turn with me in your Bibles to Matthew 12."],
    [1, 2, "Matthew writes, Jesus, aware of this, withdrew from there, and many followed Him and healed them all."],
    [2, 3, "And ordered them not to make him known."],
    [3, 4, "This was to fulfill what was spoken by the prophet Isaiah."],
    [4, 5, "Behold, my servant whom I have chosen, my beloved with whom my soul is well pleased."],
    [5, 6, "Now I think a lot of us treat hope like the weather forecast for tomorrow afternoon."],
]


def test_finds_reading_and_ignores_preaching():
    readings = find_readings(SEGMENTS, find_refs("Matthew 12:15-21", strict=True))
    assert sorted(readings) == [1, 2, 3, 4]
    assert readings[4].label == "Matthew 12:18"


def test_no_refs_no_readings():
    assert find_readings(SEGMENTS, []) == {}

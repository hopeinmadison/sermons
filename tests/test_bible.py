import pytest

from sermons.bible import find_refs
from sermons.sync import parse_description


def labels(text, strict=False):
    return [r.label for r in find_refs(text, strict=strict)]


@pytest.mark.parametrize(
    "text,expected",
    [
        ("Turn to Romans 8:28 with me", ["Romans 8:28"]),
        ("Matthew 12:15-21", ["Matthew 12:15-21"]),
        ("in Romans chapter 8, verse 28 through 30", ["Romans 8:28-30"]),
        ("Romans chapter eight verse twenty-eight", ["Romans 8:28"]),
        ("look at First Corinthians chapter 13", ["1 Corinthians 13"]),
        ("first John 4:7 says", ["1 John 4:7"]),
        ("Psalm 23 and Psalm 119:105", ["Psalm 23", "Psalm 119:105"]),
        ("as John 316 says", ["John 3:16"]),
        ("Judges 10:6-11:1", ["Judges 10:6-11:1"]),
        ("the sermon on the mount, Matthew 5-7", ["Matthew 5-7"]),
        ("Jude 17-25", ["Jude 1:17-25"]),
        ("John 18: 33-38", ["John 18:33-38"]),
        ("Matthew 5:38–48", ["Matthew 5:38-48"]),
        ("Romans 8, verse 1", ["Romans 8:1"]),
        ("Romans 8:28 and 2 Corinthians 5:17", ["Romans 8:28", "2 Corinthians 5:17"]),
        ("Ephesians 2, verses 8 and 9", ["Ephesians 2:8-9"]),
        ("I do want to read Matthew 28, 18 through 20.", ["Matthew 28:18-20"]),
        ("Romans 8, 12 people came", ["Romans 8"]),
    ],
)
def test_transcript_refs(text, expected):
    assert labels(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "John said to Mark that he would go",
        "the Acts 29 network",
        "Mark 5 times in your notes",
        "it was the job of every believer",
        "he acts like nothing happened",
        "I John saw these things",
        "Mark one day will understand",
    ],
)
def test_no_false_positives(text):
    assert labels(text) == []


@pytest.mark.parametrize(
    "text,expected",
    [
        ("Rev 19:1-5", ["Revelation 19:1-5"]),
        ("Revelations 14:6-13", ["Revelation 14:6-13"]),
        ("Matthew 11-25-20", ["Matthew 11:25"]),
        ("Ephesians 3-14-19", ["Ephesians 3:14-19"]),
        ("2 John", ["2 John"]),
        ("Psalms 107:1-3", ["Psalm 107:1-3"]),
    ],
)
def test_strict_refs(text, expected):
    assert labels(text, strict=True) == expected


@pytest.mark.parametrize(
    "html,speaker,passage",
    [
        ("<p>John Smith - Matthew 12:15-21</p>", "John Smith", "Matthew 12:15-21"),
        ("<p>Matthew 15:32-39 - John Smith</p>", "John Smith", "Matthew 15:32-39"),
        ("<p>Ephesians 3:20</p><p>John Smith</p>", "John Smith", "Ephesians 3:20"),
        ("<p><strong>Pastor John Smith - Acts 7:9-22</strong></p>", "John Smith", "Acts 7:9-22"),
        ("<p>John Smith - A look at Matthew 2:13-23</p>", "John Smith", "Matthew 2:13-23"),
        ("<p>Chase Comeaux</p>", "Chase Comeaux", ""),
        ("<p>Mark Smith - Romans 5:6-8</p>", "Mark Smith", "Romans 5:6-8"),
        ("<p>Phil Jones - Revelation 20:15</p>", "Phil Jones", "Revelation 20:15"),
        ("<p>Mike Stewart - 1 Peter</p>", "Mike Stewart", "1 Peter"),
        ("", "", ""),
    ],
)
def test_parse_description(html, speaker, passage):
    got = parse_description(html)
    assert (got["speaker"], got["passage"]) == (speaker, passage)


def test_description_summary():
    got = parse_description(
        "<p><strong>Chris Price - 1 Kings 19:1-18</strong></p><p>In this sermon on 1 Kings 19, "
        "we see Elijah's journey from fear and discouragement to restoration.</p>"
    )
    assert got["speaker"] == "Chris Price"
    assert got["passage"] == "1 Kings 19:1-18"
    assert got["summary"].startswith("In this sermon on 1 Kings 19")


def test_period_between_chapter_and_verse():
    # Whisper often writes a period where a colon belongs.
    assert [r.label for r in find_refs("as John 3.16 says, and Romans 8.34 too.")] == ["John 3:16", "Romans 8:34"]
    assert [r.label for r in find_refs("We read Acts 2. 16 people came.")] == ["Acts 2"]
    assert [r.label for r in find_refs("Look at Psalm 107.9-10 with me")] == ["Psalm 107:9-10"]

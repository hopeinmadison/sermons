"""read-transcript: the answer is read strictly. A title may be trimmed but not reworded,
a time must be one that was shown, and a new title is kept only when the church asked for
one to be written."""

from conftest import SEGMENTS, tool

rt = tool("read-transcript")
details_from_output, split_tags, sermon_bounds = rt.details_from_output, rt.split_tags, rt.sermon_bounds


def test_title_is_trimmed_and_anchor_read():
    text = "Title: How to Defend Yourself Against Spiritual Attacks\nAnchor: Ephesians 6:10-18\nMain: Prayer"
    out = details_from_output(text, "How to Defend Yourself Against Spiritual Attacks (Ephesians 6)")
    assert out == {"title": "How to Defend Yourself Against Spiritual Attacks", "anchor": "Ephesians 6:10-18"}


def test_topical_sermon():
    assert details_from_output("Title: Rest\nAnchor: topical\n", "Rest") == {"topical": True}


def test_a_rewritten_title_is_refused():
    # The reader may remove words, never add or change them.
    assert "title" not in details_from_output("Title: Finding True Rest in God", "The Formula for Rest")


def test_an_anchor_that_is_not_a_reference_is_dropped():
    assert details_from_output("Anchor: the armour of God", "Any") == {}


def test_summary_is_split_before_the_title_line():
    summary, tags = split_tags("A summary.\n\nTitle: Rest\nAnchor: topical\nMain: Prayer")
    assert summary == "A summary." and tags.lstrip().startswith("Title:")


def test_a_title_read_from_the_picture_replaces_the_given_one():
    text = "Title: Worship Service\nPicture title: The Merciful King\nAnchor: Matthew 20:29-34"
    out = details_from_output(text, "Worship Service - Matthew 20:29-34 - Nov. 15, 2026", with_picture=True)
    assert out == {"title": "The Merciful King", "title_from": "picture", "anchor": "Matthew 20:29-34"}


def test_no_picture_title_keeps_the_trimmed_title():
    text = "Title: Christmas Letters\nPicture title: none\nAnchor: topical"
    out = details_from_output(text, "Worship Service - Christmas Letters (1 John)", with_picture=True)
    assert out == {"title": "Christmas Letters", "topical": True}


def test_a_picture_title_is_ignored_when_no_picture_was_shown():
    out = details_from_output("Title: Rest\nPicture title: Something Else\nAnchor: topical", "Rest")
    assert out == {"topical": True}


def test_a_title_is_written_only_when_none_was_given_and_the_church_asked():
    text = "Title: Children, Obey Your Parents\nAnchor: Colossians 3:20"
    assert "title" not in details_from_output(text, "")  # nobody asked: the sermon waits for a person
    out = details_from_output(text, "", write=True)
    assert out["title"] == "Children, Obey Your Parents" and out["title_from"] == "transcript"
    assert "title" not in details_from_output("Title: none", "", write=True)
    # A sermon that came with a title keeps it, whatever the setting.
    assert "title" not in details_from_output("Title: Something New", "The Formula for Rest", write=True)


def test_sermon_bounds_must_be_shown_markers():
    starts = [0, 95, 1684, 4373, 5070]
    assert sermon_bounds("Anchor: topical\nSermon: 28:04 | 1:12:53", starts, 5079) == {"start": 1684, "end": 4373}
    assert sermon_bounds("Sermon: [28:04] | end", starts, 5079.4) == {"start": 1684, "end": 5079}
    assert sermon_bounds("Sermon: 28:05 | 1:12:53", starts, 5079) is None  # not a marker
    assert sermon_bounds("Sermon: 1:35 | 28:04", [0, 95, 200, 1684], 5079) == {"start": 95, "end": 1684}
    assert sermon_bounds("Sermon: 0:00 | 1:35", starts, 5079) is None  # too short to be a sermon
    assert sermon_bounds("Main: Prayer", starts, 5079) is None


ANSWER = """In this sermon on John 10, we see the shepherd who knows his sheep.

Title: The Good Shepherd
Anchor: John 10:1-18
Main: Grace
Section: Prayer | [3:20] | [3:20] | how the sermon closes in prayer
"""


def test_the_whole_job_through_the_kit(church, capsys):
    """An agent's job is written, its answer is checked against the contract and saved."""
    church.flow("read", 'title = "Read"\nexpects = ["transcript"]\n[steps.read]\ntool = "read-transcript"\n')
    church.sermon(flow="read", transcript=True, title="The Good Shepherd (John 10)", passage="John 10")
    code, said = church.kit("do", "2026-03-08-the-good-shepherd", "read", capsys=capsys)
    job = church.home / "work" / "2026-03-08-the-good-shepherd" / "read" / "job.md"
    assert "Waiting." in said and job.exists()
    text = job.read_text(encoding="utf-8")
    assert "[1:10] The shepherd knows his sheep." in text and "- Grace (God's undeserved favour.)" in text
    job.with_name("answer.md").write_text(ANSWER, encoding="utf-8")
    code, said = church.kit("do", "2026-03-08-the-good-shepherd", "read", capsys=capsys)
    assert code == 0 and "summary: saved" in said
    record = church.records.read("2026-03-08-the-good-shepherd")
    assert record["summary"].startswith("In this sermon on John 10")
    assert record["topics"] == ["Grace"]
    assert record["passage"] == "John 10"  # a person gave it; the reader's narrower one does not replace a person's word
    assert record["title"] == "The Good Shepherd (John 10)"  # likewise
    assert record["filled"]["summary"]["by"] == "agent" and "title" not in record["filled"]
    assert church.flows.state(church.flows.get("read"), record)["read"]["state"] == "done"

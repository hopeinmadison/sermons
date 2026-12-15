from sermons.summarize import details_from_output, split_tags


def test_title_is_trimmed_and_anchor_read():
    text = "Title: How to Defend Yourself Against Spiritual Attacks\nAnchor: Ephesians 6:10-18\nMain: Prayer"
    out = details_from_output(text, "How to Defend Yourself Against Spiritual Attacks (Ephesians 6)")
    assert out == {"title": "How to Defend Yourself Against Spiritual Attacks", "anchor": "Ephesians 6:10-18"}


def test_topical_sermon():
    assert details_from_output("Title: Rest\nAnchor: topical\n", "Rest") == {"topical": True}


def test_a_rewritten_title_is_refused():
    # The model may remove words, never add or change them.
    assert "title" not in details_from_output("Title: Finding True Rest in God", "The Formula for Rest")


def test_an_anchor_that_is_not_a_reference_is_dropped():
    assert details_from_output("Anchor: the armour of God", "Any") == {}


def test_summary_is_split_before_the_title_line():
    summary, tags = split_tags("A summary.\n\nTitle: Rest\nAnchor: topical\nMain: Prayer")
    assert summary == "A summary." and tags.lstrip().startswith("Title:")


def test_a_more_exact_anchor_wins_over_a_whole_chapter():
    from sermons.build import narrows

    assert narrows("Ephesians 6:10-20", "Ephesians 6")
    assert narrows("Romans 8:28", "Romans")
    assert narrows("Matthew 5:3-12", "Matthew 5-7")
    assert not narrows("Ephesians 5:1-2", "Ephesians 6")  # another chapter
    assert not narrows("Ephesians 6:10-20", "Ephesians 6:10-18")  # already has verses
    assert not narrows("Ephesians 6", "Ephesians 6")  # no more exact
    assert not narrows("Mark 4:1-34", "Ephesians 6")  # another book
    assert not narrows("", "Ephesians 6")


def test_a_title_read_from_the_picture_replaces_the_given_one():
    text = "Title: Worship Service\nPicture title: The Merciful King\nAnchor: Matthew 20:29-34"
    out = details_from_output(text, "Worship Service - Matthew 20:29-34 - Nov. 15, 2026", with_picture=True)
    assert out == {"title": "The Merciful King", "title_from": "image", "anchor": "Matthew 20:29-34"}


def test_no_picture_title_keeps_the_trimmed_title():
    text = "Title: Christmas Letters\nPicture title: none\nAnchor: topical"
    out = details_from_output(text, "Worship Service - Christmas Letters (1 John)", with_picture=True)
    assert out == {"title": "Christmas Letters", "topical": True}


def test_a_picture_title_is_ignored_when_no_picture_was_shown():
    out = details_from_output("Title: Rest\nPicture title: Something Else\nAnchor: topical", "Rest")
    assert out == {"topical": True}


def test_sermon_bounds_must_be_shown_markers():
    from sermons.summarize import sermon_bounds

    starts = [0, 95, 1684, 4373, 5070]
    assert sermon_bounds("Anchor: topical\nSermon: 28:04 | 1:12:53", starts, 5079) == {"start": 1684, "end": 4373}
    assert sermon_bounds("Sermon: [28:04] | end", starts, 5079.4) == {"start": 1684, "end": 5079}
    assert sermon_bounds("Sermon: 28:05 | 1:12:53", starts, 5079) is None  # not a marker
    assert sermon_bounds("Sermon: 1:35 | 28:04", [0, 95, 200, 1684], 5079) == {"start": 95, "end": 1684}
    assert sermon_bounds("Sermon: 0:00 | 1:35", starts, 5079) is None  # too short to be a sermon
    assert sermon_bounds("Main: Prayer", starts, 5079) is None

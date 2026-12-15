"""A sermon's record: what is written, who wrote it, and whose word stands."""

import json

from conftest import SEGMENTS


def test_a_persons_word_is_not_replaced_by_a_tools(church):
    records = church.records
    record = church.sermon(passage="John 10")
    assert records.filled_by(record, "passage") == "person"
    assert records.put(record, "passage", "John 10:1-18", by="agent", tool="read-transcript") == "kept"
    assert record["passage"] == "John 10" and "passage" not in record.get("filled", {})


def test_a_tools_piece_is_replaced_and_says_what_filled_it(church):
    records = church.records
    record = church.sermon()
    assert records.put(record, "summary", "First.", by="agent", tool="read-transcript", model="m1") == "set"
    assert records.put(record, "summary", "First.", by="agent", tool="read-transcript", model="m1") == "same"
    assert records.put(record, "summary", "Second.", by="agent", tool="read-transcript", model="m2") == "set"
    assert record["summary"] == "Second."
    assert record["filled"]["summary"]["tool"] == "read-transcript" and record["filled"]["summary"]["model"] == "m2"
    # A person then gives it: the note of who filled it goes, because no note means a person.
    assert records.put(record, "summary", "Mine.", by="person") == "set"
    assert "summary" not in record["filled"]
    assert records.put(record, "summary", "A tool's again.", by="agent", tool="read-transcript") == "kept"


def test_nothing_found_changes_nothing_unless_the_task_clears(church):
    records = church.records
    record = church.sermon()
    records.put(record, "bounds", {"start": 60, "end": 600}, by="agent", tool="read-transcript")
    assert records.put(record, "bounds", None, by="agent", tool="read-transcript") == "none"
    assert record["bounds"] == {"start": 60, "end": 600}
    assert records.put(record, "bounds", None, by="tool", tool="cut-recording", clear=True) == "cleared"
    assert "bounds" not in record and "bounds" not in record["filled"]


def test_a_changing_task_changes_a_persons_piece_and_it_stays_theirs(church):
    records = church.records
    record = church.sermon(loudness=-23.0)
    assert records.put(record, "loudness", -16.0, by="tool", tool="level-audio") == "kept"
    assert records.put(record, "loudness", -16.0, by="tool", tool="level-audio", change=True) == "set"
    assert record["loudness"] == -16.0 and records.filled_by(record, "loudness") == "person"


def test_places_and_wording_are_kept_and_noted_place_by_place(church):
    records = church.records
    record = church.sermon()
    records.put(record, "wording", {"youtube": {"title": "T", "words": "W"}, "podcast": {"title": "T", "words": "P"}},
                by="agent", tool="write-posts")
    assert not records.has(record, "places", {"place": "youtube"})  # words are written, nothing is posted
    assert records.has(record, "wording", {"places": ["youtube", "podcast"]})
    records.put(record, "places", {"youtube": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678"}},
                by="agent", tool="post-youtube")
    assert records.has(record, "places", {"place": "youtube"}) and not records.has(record, "places", {"place": "podcast"})
    assert record["places"]["youtube"]["words"] == "W"  # posting did not disturb the wording
    assert set(record["filled"]) == {"wording.youtube", "wording.podcast", "places.youtube"}
    assert records.get(record, "wording")["podcast"] == {"title": "T", "words": "P"}


def test_where_a_sermon_plays(church):
    records = church.records
    record = church.sermon(places={
        "stream": {"id": "aaaaaaaaaaa", "url": "https://www.youtube.com/watch?v=aaaaaaaaaaa", "hidden": True},
        "podcast": {"id": "g", "audio": "https://example.org/a.mp3", "offset": 0},
        "youtube": {"id": "bbbbbbbbbbb", "url": "https://www.youtube.com/watch?v=bbbbbbbbbbb", "offset": -1684},
        "facebook": {"id": "1", "url": "https://www.facebook.com/x/videos/1"},
    })
    ways = records.playable(record)
    assert [(w["kind"], w["place"], w["offset"]) for w in ways] == [("audio", "podcast", 0), ("youtube", "youtube", -1684)]
    assert records.is_public(record) and records.has(record, "plays_at")
    record["hidden"] = True
    assert not records.is_public(record)


def test_a_record_is_written_in_a_fixed_order_with_bookkeeping_on_one_line(church):
    records = church.records
    record = church.sermon(flow="weekly", summary="S", passage="John 10", topics=["Grace"],
                           sections=[{"topic": "Prayer", "start": 200, "end": 204, "note": ""}])
    records.put(record, "speaker", "John Smith", by="tool", tool="import-podcast", at="2026-03-08T18:00:00+00:00")
    record["flow"]["steps"]["import"] = {"at": "2026-03-08T18:00:00+00:00", "tool": "import-podcast", "by": "tool"}
    records.save(record)
    text = records.path_for(record["id"]).read_text(encoding="utf-8")
    keys = list(json.loads(text))
    assert keys == ["id", "title", "date", "speaker", "passage", "summary", "topics", "sections", "flow", "filled"]
    assert '   "import": {"at": "2026-03-08T18:00:00+00:00", "tool": "import-podcast", "by": "tool"}' in text
    assert '  "speaker": {"by": "tool", "tool": "import-podcast", "at": "2026-03-08T18:00:00+00:00"}' in text
    assert '  {"topic": "Prayer", "start": 200, "end": 204, "note": ""}' in text
    assert records.read(record["id"]) == json.loads(text)


def test_a_transcript_is_a_file_of_its_own_with_a_sentence_on_each_line(church):
    records = church.records
    record = church.sermon(transcript=True)
    assert record["transcript"] == {"file": "transcripts/2026-03-08-the-good-shepherd.json", "model": "test", "duration": 204.0}
    lines = (church.home / "data" / record["transcript"]["file"]).read_text(encoding="utf-8").splitlines()
    assert '  [70.0, 75.0, "The shepherd knows his sheep."],' in lines
    assert records.get(record, "transcript")["segments"] == SEGMENTS
    (church.home / "data" / record["transcript"]["file"]).unlink()
    assert not records.has(record, "transcript")  # a pointer to a file that is gone is not a transcript


def test_renaming_a_sermon_moves_everything_kept_under_its_id(church):
    records = church.records
    record = church.sermon("2026-03-08-sermon", transcript=True)
    work = church.home / "work" / "2026-03-08-sermon"
    work.mkdir(parents=True)
    (work / "recording.mp3").write_bytes(b"sound")
    records.rename(record, "2026-03-08-the-good-shepherd")
    assert record["id"] == "2026-03-08-the-good-shepherd"
    assert not records.path_for("2026-03-08-sermon").exists() and records.path_for(record["id"]).exists()
    assert record["transcript"]["file"] == "transcripts/2026-03-08-the-good-shepherd.json" and records.has(record, "transcript")
    assert (church.home / "work" / record["id"] / "recording.mp3").exists() and not work.exists()


def test_new_ids_do_not_collide(church):
    records = church.records
    assert records.new_id("2026-03-08", "The Good Shepherd!", set()) == "2026-03-08-the-good-shepherd"
    assert records.new_id("2026-03-08", "The Good Shepherd", {"2026-03-08-the-good-shepherd"}) == "2026-03-08-the-good-shepherd-2"


def test_a_tool_that_works_on_one_place_is_given_the_wording_for_that_place(church):
    """A sermon cut from a live stream has a place with no wording (the stream), and that
    must not stand in the way of posting it elsewhere."""
    record = church.sermon()
    church.records.put(record, "places", {"stream": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678"}}, by="tool", tool="import-youtube")
    church.records.put(record, "wording", {"youtube": {"title": "T", "words": "W"}, "facebook": {"title": "F", "words": "X"}}, by="agent", tool="write-posts")
    get = church.records.get
    assert get(record, "wording", {"place": "youtube"}) == {"youtube": {"title": "T", "words": "W"}}
    assert get(record, "wording", {"place": "vimeo"}) is None  # nothing was written for that place
    assert get(record, "wording", {"place": "stream"}) is None
    assert set(get(record, "wording", {"places": ["youtube", "facebook"]})) == {"youtube", "facebook"}

    step = church.flows.Step(id="youtube", tool="post-youtube", settings={"how": "By the church's connection."})
    assert church.runner.make_job(step, record).needs["wording"] == {"youtube": {"title": "T", "words": "W"}}

"""The commands a person or an agent types: join, next, pass, set and show."""

import json

GAPS = '''title = "Fill the gaps"
expects = ["transcript"]

[steps.subtitles]
tool = "make-subtitles"

[steps.approve]
pause = "Someone from the church reads the subtitles."
after = ["subtitles"]
'''
FIRST, SECOND, THIRD = "2026-03-01-the-door", "2026-03-08-the-good-shepherd", "2026-03-15-the-vine"


def three(church):
    church.flow("gaps", GAPS)
    church.sermon(FIRST, transcript=True, summary="Jesus is the door.")
    church.sermon(SECOND, transcript=True)
    church.sermon(THIRD, transcript=True)


def on_flow(church) -> list[str]:
    return sorted(r["id"] for r in church.records.every() if (r.get("flow") or {}).get("name") == "gaps")


def test_sermons_that_lack_a_piece_are_put_on_a_flow(church, capsys):
    three(church)
    code, said = church.kit("join", "gaps", "--missing", "summary", capsys=capsys)
    assert code == 0 and "2 sermons are now on the flow 'gaps'." in said
    assert on_flow(church) == [SECOND, THIRD]
    code, said = church.kit("join", "gaps", "the-door", capsys=capsys)  # one sermon, by part of its id
    assert code == 0 and on_flow(church) == [FIRST, SECOND, THIRD]


def test_every_sermon_is_put_on_a_flow(church, capsys):
    three(church)
    assert church.kit("join", "gaps", "--all", capsys=capsys)[0] == 0
    assert on_flow(church) == [FIRST, SECOND, THIRD]
    code, said = church.kit("join", "no-such-flow", "--all", capsys=capsys)
    assert code == 1 and "no-such-flow" in said


def test_next_go_and_pass(church, capsys):
    three(church)
    church.kit("join", "gaps", SECOND, capsys=capsys)
    code, said = church.kit("next", capsys=capsys)
    assert f"{SECOND}  (flow: gaps)" in said and FIRST not in said
    assert f"ready   subtitles: Make subtitles from the transcript (code)\n            uv run kit do {SECOND} subtitles" in said
    assert "later   approve" in said

    code, said = church.kit("pass", SECOND, "approve", "--by", "the pastor", capsys=capsys)
    assert code == 1 and "not reached yet: after subtitles" in said  # a pause cannot be passed before its time
    code, said = church.kit("pass", SECOND, "subtitles", "--by", "the pastor", capsys=capsys)
    assert code == 1 and "'subtitles' is not a pause in the flow 'gaps'. Its pauses: approve." in said

    code, said = church.kit("go", capsys=capsys)
    assert code == 0 and "ran 1 steps" in said and f"{SECOND}  approve: a person" in said
    code, said = church.kit("next", SECOND, capsys=capsys)
    assert "ready   approve: a pause for a person. Someone from the church reads the subtitles." in said
    assert f"uv run kit pass {SECOND} approve --by WHO" in said

    code, said = church.kit("pass", "latest", "approve", "--by", "the pastor", "--note", "by email", capsys=capsys)
    assert code == 1  # "latest" is the newest sermon, which is not on a flow
    code, said = church.kit("pass", SECOND, "approve", "--by", "the pastor", "--note", "by email", capsys=capsys)
    assert code == 0 and said.strip() == f"{SECOND} approve: passed"
    passed = church.records.read(SECOND)["flow"]["steps"]["approve"]
    assert passed["by"] == "the pastor" and passed["note"] == "by email"
    assert church.kit("pass", SECOND, "approve", "--by", "the pastor", capsys=capsys)[1].strip() == f"{SECOND} approve: already passed"
    code, said = church.kit("next", capsys=capsys)
    assert "Nothing is waiting: every sermon on a flow has finished it." in said
    assert "every step is done" in church.kit("next", SECOND, capsys=capsys)[1]


def test_a_persons_word_for_a_piece(church, capsys):
    three(church)
    code, said = church.kit("set", SECOND, "speaker", "John Smith", capsys=capsys)
    assert code == 0 and said.strip() == f"{SECOND}: speaker set"
    code, said = church.kit("set", SECOND, "passage", "the whole Bible", capsys=capsys)
    assert code == 1 and "is not read as a Scripture reference" in said
    code, said = church.kit("set", SECOND, "bounds", '{"start": 70, "end": 200}', capsys=capsys)
    assert code == 0
    code, said = church.kit("set", SECOND, "picture", "https://example.org/slide.jpg", capsys=capsys)
    assert code == 0
    code, said = church.kit("set", SECOND, "plays_at", "true", capsys=capsys)
    assert code == 1 and "is not a piece that can be set" in said
    church.kit("set", SECOND, "hidden", "yes", capsys=capsys)
    church.kit("set", SECOND, "note", "The first minute is missing.", capsys=capsys)
    record = church.records.read(SECOND)
    assert record["speaker"] == "John Smith" and "passage" not in record
    assert record["bounds"] == {"start": 70, "end": 200} and record["picture"] == {"url": "https://example.org/slide.jpg"}
    assert record["hidden"] is True and record["note"] == "The first minute is missing."
    assert all(church.records.filled_by(record, piece) == "person" for piece in ("speaker", "bounds", "picture"))
    church.kit("set", SECOND, "hidden", "no", capsys=capsys)
    church.kit("set", SECOND, "note", " ", capsys=capsys)
    record = church.records.read(SECOND)
    assert record["hidden"] is False and "note" not in record
    assert record["id"] == SECOND  # a published sermon's id never changes with its title
    church.kit("set", SECOND, "title", "A Better Title", capsys=capsys)
    assert church.records.read(SECOND)["title"] == "A Better Title"


def test_a_piece_is_taken_off_so_that_a_tool_can_fill_it_again(church, capsys):
    three(church)
    record = church.records.read(FIRST)
    assert church.records.put(record, "summary", "A tool's.", by="agent", tool="read-transcript") == "kept"  # a person's stands
    church.records.put(record, "places", {"youtube": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678"}}, by="agent", tool="post-youtube")
    church.records.put(record, "wording", {"youtube": {"title": "The Door", "words": "Jesus is the door."},
                                           "podcast": {"title": "The Door", "words": "Listen."}}, by="agent", tool="write-posts")
    church.records.save(record)
    transcript = church.home / "data" / record["transcript"]["file"]
    assert transcript.is_file()

    code, said = church.kit("unset", FIRST, "summary", capsys=capsys)
    assert code == 0 and said.strip() == f"{FIRST}: summary taken off"
    record = church.records.read(FIRST)
    assert "summary" not in record
    assert church.records.put(record, "summary", "A tool's.", by="agent", tool="read-transcript") == "set"

    code, said = church.kit("unset", FIRST, "places", capsys=capsys)
    assert code == 1 and "Say which place: `places.youtube`. This sermon has: youtube, podcast." in said
    code, said = church.kit("unset", FIRST, "places.vimeo", capsys=capsys)
    assert code == 1 and "has nothing for the place 'vimeo'" in said
    assert church.kit("unset", FIRST, "places.youtube", capsys=capsys)[0] == 0
    record = church.records.read(FIRST)
    assert record["places"]["youtube"] == {"title": "The Door", "words": "Jesus is the door."}  # its wording stays
    assert "places.youtube" not in record["filled"] and "wording.youtube" in record["filled"]
    assert church.kit("unset", FIRST, "wording.youtube", capsys=capsys)[0] == 0
    assert church.kit("unset", FIRST, "wording.podcast", capsys=capsys)[0] == 0
    assert "places" not in church.records.read(FIRST)

    assert church.kit("unset", FIRST, "transcript", capsys=capsys)[0] == 0
    record = church.records.read(FIRST)
    assert "transcript" not in record and "filled" not in record and not transcript.exists()
    code, said = church.kit("unset", FIRST, "transcript", capsys=capsys)
    assert code == 0 and "has no transcript" in said
    code, said = church.kit("unset", FIRST, "plays_at", capsys=capsys)
    assert code == 1 and "is not a piece that can be taken off" in said
    assert church.kit("check", capsys=capsys)[0] == 0


def test_show_says_what_a_sermon_has_and_who_filled_it(church, capsys):
    three(church)
    record = church.records.read(SECOND)
    church.records.put(record, "summary", "Jesus knows his sheep.", by="agent", tool="read-transcript", model="test")
    church.records.put(record, "places", {"youtube": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678", "offset": 600},
                                          "podcast": {}}, by="tool", tool="import-youtube")
    church.records.save(record)
    church.kit("join", "gaps", SECOND, capsys=capsys)
    code, said = church.kit("show", "good-shepherd", capsys=capsys)
    assert code == 0 and said.startswith(f"{SECOND}: The Good Shepherd")
    assert "summary      Jesus knows his sheep.   [agent, read-transcript]" in said
    assert "title        The Good Shepherd   [person]" in said
    assert "places       youtube: https://www.youtube.com/watch?v=abc12345678  (starts +600s in)   [tool, import-youtube]" in said
    assert "places       podcast: not posted yet" in said
    assert "plays from: youtube (youtube)" in said and "on the website: yes" in said
    assert "ready   subtitles" in said
    code, said = church.kit("show", "2026-03", capsys=capsys)
    assert code == 1 and "3 sermons match '2026-03'" in said
    code, said = church.kit("show", "nothing-like-this", capsys=capsys)
    assert code == 1 and "No sermon's id contains 'nothing-like-this'." in said

"""Flows: what is wrong with one, and where a sermon stands in one."""

import pytest

WEBSITE = '''title = "Website"
expects = ["title", "date", "places"]

[steps.fetch]
tool = "fetch-recording"

[steps.transcribe]
tool = "transcribe"
after = ["fetch"]

[steps.read]
tool = "read-transcript"
after = ["transcribe"]
'''
PODCAST = {"podcast": {"id": "g", "audio": "https://example.org/a.mp3"}}


def states(church, flow, record):
    return {step: where["state"] for step, where in church.flows.state(flow, record).items()}


def test_the_example_flows_have_no_problems():
    from kit import FLOWS, flows

    examples = flows.every(FLOWS / "examples")
    assert set(examples) == {"weekly", "website", "live-stream", "podcast-to-video", "archive", "fill-gaps"}
    for flow in examples.values():
        assert flows.problems(flow) == [], flow.name
    assert flows.stale() == []  # every written page matches its flow


@pytest.mark.parametrize(
    "text, message",
    [
        ('title = "T"\n[steps.a]\ntool = "no-such-tool"\n', "does not exist"),
        ('title = "T"\n[steps.a]\ntool = "transcribe"\n', "needs the recording"),
        ('title = "T"\nexpects = ["recording"]\n[steps.a]\ntool = "transcribe"\nafter = ["b"]\n[steps.b]\ntool = "make-subtitles"\nafter = ["a"]\n', "round in a loop"),
        ('title = "T"\nexpects = ["recording"]\n[steps.a]\ntool = "transcribe"\nafter = ["z"]\n', "not a step in this flow"),
        ('title = "T"\nexpects = ["recording"]\n[steps.a]\ntool = "transcribe"\npause = "wait"\n', "either 'tool' or 'pause'"),
        ('title = "T"\n[steps.a]\npause = "wait"\n', "it needs 'after'"),
        ('title = "T"\nexpects = ["transcript"]\n[steps.a]\ntool = "read-transcript"\ngives = ["video"]\n', "does not give"),
        ('title = "T"\nexpects = ["transcript"]\n[steps.a]\ntool = "read-transcript"\nwith = { colour = "red" }\n', "is not a setting"),
        ('title = "T"\nexpects = ["recording"]\n[steps.a]\ntool = "transcribe"\n[steps.b]\ntool = "take-in"\nafter = ["a"]\n', "cannot come after"),
        ('[steps.a]\ntool = "take-in"\n', "missing 'title'"),
        ('title = "T"\nschedule = "weekly"\n[steps.a]\ntool = "take-in"\n', "unknown key 'schedule'"),
    ],
)
def test_what_is_wrong_with_a_flow(church, text, message):
    flow = church.flow("broken", text)
    assert any(message in problem for problem in church.flows.problems(flow)), church.flows.problems(flow)


def test_a_step_is_skipped_when_the_sermon_has_what_it_gives(church):
    flow = church.flow("website", WEBSITE)
    record = church.sermon(flow="website", places=PODCAST, summary="Already written.")
    assert states(church, flow, record) == {"fetch": "ready", "transcribe": "waiting", "read": "skipped"}


def test_a_fetch_is_skipped_when_nothing_after_it_needs_doing(church):
    flow = church.flow("website", WEBSITE)
    record = church.sermon(flow="website", places=PODCAST, summary="Already written.", transcript=True)
    # The recording is only a means to the transcript, and the sermon has that.
    where = church.flows.state(flow, record)
    assert {s: w["state"] for s, w in where.items()} == {"fetch": "skipped", "transcribe": "skipped", "read": "skipped"}
    assert "nothing after it" in where["fetch"]["why"]
    assert church.flows.finished(flow, record)


def test_a_later_step_that_gives_the_same_piece_is_there_to_better_it(church):
    flow = church.flow("better", '''title = "Better"
expects = ["title", "recording"]
[steps.frame]
tool = "grab-frame"
[steps.slide]
tool = "slide-plain"
after = ["frame"]
''')
    record = church.sermon(flow="better", picture={"url": "https://example.org/thumb.jpg"})
    record["flow"]["steps"]["frame"] = {"at": "2026-03-08T18:00:00+00:00", "tool": "grab-frame", "by": "tool"}
    # The sermon has a picture, but the slide comes after the frame to replace it.
    assert states(church, flow, record) == {"frame": "done", "slide": "ready"}


def test_a_step_waits_for_what_comes_before_and_is_blocked_without_what_it_needs(church):
    flow = church.flow("website", WEBSITE)
    assert states(church, flow, church.sermon(flow="website", places=PODCAST)) == {"fetch": "ready", "transcribe": "waiting", "read": "waiting"}
    record = church.sermon("2026-03-15-nowhere", flow="website")
    where = church.flows.state(flow, record)["fetch"]
    assert where["state"] == "blocked" and "somewhere to play it" in where["why"]


def test_a_step_whose_tool_lacks_set_up_is_blocked(church):
    flow = church.flow("post", '''title = "Post"
expects = ["title", "recording", "wording"]
[steps.youtube]
tool = "post-youtube"
''')
    record = church.sermon(flow="post", places={"youtube": {"title": "T", "words": "W"}})
    work = church.home / "work" / record["id"]
    work.mkdir(parents=True)
    (work / "a.mp3").write_bytes(b"sound")
    record["recording"] = {"file": "a.mp3", "original": "a.mp3", "kind": "audio"}
    where = church.flows.state(flow, record)["youtube"]
    assert where["state"] == "blocked" and "'how'" in where["why"] and "config/post-youtube.toml" in where["why"]
    church.write("config/post-youtube.toml", 'how = "Upload with the church\'s connector."\n')
    church.tools.config.cache_clear()
    church.tools._lacking.cache_clear()
    assert church.flows.state(flow, record)["youtube"]["state"] == "ready"
    # A trial the church has seen is for a person to vouch for: it is reported, and does not block.
    assert any("still to be confirmed" in line and "trial_post = true" in line for line in church.flows.unready(flow))


def test_a_pause_holds_back_what_follows_and_is_asked_again_when_its_work_is_redone(church):
    flow = church.flow("approve", '''title = "Approve"
expects = ["title"]
[steps.slide]
tool = "slide-plain"
[steps.approve]
pause = "The church looks at the slide."
after = ["slide"]
[steps.publish]
tool = "push-to-github"
after = ["approve"]
''')
    record = church.sermon(flow="approve")
    assert states(church, flow, record) == {"slide": "ready", "approve": "waiting", "publish": "waiting"}
    record["picture"] = {"url": "https://example.org/slide.jpg"}
    record["flow"]["steps"]["slide"] = {"at": "2026-03-08T18:00:00+00:00", "tool": "slide-plain", "by": "tool"}
    assert states(church, flow, record) == {"slide": "done", "approve": "ready", "publish": "waiting"}
    assert church.runner.pass_pause(flow, flow.steps["approve"], record, by="the pastor", note="by email") == "passed"
    assert states(church, flow, record) == {"slide": "done", "approve": "done", "publish": "ready"}
    assert record["flow"]["steps"]["approve"]["by"] == "the pastor"
    # The slide is made again afterwards, so the church has not seen what would go out.
    record["flow"]["steps"]["slide"]["at"] = "2999-01-01T00:00:00+00:00"
    where = church.flows.state(flow, record)
    assert where["approve"]["state"] == "ready" and "needs passing again" in where["approve"]["why"]
    assert where["publish"]["state"] == "waiting"


def test_the_page_draws_the_flow_and_says_each_step_in_words(church):
    flow = church.flow("website", WEBSITE)
    page = church.flows.page(flow)
    assert "```mermaid" in page and "fetch --> transcribe" in page and "transcribe --> read" in page
    assert "Transcribe with Whisper" in page and "the agent" in page
    written = church.flows.write_pages()
    assert {p.name for p in written} == {"website.md", "README.md"}
    assert church.flows.stale() == []
    church.write("flows/website.toml", WEBSITE.replace('title = "Website"', 'title = "The website"'))
    assert {p.name for p in church.flows.stale()} == {"website.md", "README.md"}

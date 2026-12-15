"""kit plan: a flow drafted from how a sermon begins and what the church wants at the end.
Every draft must be a flow the kit accepts as it stands."""

import tomllib

import pytest


def draft(church, start: str, want: str, use: str = "", approve: bool = False):
    """The drafted flow as the kit reads it, its steps as {id: (tool, after, with)}, and what the planner said."""
    text, said = church.plan.draft("drafted", start, want.split(), use.split(), approve)
    flow = church.flow("drafted", text)
    assert church.flows.problems(flow) == [], text
    steps = {step.id: (step.tool or "pause", sorted(step.after), dict(step.settings)) for step in flow.steps.values()}
    return flow, steps, "\n".join(said)


def comes_before(flow, church, first: str, second: str) -> bool:
    return first in church.flows.ancestors(flow, second)


@pytest.mark.parametrize(
    "start, want, use, approve",
    [
        ("take-in", "summary topics subtitles picture video youtube podcast facebook website", "", True),
        ("take-in", "summary", "", False),
        ("take-in", "picture video youtube", "slide-designed", True),
        ("take-in", "picture", "grab-frame", False),
        ("import-youtube", "summary topics bounds website", "", False),
        ("import-youtube", "summary cut-recording level-audio subtitles youtube hide-stream website", "", True),
        ("import-podcast", "summary topics website", "", False),
        ("import-podcast", "summary picture subtitles video youtube website", "", False),
        ("import-archive", "summary topics picture video youtube podcast website", "", True),
        ("existing", "transcript summary topics website", "", False),
        ("existing", "picture wording", "", False),
        ("existing", "read-picture", "", False),
    ],
)
def test_every_draft_is_a_flow_the_kit_accepts(church, capsys, start, want, use, approve):
    flow, steps, _ = draft(church, start, want, use, approve)
    assert church.kit("flows", "write", capsys=capsys)[0] == 0
    assert (church.home / "flows" / "drafted.md").read_text(encoding="utf-8").count("```mermaid") == 1
    assert [e for e in church.check.check().errors] == []


def test_the_weekly_job(church):
    flow, steps, said = draft(church, "take-in", "summary topics subtitles picture video youtube podcast facebook website", approve=True)
    assert list(steps) == ["take-in", "transcribe", "read", "subtitles", "slide", "video", "posts", "approve", "youtube", "podcast", "facebook", "publish"]
    assert steps["slide"] == ("slide-plain", ["read"], {})  # after the reading, so it shows the tidied title
    assert steps["video"][1] == ["slide"]
    assert steps["posts"] == ("write-posts", ["read"], {"places": ["youtube", "podcast", "facebook"]})
    # Everything made is seen by the church before any of it goes out.
    assert steps["approve"] == ("pause", ["posts", "subtitles", "video"], {})
    assert all(steps[post][1] == ["approve"] for post in ("youtube", "podcast", "facebook"))
    assert steps["publish"] == ("push-to-github", ["facebook", "podcast", "youtube"], {})
    # Nobody may have given a title with the recording; the church sees the one written at the pause.
    assert steps["read"][2] == {"title_when_missing": "write"}
    assert "For the picture, slide-plain was chosen. It could also come from: grab-frame, slide-designed." in said


def test_with_no_pause_a_missing_title_waits_for_a_person(church):
    flow, steps, _ = draft(church, "take-in", "summary website")
    assert steps["read"][2] == {} and "waits here for one" in flow.steps["read"].note
    assert "approve" not in steps


def test_the_church_names_the_tool_where_there_is_a_choice(church):
    _, steps, said = draft(church, "take-in", "picture video", use="slide-designed")
    assert steps["slide"][0] == "slide-designed" and "was chosen" not in said
    _, steps, said = draft(church, "take-in", "picture", use="grab-frame")
    assert steps["frame"] == ("grab-frame", ["take-in"], {})


def test_a_use_that_changes_nothing_is_said(church):
    _, steps, said = draft(church, "take-in", "summary", use="grab-frame")
    assert "frame" not in steps
    assert "`--use grab-frame` changed nothing" in said and "add it to --want" in said


def test_a_live_stream_is_cut_levelled_posted_and_the_stream_hidden(church):
    flow, steps, said = draft(church, "import-youtube", "summary cut-recording level-audio subtitles youtube hide-stream website", approve=True)
    assert steps["read"][2] == {"whole_service": True}  # the reader finds where the sermon starts and ends
    assert steps["cut"] == ("cut-recording", ["read"], {})
    # Everything that works from the recording or the transcript works on what the cut leaves.
    for later in ("level", "subtitles", "posts", "youtube"):
        assert comes_before(flow, church, "cut", later), later
    assert comes_before(flow, church, "youtube", "hide") and comes_before(flow, church, "approve", "youtube")
    assert steps["publish"][1] == ["hide"]
    assert "takes video" not in said  # what came from YouTube is video already


def test_a_podcast_that_posts_video_too(church):
    _, steps, said = draft(church, "import-podcast", "summary video youtube website")
    assert "slide" not in steps
    assert "needs the sermon's picture, and import-podcast gives one only when it finds one" in said
    _, steps, said = draft(church, "import-podcast", "summary picture subtitles video youtube website")
    assert steps["slide"] == ("slide-plain", ["read"], {}) and steps["video"][1] == ["slide"]
    assert "so `slide-plain` was added to give every sermon one" in said
    assert steps["youtube"][1] == ["posts", "subtitles", "video"]


def test_audio_headed_for_a_place_that_takes_video_is_said(church):
    _, steps, said = draft(church, "import-archive", "summary youtube")
    assert "video" not in steps and "youtube takes video" in said and "add `video` to --want" in said


def test_filling_gaps_in_sermons_already_there(church):
    flow, steps, said = draft(church, "existing", "transcript summary topics website")
    assert list(flow.expects) == ["title", "date", "places"]
    assert list(steps) == ["fetch", "transcribe", "read", "publish"] and steps["fetch"][1] == []
    assert "kit join drafted --missing" in flow.starts
    assert said == ""


def test_a_website_with_nowhere_to_play_is_said(church):
    _, _, said = draft(church, "take-in", "summary website")
    assert "Nothing in this flow gives a sermon somewhere to play" in said


def test_a_pause_with_nothing_to_hold_back_is_not_added(church):
    _, steps, said = draft(church, "take-in", "summary", approve=True)
    assert "approve" not in steps and "No pause was added" in said


@pytest.mark.parametrize(
    "args, message",
    [
        (("weekly", "--from", "transcribe", "--want", "summary"), "transcribe does not begin a sermon. Tools that do:"),
        (("weekly", "--from", "take-in", "--want", "fame"), "'fame' is not something a flow can end with"),
        (("weekly", "--from", "take-in", "--want", "summary", "--use", "no-such-tool"), "There is no tool named 'no-such-tool'"),
        (("Weekly Job", "--from", "take-in", "--want", "summary"), "A flow's name is lower case words joined by hyphens"),
    ],
)
def test_what_cannot_be_planned_is_said_plainly(church, capsys, args, message):
    code, said = church.kit("plan", *args, "--print", capsys=capsys)
    assert code == 1 and message in said


def test_the_command_writes_the_flow_and_its_page_and_never_over_another(church, capsys):
    code, said = church.kit("plan", "weekly", "--from", "take-in", "--want", "summary", "picture", capsys=capsys)
    assert code == 0 and "wrote flows/weekly.toml and its page, flows/weekly.md" in said
    written = tomllib.loads((church.home / "flows" / "weekly.toml").read_text(encoding="utf-8"))
    assert written["title"] == "Weekly" and list(written["steps"]) == ["take-in", "transcribe", "read", "slide"]
    assert "weekly" in (church.home / "flows" / "README.md").read_text(encoding="utf-8")
    assert church.check.check().errors == []
    code, said = church.kit("plan", "weekly", "--from", "take-in", "--want", "summary", capsys=capsys)
    assert code == 1 and "flows/weekly.toml exists already" in said
    code, said = church.kit("plan", "weekly", "--from", "take-in", "--want", "summary", "--print", capsys=capsys)
    assert code == 0 and said.startswith('title = "Weekly"')  # printing writes nothing, so it is always allowed

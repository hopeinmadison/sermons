"""Running steps: code, an agent's job and its answer, starting sermons, and `go`.

The church here has tools of its own in its tools/ folder, which is also how a church
adds a tool the kit does not ship.
"""

import json

SLIDE = '''task = "make-a-slide"
kind = "program"
title = "Fake slide"
about = "Gives a made-up picture address."

[settings.host]
about = "Where pictures are kept."
default = "https://example.org"
'''
SLIDE_CODE = '''
def run(job):
    if job.record["title"] == "Broken":
        raise RuntimeError("the slide machine is on fire")
    return {"picture": {"url": f"{job.settings['host']}/{job.record['id']}.jpg"}}
'''
POSTS = '''task = "write-the-posts"
kind = "agent"
title = "Fake posts"
about = "Writes the posts."
'''
PUSH = '''task = "publish-the-data"
kind = "program"
title = "Fake push"
about = "Notes which sermons it was run for."
'''
PUSH_CODE = '''
from kit import ROOT

def run_all(job):
    job.mark_done()
    with open(ROOT / "pushed.txt", "a", encoding="utf-8") as log:
        log.write(" ".join(sorted(r["id"] for r in job.batch)) + "\\n")
    return {}
'''
BEGIN = '''task = "take-in-a-recording"
kind = "person"
title = "Fake hand-over"
about = "Begins a sermon from a name."

[takes.name]
about = "What to call the recording."
required = true

[takes.title]
about = "The sermon's title."
'''
BEGIN_CODE = '''
from kit import WORK

def start(job):
    folder = WORK / "_incoming"
    folder.mkdir(parents=True, exist_ok=True)
    file = folder / job.args["name"]
    file.write_bytes(b"sound")
    pieces = {"recording": {"file": str(file), "original": file.name, "kind": "audio"}, "date": "2026-03-08"}
    if job.args.get("title"):
        pieces["title"] = job.args["title"]
    return [{"match": {"original": file.name}, "pieces": pieces}]
'''
FLOW = '''title = "Test"

[steps.begin]
tool = "custom-fake-begin"

[steps.slide]
tool = "custom-fake-slide"
after = ["begin"]

[steps.posts]
tool = "custom-fake-posts"
after = ["begin"]

[steps.push]
tool = "custom-fake-push"
after = ["slide", "posts"]
'''


def set_up(church):
    church.own_tool("fake-slide", SLIDE, SLIDE_CODE)
    church.own_tool("fake-posts", POSTS, prompt="Write what $church posts with this sermon.")
    church.own_tool("fake-push", PUSH, PUSH_CODE)
    church.own_tool("fake-begin", BEGIN, BEGIN_CODE)
    return church.flow("test", FLOW)


def state(church, flow, sermon_id):
    return {s: w["state"] for s, w in church.flows.state(flow, church.records.read(sermon_id)).items()}


def test_a_church_can_add_tools_of_its_own(church, capsys):
    flow = set_up(church)
    assert church.flows.problems(flow) == []
    assert church.tools.get("custom-fake-slide").folder == church.home / "custom" / "tools" / "fake-slide"
    code, said = church.kit("tools", capsys=capsys)
    assert "custom-fake-slide" in said and "transcribe" in said  # the church's beside the kit's


def test_starting_a_sermon_checks_what_it_is_given(church, capsys):
    set_up(church)
    code, said = church.kit("start", "test", capsys=capsys)
    assert code != 0 and "needs --name" in said
    code, said = church.kit("start", "test", "--name", "a.mp3", "--colour", "red", capsys=capsys)
    assert code != 0 and "does not take 'colour'" in said
    assert church.records.every() == []


def test_a_sermon_with_no_title_gets_a_stand_in_id_until_it_has_one(church, capsys):
    flow = set_up(church)
    code, said = church.kit("start", "test", "--name", "sunday.mp3", capsys=capsys)
    assert code == 0
    (record,) = church.records.every()
    assert record["id"] == "2026-03-08-sermon" and record["flow"]["stand_in_id"] is True
    assert (church.home / "work" / record["id"] / "sunday.mp3").read_bytes() == b"sound"
    assert record["filled"]["recording"] == {"by": "person", "tool": "custom-fake-begin", "at": record["filled"]["recording"]["at"]}
    # The slide needs the title, so it is blocked; a person gives the title and the id settles.
    assert state(church, flow, record["id"])["slide"] == "blocked"
    code, said = church.kit("set", record["id"], "title", "The Good Shepherd", capsys=capsys)
    assert code == 0
    (record,) = church.records.every()
    assert record["id"] == "2026-03-08-the-good-shepherd" and "stand_in_id" not in record["flow"]
    assert (church.home / "work" / record["id"] / "sunday.mp3").exists()
    assert state(church, flow, record["id"])["slide"] == "ready"


def test_go_runs_code_and_leaves_the_agents_work_waiting(church, capsys):
    flow = set_up(church)
    church.kit("start", "test", "--name", "a.mp3", "--title", "The Good Shepherd", capsys=capsys)
    code, said = church.kit("go", capsys=capsys)
    sermon = "2026-03-08-the-good-shepherd"
    assert code == 0 and "ran 1 steps" in said and f"{sermon}  posts: the agent" in said
    record = church.records.read(sermon)
    assert record["picture"] == {"url": f"https://example.org/{sermon}.jpg"}
    assert record["filled"]["picture"]["tool"] == "custom-fake-slide"
    assert state(church, flow, sermon) == {"begin": "done", "slide": "done", "posts": "ready", "push": "waiting"}


def test_an_agents_job_and_its_answer(church, capsys):
    flow = set_up(church)
    church.kit("start", "test", "--name", "a.mp3", "--title", "The Good Shepherd", capsys=capsys)
    sermon = "2026-03-08-the-good-shepherd"
    code, said = church.kit("do", sermon, "posts", capsys=capsys)
    folder = church.home / "work" / sermon / "posts"
    job = (folder / "job.md").read_text(encoding="utf-8")
    assert "Waiting." in said
    assert "Write what Grace Chapel posts with this sermon." in job and "answer.json" in job and "`wording`" in job

    # An answer that does not fit the contract is refused, with the reason, and nothing is saved.
    (folder / "answer.json").write_text(json.dumps({"wording": {"youtube": {"title": 5}}, "summary": "x"}), encoding="utf-8")
    code, said = church.kit("do", sermon, "posts", capsys=capsys)
    assert code != 0 and "'summary' is not something" in said
    assert "places" not in church.records.read(sermon)

    # "Not found" for the one piece the step is there to give leaves the step to be done.
    (folder / "answer.json").write_text('{"wording": null}', encoding="utf-8")
    code, said = church.kit("do", sermon, "posts", capsys=capsys)
    assert code != 0 and "Not done" in said
    assert state(church, flow, sermon)["posts"] == "ready"

    church.kit("do", sermon, "posts", capsys=capsys)  # the job again
    (folder / "answer.json").write_text(json.dumps({"wording": {"youtube": {"title": "T", "words": "W"}}}), encoding="utf-8")
    code, said = church.kit("do", sermon, "posts", capsys=capsys)
    assert code == 0 and "wording: saved" in said
    record = church.records.read(sermon)
    assert record["places"]["youtube"] == {"title": "T", "words": "W"}
    assert record["filled"]["wording.youtube"]["by"] == "agent"
    assert state(church, flow, sermon)["posts"] == "done"
    assert not (folder / "answer.json").exists() and (folder / "accepted-answer.json").exists()

    # Asked again, the step is open until the new answer is in.
    code, said = church.kit("do", sermon, "posts", "--again", capsys=capsys)
    assert "Waiting." in said and state(church, flow, sermon)["posts"] == "ready"


def test_a_step_for_many_sermons_runs_once_for_all_that_are_ready(church, capsys):
    flow = set_up(church)
    for name, title in (("a.mp3", "One"), ("b.mp3", "Two"), ("c.mp3", "Three")):
        church.kit("start", "test", "--name", name, "--title", title, capsys=capsys)
    for sermon in ("2026-03-08-one", "2026-03-08-two"):  # the third sermon's posts are not written yet
        record = church.records.read(sermon)
        church.records.put(record, "wording", {"youtube": {"title": "T", "words": "W"}}, by="person")
        church.records.save(record)
    code, said = church.kit("go", capsys=capsys)
    assert code == 0 and "2 sermons: Fake push" in said
    assert (church.home / "pushed.txt").read_text(encoding="utf-8") == "2026-03-08-one 2026-03-08-two\n"
    assert state(church, flow, "2026-03-08-one")["push"] == "done"
    assert state(church, flow, "2026-03-08-three")["push"] == "waiting"
    code, said = church.kit("go", capsys=capsys)  # nothing new is ready, so nothing is pushed again
    assert "ran 0 steps" in said
    assert (church.home / "pushed.txt").read_text(encoding="utf-8").count("\n") == 1


def test_a_tool_that_fails_is_reported_and_the_rest_goes_on(church, capsys):
    flow = set_up(church)
    church.kit("start", "test", "--name", "a.mp3", "--title", "Broken", capsys=capsys)
    church.kit("start", "test", "--name", "b.mp3", "--title", "Fine", capsys=capsys)
    code, said = church.kit("go", capsys=capsys)
    assert code == 1 and "the slide machine is on fire" in said and "1 did not finish" in said
    assert state(church, flow, "2026-03-08-broken")["slide"] == "ready"
    assert state(church, flow, "2026-03-08-fine")["slide"] == "done"


def test_a_tool_run_by_itself_outside_any_flow(church, capsys):
    set_up(church)
    record = church.sermon()
    code, said = church.kit("use", "custom-fake-slide", record["id"], "--host", "https://pictures.example.org", capsys=capsys)
    assert code == 0
    record = church.records.read(record["id"])
    assert record["picture"]["url"].startswith("https://pictures.example.org/")
    assert "flow" not in record  # using a tool by hand puts the sermon on no flow


def test_hidden_sermons_are_left_out_of_what_is_next(church, capsys):
    set_up(church)
    church.kit("start", "test", "--name", "a.mp3", "--title", "One", capsys=capsys)
    code, said = church.kit("set", "2026-03-08-one", "hidden", "true", capsys=capsys)
    assert code == 0
    code, said = church.kit("next", capsys=capsys)
    assert "2026-03-08-one" not in said


def finish(church, capsys, name="a.mp3", title="The Good Shepherd"):
    """One sermon taken all the way through the test flow. Returns its id."""
    church.kit("start", "test", "--name", name, "--title", title, capsys=capsys)
    sermon = church.records.every()[-1]["id"]
    record = church.records.read(sermon)
    church.records.put(record, "wording", {"youtube": {"title": "T", "words": "W"}}, by="person")
    church.records.save(record)
    church.kit("go", capsys=capsys)
    return sermon


def test_a_sermon_that_has_finished_its_flow_stays_finished_when_the_flow_grows(church, capsys):
    flow = set_up(church)
    sermon = finish(church, capsys)
    assert church.records.read(sermon)["flow"]["finished"]  # noted when its last step was done

    # The church adds a step. It is not this sermon's to do: the sermon was already through.
    church.own_tool("fake-extra", POSTS.replace("Fake posts", "Fake extra"), prompt="Write more.")
    flow = church.flow("test", FLOW + '\n[steps.extra]\ntool = "custom-fake-extra"\nafter = ["push"]\n')
    where = church.flows.state(flow, church.records.read(sermon))
    assert where["extra"]["state"] == "skipped" and "had finished this flow" in where["extra"]["why"]
    code, said = church.kit("next", capsys=capsys)
    assert "Nothing is waiting" in said

    # A sermon begun after the change does get the new step.
    newer = finish(church, capsys, "b.mp3", "The Vine")
    assert state(church, flow, newer)["extra"] == "ready"

    # Joining the flow again is how the older sermon is put through the newer step.
    church.kit("join", "test", sermon, capsys=capsys)
    record = church.records.read(sermon)
    assert "finished" not in record["flow"]
    assert state(church, flow, sermon)["extra"] in ("ready", "waiting")


def test_a_step_done_again_on_a_finished_sermon_opens_only_that_step(church, capsys):
    flow = set_up(church)
    sermon = finish(church, capsys)
    code, said = church.kit("do", sermon, "posts", "--again", capsys=capsys)
    assert "Waiting." in said
    assert state(church, flow, sermon) == {"begin": "done", "slide": "done", "posts": "ready", "push": "done"}
    folder = church.home / "work" / sermon / "posts"
    (folder / "answer.json").write_text(json.dumps({"wording": {"facebook": {"title": "T2", "words": "W2"}}}), encoding="utf-8")
    code, said = church.kit("do", sermon, "posts", capsys=capsys)
    assert code == 0
    record = church.records.read(sermon)
    assert record["places"]["facebook"]["words"] == "W2" and record["flow"]["finished"]
    assert church.flows.finished(flow, record)


def test_a_push_that_fails_does_not_leave_the_sermon_marked_finished(church, capsys):
    set_up(church)
    church.own_tool("fake-push", PUSH, PUSH_CODE.replace("    return {}", "    job.unmark()\n    raise SystemExit('the network is down')"))
    church.kit("start", "test", "--name", "a.mp3", "--title", "One", capsys=capsys)
    record = church.records.read("2026-03-08-one")
    church.records.put(record, "wording", {"youtube": {"title": "T", "words": "W"}}, by="person")
    church.records.save(record)
    code, said = church.kit("go", capsys=capsys)
    assert code == 1 and "the network is down" in said
    record = church.records.read("2026-03-08-one")
    assert "finished" not in record["flow"] and "push" not in record["flow"]["steps"]

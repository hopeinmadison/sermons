"""Draft a flow from what a church wants at the end.

    uv run kit plan weekly --from take-in --want summary topics picture youtube podcast website

The church says how a sermon begins and what it should end with. For each thing wanted,
the planner finds the tool that gives it and walks back through what that tool's task
needs, until it reaches what the first step gives. Where more than one tool can give a
piece it picks one, says so, and says how to pick another (`--use`).

What it writes is a first draft of `flows/<name>.toml`, which is the church's from then
on: read its page, move steps, add pauses in the church's own words. `uv run kit check`
verifies whatever results.
"""

from __future__ import annotations

import json

from . import FLOWS, contracts, flows, tools

# Short names for the steps of the kit's own tools. Any other tool's step takes its name.
STEP_IDS = {
    "import-podcast": "import", "import-youtube": "import", "import-archive": "import",
    "fetch-recording": "fetch", "read-transcript": "read", "read-picture": "details",
    "slide-plain": "slide", "slide-designed": "slide", "grab-frame": "frame",
    "make-video": "video", "make-subtitles": "subtitles", "level-audio": "level",
    "cut-recording": "cut", "write-posts": "posts", "push-to-github": "publish",
    "post-youtube": "youtube", "post-podcast": "podcast", "post-facebook": "facebook",
    "hide-stream": "hide",
}
# Where several tools give a piece, the one a draft starts with. A church picks another
# with `--use`.
FIRST_CHOICE = {"picture": "slide-plain"}
VIDEO_PLACES = ("youtube", "facebook")
EXISTING = "existing"
HAS_ALREADY = ("title", "date", "places")  # what a sermon that is already in the data has


class Planner:
    def __init__(self, start: str, prefer: list[str]):
        self.steps: dict[str, dict] = {}  # id -> {"tool", "after", "with", "note", "pause"}
        self.gives: dict[str, str] = {}  # piece -> the step a sermon surely has it after
        self.expects: tuple[str, ...] = ()
        self.maybe: set[str] = set()  # pieces the first step gives only when they are there to be found
        self.prefer, self.said = prefer, []
        self.places: list[str] = []
        if start == EXISTING:
            self.expects = HAS_ALREADY
        else:
            tool = self.tool(start)
            if tool.contract.scope != "start":
                starters = ", ".join(t.name for t in tools.every().values() if t.contract and t.contract.scope == "start")
                raise SystemExit(f"{start} does not begin a sermon. Tools that do: {starters}. Or --from existing.")
            self.add(tool)

    # Finding tools -------------------------------------------------------------------

    def tool(self, name: str) -> tools.Tool:
        tool = tools.every().get(name)
        if tool is None or tool.contract is None:
            raise SystemExit(f"There is no tool named {name!r}. `uv run kit tools` lists them.")
        return tool

    def task_of(self, step_id: str) -> contracts.Task:
        return tools.get(self.steps[step_id]["tool"]).contract

    def has(self, piece: str) -> bool:
        have = {*self.expects, *self.gives}
        return piece in have or (piece == "plays_at" and "places" in have)

    def pool(self, piece: str, sure: bool = False) -> list[tools.Tool]:
        """The tools that can give a piece: the ones whose task always gives it, or, when
        there is none (and `sure` is not asked for), the ones that give it when they can."""
        found = [(task, tool) for task in contracts.tasks().values() if task.scope == "sermon" and piece in task.can_give
                 for tool in tools.for_task(task.name)]
        always = [tool for task, tool in found if piece in task.gives]
        return always if always or sure else [tool for _, tool in found]

    def choose(self, piece: str) -> tools.Tool:
        """The tool to give a piece nothing in the flow gives yet."""
        pool = self.pool(piece)
        title = contracts.pieces()[piece].title.lower()
        if not pool:
            raise SystemExit(f"No tool in the kit gives the {title} ({piece}). A tool of the church's own could: see docs/tools.md.")
        wanted = [t for t in pool if t.name in self.prefer]
        if wanted:
            return wanted[0]
        if len(pool) > 1:
            # The usual one first, then code before an agent: code costs nothing to run.
            pool.sort(key=lambda t: (t.name != FIRST_CHOICE.get(piece), t.kind != "program", t.name))
            others = ", ".join(t.name for t in pool[1:])
            self.said.append(f"For the {title}, {pool[0].name} was chosen. It could also come from: {others}. "
                             f"To use another, add `--use NAME`. `uv run kit tool NAME` says what each is best for.")
        return pool[0]

    # Building the graph --------------------------------------------------------------

    def need(self, piece: str) -> str | None:
        """Make sure something gives a piece; returns the step that does, if a step does."""
        if piece == "plays_at":
            piece = "places"
        if piece in self.gives:
            return self.gives[piece]
        if piece in self.expects:
            return None
        asked = [tool for tool in self.pool(piece) if tool.name in self.prefer]
        if asked:
            return self.add(asked[0])  # the church named the tool to give this
        # A step already in the flow that may give it comes first: reading the transcript
        # can give the title, and that costs nothing more.
        for step_id in self.steps:
            task = self.task_of(step_id)
            if piece in task.can_give and task.scope == "sermon":
                return step_id
        if piece in self.maybe:
            return next(iter(self.steps))  # the first step gives it when it can; no step is added to get it
        return self.add(self.choose(piece))

    def add(self, tool: tools.Tool, step_id: str = "") -> str:
        step_id = step_id or STEP_IDS.get(tool.name, tool.name)
        if step_id in self.steps:
            if self.steps[step_id]["tool"] == tool.name:
                return step_id
            step_id = tool.name
        task = tool.contract
        self.steps[step_id] = {"tool": tool.name, "after": [], "with": {}, "note": ""}
        for piece in task.needs:
            earlier = self.need(piece)
            if earlier:
                self.link(earlier, step_id)
        for piece in task.gives:
            self.gives.setdefault(piece, step_id)
        if task.scope == "start":
            self.maybe.update(task.may_give)
        return step_id

    def want(self, goal: str) -> None:
        if goal == "website":
            return  # handled last: the push comes after everything else
        every = tools.every()
        by_place = {t.place: t for t in every.values() if t.place and t.contract and t.contract.name == "post-to-a-place"}
        if goal in by_place:
            self.places.append(goal)
            self.add(by_place[goal])
        elif goal in every:
            self.add(self.tool(goal))
        elif goal in contracts.pieces():
            if goal in self.maybe and goal not in self.gives and self.pool(goal, sure=True):
                # The first step gives it only when it is there to be found, and the church
                # is counting on it: add the tool that gives it for every sermon.
                first = next(iter(self.steps.values()))["tool"]
                title = contracts.pieces()[goal].title.lower()
                step_id = self.add(self.choose(goal))
                self.said.append(f"{first} gives a sermon's {title} only when it finds one, so `{self.steps[step_id]['tool']}` was "
                                 f"added to give every sermon one. Take that step out to use only what {first} finds.")
                return
            step_id = self.need(goal)
            if step_id and goal not in self.task_of(step_id).gives:
                step = self.steps[step_id]  # a piece the task may give: this flow counts on it
                if goal == "bounds":
                    step["with"]["whole_service"] = True
        else:
            pieces = ", ".join(p.name for p in contracts.pieces().values() if p.kept != "derived")
            raise SystemExit(f"'{goal}' is not something a flow can end with. It can be a piece of sermon data ({pieces}), "
                             f"a place ({', '.join(by_place)}), a tool's name, or 'website'.")

    def link(self, before: str, after: str) -> bool:
        """Put one step after another, unless that would send the flow round in a loop."""
        if before == after or after in self.ancestors(before):
            return False
        if before not in self.steps[after]["after"]:
            self.steps[after]["after"].append(before)
        return True

    def ancestors(self, step_id: str) -> set[str]:
        seen: set[str] = set()
        todo = list(self.steps[step_id]["after"])
        while todo:
            one = todo.pop()
            if one not in seen:
                seen.add(one)
                todo += self.steps[one]["after"]
        return seen

    def settle(self, approve: bool, website: bool) -> None:
        """Order the steps that touch the same piece, add the pause and the push, and
        drop arrows that another arrow already implies."""
        # A step comes after every step that gives something it works from. What a task
        # needs is settled before what it merely uses, so the stronger claim wins where
        # two would loop. Places are left out: where a sermon is posted orders nothing.
        task = {step_id: self.task_of(step_id) for step_id in self.steps}
        for kind in ("needs", "uses"):
            for step_id in self.steps:
                for piece in getattr(task[step_id], kind):
                    for other_id in self.steps:
                        if task[other_id].scope == "sermon" and piece in task[other_id].can_give and piece != "places":
                            self.link(other_id, step_id)
        # A step that changes a piece (a cut, a levelling) comes before the other steps that
        # work from that piece, except the ones it depends on itself. The step that changes
        # the most goes first, so that the rest work on what it leaves: cut, then level.
        changers = sorted((i for i in self.steps if task[i].changes), key=lambda i: -len(task[i].changes))
        for changer in changers:
            changed = set(task[changer].changes) - {"places"}
            for step_id in self.steps:
                works_from = {*task[step_id].needs, *task[step_id].uses, *task[step_id].changes}
                if step_id != changer and changed & works_from:
                    self.link(changer, step_id)
        # Taking a posting down comes after everything that is posted.
        for step_id in self.steps:
            if task[step_id].name == "retire-a-posting":
                for other_id in self.steps:
                    if task[other_id].name == "post-to-a-place":
                        self.link(other_id, step_id)
        if "write-posts" in [s["tool"] for s in self.steps.values()] and self.places:
            self.steps[STEP_IDS["write-posts"]]["with"]["places"] = list(self.places)
        if "cut-recording" in [s["tool"] for s in self.steps.values()] and "read" in self.steps:
            self.steps["read"]["with"]["whole_service"] = True
        title_is_unsure = "title" in self.maybe and "title" not in self.gives
        if title_is_unsure and "read" in self.steps:
            if approve:
                self.steps["read"]["with"]["title_when_missing"] = "write"
                self.steps["read"]["note"] = ("When nobody gave a title with the recording, the reader writes one here, and the church sees it "
                                              "at the pause. To change it: `uv run kit set SERMON title \"...\"`.")
            else:
                self.steps["read"]["note"] = ("A recording handed over with no title waits here for one: `uv run kit set SERMON title \"...\"`. "
                                              "To have the reader write it instead, add `with = { title_when_missing = \"write\" }` and a pause for "
                                              "the church to see it.")
        outward = [i for i, s in self.steps.items() if self.task_of(i).name in ("post-to-a-place", "retire-a-posting")]
        if website:
            ends = [i for i in self.steps if not any(i in s["after"] for s in self.steps.values())]
            push = self.add(self.tool("push-to-github"))
            for step_id in [i for i in ends if i != push and self.task_of(i).scope != "start"] or list(self.steps)[:1]:
                self.link(step_id, push)
        if approve:
            gate = outward or ([STEP_IDS["push-to-github"]] if website else [])
            if not gate:
                self.said.append("No pause was added: nothing in this flow posts or pushes, so there is nothing for it to hold back.")
            else:
                behind = set(gate) | {d for g in gate for d in self.steps if g in self.ancestors(d)}
                before = [i for i in self.steps if i not in behind and self.task_of(i).scope != "start"]
                self.steps["approve"] = {"pause": "Someone from the church looks at what was made for this sermon and says it can go out.",
                                         "after": before or list(self.steps)[:1], "with": {}, "note": ""}
                for step_id in gate:
                    self.link("approve", step_id)
        for step_id, step in self.steps.items():  # drop arrows another arrow implies
            step["after"] = [a for a in step["after"]
                             if not any(a in self.ancestors(b) for b in step["after"] if b != a)]

    # Writing it down -----------------------------------------------------------------

    def ordered(self) -> list[str]:
        out: list[str] = []
        while len(out) < len(self.steps):
            for step_id, step in self.steps.items():
                if step_id not in out and all(a in out for a in step["after"]):
                    out.append(step_id)
                    break
            else:
                raise SystemExit("The plan went round in a loop. Please report this with the command you ran.")
        return out

    def text(self, name: str, start: str, goals: list[str]) -> str:
        if start == EXISTING:
            starts = (f"Run `uv run kit join {name} --missing PIECE ...` to put the sermons that lack something on this flow "
                      f"(or `--all` for every sermon). Then `uv run kit go` does every step code can do, and `uv run kit next` says what is left.")
        else:
            tool = self.tool(start)
            required = " ".join(f"--{key} ..." for key, spec in tool.takes.items() if spec.get("required"))
            first = (f"run `uv run kit start {name} {required}`. Then `uv run kit go`" if required
                     else f"run `uv run kit go --flow {name} --start`. It finds what is new and")
            starts = f"When there is a new sermon, {first} does every step code can do, and `uv run kit next` says what is left, and for whom."
        begins = "sermons already in the data" if start == EXISTING else f"`{start}`"
        lines = [
            f"title = {json.dumps(name.replace('-', ' ').capitalize())}",
            f"about = {json.dumps(f'Drafted by `kit plan`: it begins with {begins} and ends with {_words(goals)}. Say here, in a sentence, what this flow is for.')}",
            f"starts = {json.dumps(starts)}",
        ]
        if self.expects:
            lines.append(f"expects = {json.dumps(list(self.expects))}")
        for step_id in self.ordered():
            step = self.steps[step_id]
            lines += ["", f"[steps.{step_id}]"]
            lines.append(f"pause = {json.dumps(step['pause'])}" if step.get("pause") else f"tool = {json.dumps(step['tool'])}")
            if step["after"]:
                lines.append(f"after = {json.dumps(step['after'])}")
            if step["with"]:
                inside = ", ".join(f"{key} = {json.dumps(value)}" for key, value in step["with"].items())
                lines.append(f"with = {{ {inside} }}")
            if step["note"]:
                lines.append(f"note = {json.dumps(step['note'])}")
        return "\n".join(lines) + "\n"


def _words(names: list[str]) -> str:
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def draft(name: str, start: str, goals: list[str], prefer: list[str] | None = None, approve: bool = False) -> tuple[str, list[str]]:
    """The flow's text, and what the planner has to say about it."""
    planner = Planner(start, prefer or [])
    for goal in goals:
        planner.want(goal)
    planner.settle(approve, "website" in goals)
    said = list(planner.said)
    used = {step.get("tool") for step in planner.steps.values()}
    for name in prefer or []:
        planner.tool(name)  # stops with a plain message when there is no such tool
        if name not in used:
            said.append(f"`--use {name}` changed nothing: no step of this flow had a choice that {name} could fill. "
                        f"To have {name} as a step, add it to --want.")
    for piece in sorted(p for i in planner.steps if not planner.steps[i].get("pause") for p in planner.task_of(i).needs
                        if p in planner.maybe and p not in planner.gives and planner.pool(p, sure=True)):
        title = contracts.pieces()[piece].title.lower()
        first = next(iter(planner.steps.values()))["tool"]
        line = (f"A step of this flow needs the sermon's {title}, and {first} gives one only when it finds one. "
                f"A sermon without one waits there. Add `{piece}` to --want to have one made for every sermon.")
        if line not in said:
            said.append(line)
    takes_video = [g for g in goals if g in VIDEO_PLACES]
    if takes_video and "video" not in planner.gives and start != "import-youtube":  # what YouTube holds is video already
        said.append(f"{_words(takes_video)} {'takes' if len(takes_video) == 1 else 'take'} video. If the church records audio only, add `video` to --want, "
                    "so a video is made from the audio and the sermon's picture.")
    if "website" in goals and not planner.has("places"):
        said.append("Nothing in this flow gives a sermon somewhere to play, and the website shows a sermon only once it has a "
                    "title, a date and somewhere to play. Add a place it is posted to (such as `youtube` or `podcast`).")
    return planner.text(name, start, goals), said


def main(args) -> int:
    if not flows.NAME.fullmatch(args.name):
        raise SystemExit("A flow's name is lower case words joined by hyphens, such as weekly.")
    path = FLOWS / f"{args.name}.toml"
    if path.exists() and not args.show:
        raise SystemExit(f"flows/{args.name}.toml exists already. Choose another name, or edit that file.")
    text, said = draft(args.name, args.start, args.want, args.use, args.approve)
    if args.show:
        print(text)
    else:
        FLOWS.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        tools.every.cache_clear()
        problems = flows.problems(flows.load(path))
        flows.write_pages()
        print(f"wrote flows/{args.name}.toml and its page, flows/{args.name}.md. Read the page, then edit the flow until it is the church's job.")
        for problem in problems:
            print(f"  to fix: {problem}")
        for line in flows.unready(flows.load(path)):
            print(f"  set-up: {line}")
    for line in said:
        print(f"  note: {line}")
    return 0

"""Flows: a church's job, written down as a graph.

A flow is flows/<name>.toml. Each step names the tool that does it (or is a pause, in
the church's own words) and the steps it comes after. The file is the job itself: an
agent reads it and follows it, and code reads it with no thinking at all, to check it,
to say what is next for a sermon, to run the steps that are programs, and to draw it.

The kit writes flows/<name>.md (a picture and each step in words) and flows/README.md
from the .toml files. Nobody edits those by hand.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from . import FLOWS, ROOT
from . import contracts, records, tools
from .settings import ConfigError

NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
WRITTEN = "<!-- Written by `uv run kit flows write` from {source}. Do not edit this page: change the .toml and run that again. -->"


@dataclass
class Step:
    id: str
    tool: str = ""
    pause: str = ""
    after: tuple[str, ...] = ()
    gives: tuple[str, ...] | None = None
    settings: dict = field(default_factory=dict)
    note: str = ""

    @property
    def is_pause(self) -> bool:
        return bool(self.pause)


@dataclass
class Flow:
    name: str
    path: Path
    title: str
    about: str = ""
    starts: str = ""
    expects: tuple[str, ...] = ()
    steps: dict[str, Step] = field(default_factory=dict)
    problems: list[str] = field(default_factory=list)


def load(path: Path) -> Flow:
    name = path.stem
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as err:
        return Flow(name, path, name, problems=[f"cannot be read as TOML ({err})."])
    flow = Flow(name, path, raw.get("title") or name, raw.get("about", ""), raw.get("starts", ""),
                tuple(raw.get("expects", [])))
    if not NAME.fullmatch(name):
        flow.problems.append("its file name should be lower case words joined by hyphens, such as weekly.toml.")
    if not raw.get("title"):
        flow.problems.append("missing 'title'.")
    for key in raw:
        if key not in ("title", "about", "starts", "expects", "steps"):
            flow.problems.append(f"unknown key '{key}'. A flow has title, about, starts, expects and [steps.<id>].")
    for step_id, body in (raw.get("steps") or {}).items():
        if not isinstance(body, dict):
            flow.problems.append(f"step '{step_id}' should be a table: [steps.{step_id}].")
            continue
        for key in body:
            if key not in ("tool", "pause", "after", "gives", "with", "note"):
                flow.problems.append(f"step '{step_id}': unknown key '{key}'. A step has tool or pause, after, gives, with and note.")
        after = body.get("after", [])
        flow.steps[step_id] = Step(
            id=step_id, tool=body.get("tool", ""), pause=body.get("pause", ""),
            after=tuple([after] if isinstance(after, str) else after),
            gives=tuple(body["gives"]) if "gives" in body else None,
            settings=dict(body.get("with", {})), note=body.get("note", ""),
        )
    return flow


def every(folder: Path | None = None) -> dict[str, Flow]:
    folder = folder or FLOWS
    return {p.stem: load(p) for p in sorted(folder.glob("*.toml"))} if folder.is_dir() else {}


def get(name: str) -> Flow:
    found = every().get(name)
    if found is None:
        known = ", ".join(every()) or "none yet"
        raise ConfigError(f"there is no flow named {name!r}. This church's flows: {known}.", "flows")
    return found


# What a step is ----------------------------------------------------------------------


def tool_of(step: Step) -> tools.Tool | None:
    return tools.every().get(step.tool) if step.tool else None


def gives(step: Step) -> tuple[str, ...]:
    """The pieces a step is asked for: the ones it names, or all its task can give."""
    tool = tool_of(step)
    if tool is None or tool.contract is None:
        return ()
    return step.gives if step.gives is not None else tool.contract.can_give


def sure(step: Step) -> tuple[str, ...]:
    """The pieces a sermon has once the step is done: the ones it names, or the ones its
    task always gives. These decide whether a sermon already has what the step is for."""
    tool = tool_of(step)
    if tool is None or tool.contract is None:
        return ()
    return step.gives if step.gives is not None else tool.contract.gives


def changes(step: Step) -> tuple[str, ...]:
    tool = tool_of(step)
    return tool.contract.changes if tool and tool.contract else ()


def settings(step: Step) -> dict:
    tool = tool_of(step)
    return tools.settings_for(tool, step.settings) if tool else {}


def doer(step: Step) -> str:
    """Who does a step: "person", "agent" or "code"."""
    if step.is_pause:
        return "person"
    tool = tool_of(step)
    if tool is None:
        return "code"
    if tool.kind == "agent":
        return "agent" if settings(step).get("answered_by", "agent") == "agent" else "code"
    return "person" if tool.kind == "person" else "code"


def ancestors(flow: Flow, step_id: str) -> list[str]:
    seen: list[str] = []
    todo = list(flow.steps[step_id].after)
    while todo:
        current = todo.pop()
        if current in seen or current not in flow.steps:
            continue
        seen.append(current)
        todo += flow.steps[current].after
    return seen


def order(flow: Flow) -> list[Step]:
    """The steps with every step after the ones it depends on, otherwise as written."""
    done: list[str] = []
    left = list(flow.steps)
    while left:
        ready = [s for s in left if all(a in done or a not in flow.steps for a in flow.steps[s].after)]
        if not ready:
            return [flow.steps[s] for s in done + left]  # a loop; problems() reports it
        done.append(ready[0])
        left.remove(ready[0])
    return [flow.steps[s] for s in done]


# Checking a flow ---------------------------------------------------------------------


def problems(flow: Flow) -> list[str]:
    """Everything that would stop this flow being the job it claims to be."""
    out = list(flow.problems)
    known_pieces = contracts.pieces()
    for piece in flow.expects:
        if piece not in known_pieces:
            out.append(f"'expects' names {piece!r}, which is not a piece of sermon data.")
    if not flow.steps:
        out.append("has no steps.")
    for step in flow.steps.values():
        where = f"step '{step.id}'"
        if not NAME.fullmatch(step.id):
            out.append(f"{where}: a step's id is lower case words joined by hyphens.")
        if bool(step.tool) == bool(step.pause):
            out.append(f"{where}: needs either 'tool' or 'pause', and not both.")
            continue
        for earlier in step.after:
            if earlier not in flow.steps:
                out.append(f"{where}: comes after '{earlier}', which is not a step in this flow.")
        if step.is_pause:
            if not step.after:
                out.append(f"{where}: a pause holds back what comes after something, so it needs 'after'.")
            continue
        tool = tool_of(step)
        if tool is None:
            out.append(f"{where}: names the tool {step.tool!r}, which does not exist. `uv run kit tools` lists them.")
            continue
        out += [f"{where}: its tool {tool.name}: {p}" for p in tool.problems]
        if tool.contract is None:
            continue
        task = tool.contract
        out += tools.settings_problems(tool, step.settings, f"{where}, 'with'")
        for piece in step.gives or ():
            if piece not in task.can_give:
                out.append(f"{where}: asks for {piece!r}, which {task.title!r} does not give. It gives: {', '.join(task.can_give)}.")
        if task.scope == "start" and step.after:
            out.append(f"{where}: {tool.name} begins a sermon's record, so it cannot come after another step.")
    if any(a == s.id or s.id in ancestors(flow, a) for s in flow.steps.values() for a in s.after if a in flow.steps):
        out.append("its steps go round in a loop: some step comes after itself.")
        return out
    for step in flow.steps.values():
        tool = tool_of(step)
        if tool is None or tool.contract is None:
            continue
        have = set(flow.expects)
        for earlier in ancestors(flow, step.id):
            have.update(gives(flow.steps[earlier]))
            have.update(changes(flow.steps[earlier]))
        if "places" in have:
            have.add("plays_at")
        for piece in tool.contract.needs:
            if piece not in have:
                ways = ", ".join(sorted({t.name for task in contracts.givers(piece) for t in tools.for_task(task.name)})) or "nothing in the kit yet"
                out.append(
                    f"step '{step.id}': {tool.name} needs the {known_pieces[piece].title.lower()} ({piece}), and no step before it gives that. "
                    f"Tools that give it: {ways}. Or list it in 'expects' if a sermon already has it when it joins."
                )
    return out


def unready(flow: Flow) -> list[str]:
    """Set-up that is still to be done before the flow can run, one line each."""
    out = []
    for step in flow.steps.values():
        tool = tool_of(step)
        if tool is None:
            continue
        for item in tools.setup_state(tool, step.settings):
            if item["done"] is False:
                out.append(f"step '{step.id}' cannot run yet ({tool.name}): {item['what'].rstrip('.')}. {item['how']}")
            elif not item["done"]:
                name = item["check"].partition(":")[2]
                out.append(f"step '{step.id}' is still to be confirmed ({tool.name}): {item['what'].rstrip('.')}. "
                           f"When it is so, write `{name} = true` under [setup] in config/{tool.name}.toml.")
    return list(dict.fromkeys(out))


# Where a sermon is in its flow -------------------------------------------------------


def ledger(record: dict) -> dict:
    return (record.get("flow") or {}).get("steps", {})


def state(flow: Flow, record: dict) -> dict[str, dict]:
    """For each step, where this sermon stands: {"state": "done" | "skipped" | "ready" |
    "waiting" | "blocked", "why": words}.

    A step is skipped when the sermon already has what it is for, unless an earlier step
    of the flow gives the same piece (then this one is there to better it). A step that
    only fetches or makes a working file is skipped when nothing after it still needs
    doing: there is no call to download a recording for a sermon that has its transcript.

    A sermon that has finished its flow stays finished (see `close`). A step added to the
    flow afterwards is not its to do, so changing a church's job never reaches back into
    the sermons already through it. Only a step someone asks to be done again is open."""
    done = ledger(record)
    over = closed(record)
    out: dict[str, dict] = {}
    for step in order(flow):
        again = "again" in done.get(step.id, {})  # asked to be done again, and not yet done
        if over and not again and step.id not in done:
            out[step.id] = {"state": "skipped", "why": "the sermon had finished this flow without it"}
            continue
        if step.id in done and not again:
            entry = done[step.id]
            if step.is_pause and not over:
                later = [a for a in ancestors(flow, step.id) if done.get(a, {}).get("at", "") > entry.get("at", "")]
                if later:
                    out[step.id] = {"state": "ready", "why": f"'{later[0]}' was done again after this was passed, so it needs passing again"}
                    continue
            out[step.id] = {"state": "done", "why": ""}
            continue
        tool = tool_of(step)
        waiting_on = [a for a in step.after if out.get(a, {}).get("state") not in ("done", "skipped")]
        if step.is_pause:
            out[step.id] = ({"state": "waiting", "why": f"after {', '.join(waiting_on)}"} if waiting_on
                            else {"state": "ready", "why": step.pause})
            continue
        if tool is None or tool.contract is None:
            out[step.id] = {"state": "blocked", "why": f"the tool {step.tool!r} cannot be used"}
            continue
        task, values = tool.contract, settings(step)
        wanted = sure(step)
        # A step that gives what an earlier step of this flow also gives is there to
        # better it (a slide after a grabbed frame), so having the piece does not skip it.
        betters = any(p in gives(flow.steps[a]) for a in ancestors(flow, step.id) for p in wanted)
        if (task.scope == "sermon" and wanted and not betters and not again
                and all(records.has(record, p, values) for p in wanted)):
            out[step.id] = {"state": "skipped", "why": "the sermon already has what this gives"}
            continue
        if task.scope == "start":
            out[step.id] = {"state": "done", "why": "the sermon's record exists"}
            continue
        if waiting_on:
            out[step.id] = {"state": "waiting", "why": f"after {', '.join(waiting_on)}"}
            continue
        missing = [p for p in task.needs if not records.has(record, p, values)]
        unset = tools.lacking(tool, step.settings)
        if missing:
            names = ", ".join(contracts.pieces()[p].title.lower() for p in missing)
            out[step.id] = {"state": "blocked", "why": f"needs the {names}, which this sermon does not have"}
        elif unset:
            out[step.id] = {"state": "blocked", "why": f"{tool.name} is not set up. {unset[0]}"}
        else:
            out[step.id] = {"state": "ready", "why": "asked to be done again" if again else ""}
    # A step that gives only working files (a recording, subtitles) is a means to the
    # steps after it. When those are all done or skipped, it has nothing left to do.
    kept = contracts.pieces()
    for step in reversed(order(flow)):
        if out[step.id]["state"] in ("done", "skipped") or step.is_pause or "again" in done.get(step.id, {}):
            continue
        tool = tool_of(step)
        asked = gives(step)
        if tool is None or tool.contract is None or tool.contract.scope != "sermon" or not asked:
            continue
        if any(kept[p].kept != "work" for p in asked) or tool.contract.changes:
            continue
        after_it = [s.id for s in flow.steps.values() if step.id in s.after]
        if after_it and all(out[s]["state"] in ("done", "skipped") for s in after_it):
            out[step.id] = {"state": "skipped", "why": "nothing after it still needs doing"}
    return out


def finished(flow: Flow, record: dict) -> bool:
    return all(s["state"] in ("done", "skipped") for s in state(flow, record).values())


def closed(record: dict) -> bool:
    """True when the sermon has been noted as having finished its flow."""
    return bool((record.get("flow") or {}).get("finished"))


def close(flow: Flow, record: dict) -> bool:
    """Note on a sermon that it has finished its flow, the first time it has. Returns
    True when the note was added; the caller saves the record. `uv run kit join` takes the
    note away again, which is how an old sermon is put through a flow's newer steps."""
    held = record.get("flow") or {}
    if held.get("name") != flow.name or held.get("finished") or not finished(flow, record):
        return False
    held["finished"] = records.now()
    return True


# Drawing a flow ----------------------------------------------------------------------

_DOERS = {"code": "code", "agent": "the agent", "person": "a person"}


def _label(step: Step) -> str:
    if step.is_pause:
        first = step.pause.strip().split(". ")[0].rstrip(".")
        return "Pause: " + (first if len(first) <= 60 else first[:57].rstrip() + "...")
    tool = tool_of(step)
    return tool.title if tool else step.tool


def _words(names) -> str:
    known = contracts.pieces()
    return ", ".join(known[n].title.lower() if n in known else n for n in names) or "nothing"


def page(flow: Flow) -> str:
    """The flow as a page for a person or an agent: the graph, then each step in words."""
    steps = order(flow)
    lines = [WRITTEN.format(source=flow.path.name), "", f"# {flow.title}", ""]
    if flow.about:
        lines += [flow.about.strip(), ""]
    if flow.starts:
        lines += [f"**What starts it:** {flow.starts.strip()}", ""]
    if flow.expects:
        lines += [f"**A sermon joins this flow already having:** {_words(flow.expects)}.", ""]
    lines += ["```mermaid", "flowchart TD"]
    node = lambda step_id: step_id.replace("-", "_")
    for step in steps:
        text = _label(step).replace('"', "'")
        shape = f'{{{{"{text}"}}}}' if step.is_pause else f'["{text}"]'
        lines.append(f"  {node(step.id)}{shape}:::{doer(step)}")
    for step in steps:
        lines += [f"  {node(a)} --> {node(step.id)}" for a in step.after if a in flow.steps]
    lines += [
        "  classDef code fill:#dbeafe,stroke:#2563eb,color:#0f172a",
        "  classDef agent fill:#fef3c7,stroke:#d97706,color:#0f172a",
        "  classDef person fill:#d1fae5,stroke:#059669,color:#0f172a",
        "```",
        "",
        "Blue steps are done by code. Yellow steps are done by the agent. Green steps wait for a person.",
        "",
        "## The steps",
        "",
    ]
    for number, step in enumerate(steps, 1):
        tool = tool_of(step)
        lines.append(f"### {number}. {_label(step)}")
        lines.append("")
        if step.is_pause:
            lines += [step.pause.strip(), "", "- **Who:** a person. Nothing after this step happens until someone records that it is done."]
        elif tool is None:
            lines.append(f"- **Tool:** `{step.tool}`, which does not exist.")
        else:
            task = tool.contract
            who = {"code": "code runs it", "agent": "the agent does it, following the tool's description",
                   "person": "a person hands something over, and the kit files it"}[doer(step)]
            if tool.kind == "agent" and doer(step) == "code":
                who = f"code runs it, asking {settings(step).get('answered_by')}"
            lines.append(f"- **Tool:** `{tool.name}`. {tool.about.strip()}")
            lines.append(f"- **Who:** {who}.")
            if task:
                needs = _words(task.needs) + (f" (and uses, when there: {_words(task.uses)})" if task.uses else "")
                asked = gives(step)
                always = [p for p in asked if p in task.gives or step.gives is not None]
                found = [p for p in asked if p not in always]
                lines.append(f"- **Needs:** {needs}.")
                if always:
                    lines.append(f"- **Gives:** {_words(always)}.")
                if found:
                    lines.append(f"- **Gives when it is there to be found:** {_words(found)}.")
                if task.changes:
                    lines.append(f"- **Changes:** {_words(task.changes)}.")
            if step.settings:
                shown = ", ".join(f"`{k}` = `{v}`" for k, v in step.settings.items())
                lines.append(f"- **Set for this step:** {shown}.")
        if step.after:
            lines.append(f"- **Comes after:** {', '.join(_label(flow.steps[a]) for a in step.after if a in flow.steps)}.")
        if step.note:
            lines += ["", step.note.strip()]
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def readme(folder: Path | None = None) -> str:
    folder = folder or FLOWS
    found = every(folder)
    lines = [WRITTEN.format(source="the .toml files in this folder"), "", "# This church's flows", ""]
    if found:
        lines += ["A flow is the church's job for a sermon, written down as steps. Each has a page with a picture of it.", ""]
        lines += ["| Flow | What it is |", "| --- | --- |"]
        lines += [f"| [{f.title}]({f.name}.md) | {' '.join(f.about.split())} |" for f in found.values()]
    else:
        lines += ["There are no flows here yet."]
    lines += ["", "Examples that come with the kit are in [`examples/`](examples/README.md). Copy one into this folder and "
              "make it yours, or write one from nothing. `docs/flows.md` says how."]
    return "\n".join(lines) + "\n"


def examples_readme(folder: Path) -> str:
    found = every(folder)
    lines = [WRITTEN.format(source="the .toml files in this folder"), "", "# Example flows", "",
             "Starting points that come with the kit. To use one, copy its `.toml` file into `flows/`, change it to fit "
             "the church, and run `uv run kit flows write`. Each has a page with a picture of it.", "",
             "| Example | What it is |", "| --- | --- |"]
    lines += [f"| [{f.title}]({f.name}.md) | {' '.join(f.about.split())} |" for f in found.values()]
    return "\n".join(lines) + "\n"


def pages(folder: Path | None = None) -> dict[Path, str]:
    """Every page the kit writes for the flows folder, with what each should hold."""
    folder = folder or FLOWS
    if not folder.is_dir():
        return {}
    out = {folder / "README.md": readme(folder)}
    if every(folder / "examples"):
        out[folder / "examples" / "README.md"] = examples_readme(folder / "examples")
    for flow in [*every(folder).values(), *every(folder / "examples").values()]:
        out[flow.path.with_suffix(".md")] = page(flow)
    return out


def stale(folder: Path | None = None) -> list[Path]:
    """Pages that are missing or no longer match their .toml."""
    out = []
    for path, text in pages(folder).items():
        if not path.exists() or path.read_text(encoding="utf-8").replace("\r\n", "\n") != text:
            out.append(path)
    return out


def write_pages(folder: Path | None = None) -> list[Path]:
    wanted = pages(folder)
    written = [path for path in stale(folder)]
    for path in written:
        path.write_text(wanted[path], encoding="utf-8", newline="\n")
    return written


def name_of(path: Path) -> str:
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)

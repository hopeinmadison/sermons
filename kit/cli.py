"""The kit's commands. Run them from the top of the church's folder:

    uv run kit check                  check the settings, the data, the tools and the flows
    uv run kit build                  build the website into dist/
    uv run kit flows                  list the church's flows and whether each is ready
    uv run kit flows write            write each flow's page, and flows/README.md
    uv run kit start FLOW ...         begin sermons on a flow (take in a recording, or import)
    uv run kit next [SERMON]          what is next, and who does it
    uv run kit go [SERMON]            do every next step that code can do
    uv run kit do SERMON STEP         do one step; for an agent's step, get the job or hand in the answer
    uv run kit pass SERMON STEP       record that a pause has happened
    uv run kit set SERMON PIECE VALUE a person's word for one piece of a sermon
    uv run kit unset SERMON PIECE     take a piece off a sermon, so that it can be filled again
    uv run kit show SERMON            what a sermon has
    uv run kit join FLOW SERMON...    put sermons that already exist on a flow
    uv run kit use TOOL SERMON        run one tool on one sermon, outside any flow
    uv run kit tools                  every tool, and whether it is set up
    uv run kit tool NAME              one tool: what it does, its settings in force, its set-up
    uv run kit tasks | pieces         the contracts
    uv run kit plan ...               draft a flow from what the church wants
    uv run kit migrate                bring a church from the earlier layout to this one
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import DATA, FLOWS, ROOT
from . import contracts, flows, records, runner, tools
from .settings import ConfigError


def _sermon(text: str) -> dict:
    """A sermon by its id, by the only id that contains the text, or "latest"."""
    everything = records.every()
    if text == "latest":
        if not everything:
            raise SystemExit("There are no sermons yet.")
        return max(everything, key=records.sort_key)
    exact = [r for r in everything if r["id"] == text]
    close = exact or [r for r in everything if text in r["id"]]
    if len(close) == 1:
        return close[0]
    if not close:
        raise SystemExit(f"No sermon's id contains {text!r}.")
    raise SystemExit(f"{len(close)} sermons match {text!r}: " + ", ".join(r["id"] for r in close[:8]))


def _flow_of(record: dict, name: str | None = None) -> flows.Flow:
    name = name or (record.get("flow") or {}).get("name")
    if not name:
        raise SystemExit(f"{record['id']} is not on a flow. Put it on one with `uv run kit join FLOW {record['id']}`.")
    return flows.get(name)


def _pairs(items: list[str]) -> dict:
    """`--key value` and `key=value` words as a dict. A value that reads as JSON is taken
    as JSON, so numbers, true/false and lists work."""
    out, key = {}, None
    for item in items:
        if key is not None:
            out[key], key = item, None
        elif item.startswith("--") and "=" in item:
            name, _, value = item[2:].partition("=")
            out[name.replace("-", "_")] = value
        elif item.startswith("--"):
            key = item[2:].replace("-", "_")
        elif "=" in item:
            name, _, value = item.partition("=")
            out[name.replace("-", "_")] = value
        else:
            raise SystemExit(f"Don't know what to do with {item!r}. Give settings as --name value.")
    if key is not None:
        out[key] = True
    for name, value in out.items():
        if isinstance(value, str):
            try:
                out[name] = json.loads(value)
            except json.JSONDecodeError:
                pass
    return out


def _print_result(result: dict) -> int:
    for note in result["notes"]:
        print(f"  {note}")
    print({"done": "Done.", "waiting": "Waiting.", "refused": "Refused: the answer does not fit the task's contract. Nothing was saved.",
           "failed": "Failed.", "not ready": "Not ready."}[result["state"]])
    return 0 if result["state"] in ("done", "waiting") else 1


# Commands ----------------------------------------------------------------------------


def cmd_check(args) -> int:
    from . import check

    return check.main()


def cmd_build(args) -> int:
    from . import products

    # The website first: it empties dist/, and anything else is built into it.
    names = [args.product] if args.product else sorted(products.every(), key=lambda n: n != "sermon-index")
    for name in names:
        products.build(name, base=args.base, search=not args.no_pagefind)
    return 0


def cmd_products(args) -> int:
    from . import products

    for product in products.every().values():
        state = "has problems" if product.problems else "set up" if tools.ready(product) else "needs set-up"
        print(f"{product.name:24} {state:13} {product.title}")
    return 0


def cmd_checks(args) -> int:
    from . import rules

    if not rules.every():
        print("This church has no checks of its own. One is a file in custom/checks/. See docs/custom.md.")
    for rule in rules.every().values():
        state = "has problems" if rule.problems else rule.level
        print(f"{rule.name:28} {state:13} {rule.title}")
        for problem in rule.problems:
            print(f"    {problem}")
    return 0


def cmd_migrate(args) -> int:
    from . import migrate

    return migrate.main(dry_run=args.dry_run)


def cmd_pieces(args) -> int:
    wide = max(12, *(len(name) for name in contracts.pieces()))
    for piece in contracts.pieces().values():
        print(f"{piece.name:{wide}} {piece.about}")
        if args.schema:
            print(f"{'':{wide}} {json.dumps(piece.schema, ensure_ascii=False)}")
    return 0


def cmd_tasks(args) -> int:
    known = contracts.tasks()
    if args.name:
        if args.name not in known:
            raise SystemExit(f"There is no task named {args.name!r}. `uv run kit tasks` lists them.")
        task = known[args.name]
        if args.schema:
            print(json.dumps({"input": contracts.task_schema(task, "input"), "output": contracts.task_schema(task, "output")},
                             ensure_ascii=False, indent=1))
            return 0
        print(f"{task.title} ({task.name})\n{task.about}")
        for label, group in (("needs", task.needs), ("uses when there", task.uses), ("always gives", task.gives),
                             ("gives when found", task.may_give), ("changes", task.changes)):
            print(f"  {label}: {', '.join(group) or 'nothing'}")
        print(f"  tools: {', '.join(t.name for t in tools.for_task(task.name)) or 'none yet'}")
        return 0
    for task in known.values():
        names = ", ".join(t.name for t in tools.for_task(task.name)) or "no tool yet"
        print(f"{task.name:30} {task.title}  [{names}]")
    return 0


def cmd_tools(args) -> int:
    for tool in tools.every().values():
        state = "has problems" if tool.problems else "set up" if tools.ready(tool) else "needs set-up"
        print(f"{tool.name:24} {tool.kind:8} {state:13} {tool.title}")
    return 0


def cmd_tool(args) -> int:
    from . import products

    if args.name in products.every():
        tool, task = products.get(args.name), None
        if args.prompt:
            raise SystemExit(f"{tool.name} is a product, and has no prompt.")
        print(f"{tool.title} ({tool.name})\n{tool.about}\n")
        print(f"A product: it reads the sermon data and never changes it.    In: {tool.where}/")
        print(f"Reads: {', '.join(tool.reads) or 'nothing declared'}")
    else:
        tool = tools.get(args.name)
        task = tool.contract
        if args.prompt:
            if tool.kind != "agent":
                raise SystemExit(f"{tool.name} is not done by an agent, so it has no prompt.")
            print(tools.prompt(tool).rstrip())
            more = str(tools.settings_for(tool).get("instructions") or "").strip()
            if more:
                print(f"\n### For this church\n\n{more}")
            return 0
        print(f"{tool.title} ({tool.name})\n{tool.about}\n")
        print(f"Fulfils: {task.title if task else tool.task}    Kind: {tool.kind}    In: {tool.where}/")
    for label, value in (("Works best", tool.best), ("Cost", tool.cost)):
        print(f"{label}: {value}")
    for problem in tool.problems:
        print(f"PROBLEM: {problem}")
    values = tools.settings_for(tool)
    own = tools.config(tool.name)
    if tool.settings:
        print("\nSettings in force:")
        for key, spec in tool.settings.items():
            source = f"config/{tool.name}.toml" if key in own else "the tool's default"
            need = "  (must come from the church)" if spec.get("required") else ""
            print(f"  {key} = {json.dumps(values.get(key), ensure_ascii=False)}   [{source}]{need}\n      {spec['about']}")
    items = tools.setup_state(tool)
    if items:
        print("\nSet-up:")
        for item in items:
            mark = {True: "done", False: "TO DO", None: "TO CONFIRM"}[item["done"]]
            print(f"  [{mark}] {item['what']}")
            if not item["done"] and item.get("how"):
                print(f"      {item['how']}")
            if item["done"] is None:
                key = item["check"].partition(":")[2]
                print(f"      When it is so, write `{key} = true` under [setup] in config/{tool.name}.toml.")
    if tool.kind == "agent":
        path = tools.prompt_path(tool)
        own = path.parent.name == "config"
        print("\nWhat the agent is asked (`uv run kit tool " + tool.name + " --prompt` prints it):")
        print(f"  The prompt: {'the church\'s own, config/' + path.name + ', in place of the tool\'s' if own else 'the tool\'s, ' + tool.where + '/prompt.md'}")
        print(f"  Settings written into it: {', '.join(tools.blanks(tool)) or 'none'}")
        print(f"  Added after it (the setting `instructions`): {'yes' if str(values.get('instructions') or '').strip() else 'nothing'}")
    return 0


def cmd_flows(args) -> int:
    if args.action == "write":
        written = flows.write_pages()
        for path in written:
            print(f"wrote {flows.name_of(path)}")
        print(f"{len(written)} pages written." if written else "Every page already matches its flow.")
        return 0
    found = flows.every()
    if not found:
        print("This church has no flows yet. Examples are in flows/examples/. See docs/flows.md.")
    for flow in found.values():
        bad, waiting = flows.problems(flow), flows.unready(flow)
        state = "has problems" if bad else "needs set-up" if waiting else "ready"
        print(f"{flow.name:20} {state:13} {flow.title}  ({len(runner.on_flow(flow))} sermons on it)")
        for line in bad + ([] if bad else waiting):
            print(f"    {line}")
    return 0


def cmd_start(args) -> int:
    flow = flows.get(args.flow)
    if problems := flows.problems(flow):
        raise SystemExit(f"flows/{flow.name}.toml has problems:\n  " + "\n  ".join(problems))
    step = runner.start_step(flow)
    if step is None:
        raise SystemExit(f"The flow {flow.name!r} has no step that begins sermons. Put existing sermons on it with `uv run kit join`.")
    try:
        result = runner.start(flow, step, _pairs(args.rest))
    except runner.Refused as refused:
        print("\n".join(refused.reasons))
        return 1
    print(f"{step.tool}: {result['added']} new, {result['updated']} updated")
    for record in result["records"][:20]:
        print(f"  {record['id']}")
    return 0


def _next_lines(flow: flows.Flow, record: dict) -> list[str]:
    lines = []
    for step_id, where in flows.state(flow, record).items():
        step = flow.steps[step_id]
        label, who = flows._label(step), flows._DOERS[flows.doer(step)]
        if where["state"] == "ready" and step.is_pause:
            lines.append(f"  ready   {step_id}: a pause for a person. {step.pause.strip()}\n"
                         f"            when it has happened: uv run kit pass {record['id']} {step_id} --by WHO")
        elif where["state"] == "ready":
            lines.append(f"  ready   {step_id}: {label} ({who})\n            uv run kit do {record['id']} {step_id}")
        elif where["state"] == "blocked":
            lines.append(f"  blocked {step_id}: {label}: {where['why']}")
        elif where["state"] == "waiting":
            lines.append(f"  later   {step_id}: {label} ({who}), {where['why']}")
    return lines


def cmd_next(args) -> int:
    if args.sermon:
        chosen = [_sermon(args.sermon)]
    else:
        chosen = [r for r in records.every(include_hidden=False)
                  if (r.get("flow") or {}).get("name") and (not args.flow or r["flow"]["name"] == args.flow)]
    shown = 0
    for record in sorted(chosen, key=records.sort_key, reverse=True):
        name = (record.get("flow") or {}).get("name")
        if name not in flows.every():
            if args.sermon:
                _flow_of(record)
            continue
        flow = flows.get(name)
        lines = _next_lines(flow, record)
        if lines or args.sermon:
            print(f"{record['id']}  (flow: {flow.name})")
            print("\n".join(lines) if lines else "  every step is done")
            shown += 1
    if not shown:
        print("Nothing is waiting: every sermon on a flow has finished it.")
    return 0


def cmd_do(args) -> int:
    record = _sermon(args.sermon)
    flow = _flow_of(record)
    if args.step not in flow.steps:
        raise SystemExit(f"The flow {flow.name!r} has no step '{args.step}'. Its steps: {', '.join(flow.steps)}.")
    return _print_result(runner.do(flow, flow.steps[args.step], record, again=args.again, done=args.done))


def cmd_go(args) -> int:
    if args.sermons:
        chosen = [_sermon(s) for s in args.sermons]
        by_flow: dict[str, list[dict]] = {}
        for record in chosen:
            by_flow.setdefault(_flow_of(record).name, []).append(record)
    else:
        names = [args.flow] if args.flow else list(flows.every())
        by_flow = {}
        for name in names:
            flow = flows.get(name)
            if args.start and (step := runner.start_step(flow)) and flows.doer(step) == "code":
                result = runner.start(flow, step, {})
                print(f"{step.tool}: {result['added']} new, {result['updated']} updated")
            todo = []
            for record in runner.on_flow(flow):
                if not flows.finished(flow, record):
                    todo.append(record)
                elif flows.close(flow, record):  # finished by a step that was skipped: note it
                    records.save(record)
            by_flow[name] = sorted(todo, key=records.sort_key, reverse=True)[: args.limit]
    ran = failed = 0
    waiting: list = []
    for name, sermons in by_flow.items():
        flow = flows.get(name)
        if problems := flows.problems(flow):
            raise SystemExit(f"flows/{flow.name}.toml has problems:\n  " + "\n  ".join(problems))
        result = runner.go(flow, sermons)
        ran, failed, waiting = ran + result["ran"], failed + result["failed"], waiting + result["waiting"]
    print(f"\nran {ran} steps" + (f", {failed} did not finish" if failed else ""))
    if waiting:
        print("waiting:")
        for sermon_id, step, who in waiting[:40]:
            print(f"  {sermon_id}  {step}: {who}")
        if len(waiting) > 40:
            print(f"  and {len(waiting) - 40} more")
    return 1 if failed else 0


def cmd_pass(args) -> int:
    record = _sermon(args.sermon)
    flow = _flow_of(record)
    step = flow.steps.get(args.step)
    if step is None or not step.is_pause:
        pauses = ", ".join(s.id for s in flow.steps.values() if s.is_pause) or "none"
        raise SystemExit(f"'{args.step}' is not a pause in the flow {flow.name!r}. Its pauses: {pauses}.")
    outcome = runner.pass_pause(flow, step, record, args.by, args.note)
    print(f"{record['id']} {step.id}: {outcome}")
    return 0 if outcome in ("passed", "already passed") else 1


def cmd_set(args) -> int:
    record = _sermon(args.sermon)
    if args.piece == "hidden":
        record["hidden"] = args.value.lower() in ("true", "yes", "1")
        records.save(record)
        print(f"{record['id']}: hidden = {record['hidden']}")
        return 0
    if args.piece == "note":  # a line shown under the transcript
        record.pop("note", None) if not args.value.strip() else record.update(note=args.value.strip())
        records.save(record)
        print(f"{record['id']}: note saved")
        return 0
    if args.piece not in contracts.pieces() or contracts.pieces()[args.piece].kept == "derived":
        raise SystemExit(f"{args.piece!r} is not a piece that can be set. `uv run kit pieces` lists them.")
    try:
        value = json.loads(args.value)
    except json.JSONDecodeError:
        value = args.value
    if args.piece in ("transcript", "recording", "video", "picture", "subtitles") and not isinstance(value, dict):
        value = {"file": str(value)} if args.piece != "picture" or not str(value).startswith("https://") else {"url": value}
    if args.piece == "recording":
        from . import media

        value = {**media.probe(Path(value["file"])), **value}
        value = {k: value[k] for k in ("file", "kind", "duration", "original") if k in value}
    problems = contracts.validate(args.piece, value)
    if problems:
        print("\n".join(problems))
        return 1
    outcome = records.put(record, args.piece, value, by="person")
    was = record["id"]
    runner.settle_id(record)  # a sermon taken in with no title takes its real id once it has one
    records.save(record)
    if record["id"] != was:
        print(f"{was} is now {record['id']}")
    print(f"{record['id']}: {args.piece} {outcome}")
    return 0


def cmd_unset(args) -> int:
    """Take one piece off a sermon's record, with the note of what filled it. The piece
    is then missing, so a tool can fill it; a person's word no longer stands in the way."""
    record = _sermon(args.sermon)
    piece, _, place = args.piece.partition(".")
    filled = record.get("filled") or {}
    if piece in ("places", "wording"):
        entries = record.get("places") or {}
        if not place:
            raise SystemExit(f"Say which place: `{piece}.youtube`. This sermon has: {', '.join(entries) or 'none'}.")
        if place not in entries:
            raise SystemExit(f"{record['id']} has nothing for the place {place!r}. It has: {', '.join(entries) or 'none'}.")
        words = ("title", "words")
        entries[place] = {k: v for k, v in entries[place].items() if (k in words) != (piece == "wording")}
        if not entries[place]:
            del entries[place]
        if not entries:
            record.pop("places", None)
        filled.pop(args.piece, None)
    elif piece not in contracts.pieces() or contracts.pieces()[piece].kept == "derived" or place:
        raise SystemExit(f"{args.piece!r} is not a piece that can be taken off. `uv run kit pieces` lists them.")
    elif piece not in record:
        print(f"{record['id']}: has no {piece}")
        return 0
    else:
        value = record.pop(piece)
        filled.pop(piece, None)
        if piece in ("transcript", "picture") and isinstance(value, dict) and value.get("file"):
            kept = DATA / value["file"]  # its own file in data/ goes with it
            if kept.is_file():
                kept.unlink()
    if not filled:
        record.pop("filled", None)
    records.save(record)
    print(f"{record['id']}: {args.piece} taken off")
    return 0


def cmd_show(args) -> int:
    record = _sermon(args.sermon)
    print(f"{record['id']}: {record.get('title', '(no title yet)')}")
    filled = record.get("filled") or {}

    def by(key: str) -> str:
        tool = filled.get(key, {}).get("tool", "")
        return f"[{records.filled_by(record, key)}{', ' + tool if tool else ''}]"

    for piece in contracts.pieces().values():
        if piece.name == "places":  # one line for each place, since each is filled apart
            for place, entry in (record.get("places") or {}).items():
                link = entry.get("url") or entry.get("audio") or (f"id {entry['id']}" if entry.get("id") else "")
                if link:
                    extra = "  (hidden)" if entry.get("hidden") else f"  (starts {entry['offset']:+g}s in)" if entry.get("offset") else ""
                    print(f"  {'places':12} {place}: {link}{extra}   {by('places.' + place)}")
                else:
                    print(f"  {'places':12} {place}: not posted yet")
            continue
        if piece.name == "wording":
            for place, entry in (record.get("places") or {}).items():
                if entry.get("words"):
                    print(f"  {'wording':12} {place}: {entry.get('title') or entry['words'][:60]}   {by('wording.' + place)}")
            continue
        if piece.kept == "derived" or not records.has(record, piece.name):
            continue
        value = record.get(piece.name)
        if piece.name == "summary" and isinstance(value, str) and len(value) > 90:
            value = value[:87] + "..."
        if piece.name in ("sections", "topics") and isinstance(value, list):
            value = f"{len(value)}: " + ", ".join(v["topic"] if isinstance(v, dict) else v for v in value)
        print(f"  {piece.name:12} {json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value}"
              f"   {by(piece.name)}")
    plays = ", ".join(f"{p['kind']} ({p['place']})" for p in records.playable(record))
    print(f"  plays from: {plays or 'nowhere yet'}")
    print(f"  on the website: {'yes' if records.is_public(record) else 'not yet'}")
    if (record.get("flow") or {}).get("name") in flows.every():
        print("\n".join(_next_lines(flows.get(record["flow"]["name"]), record)) or "  every step of its flow is done")
    return 0


def cmd_join(args) -> int:
    flow = flows.get(args.flow)
    if args.missing:
        chosen = [r for r in records.every() if any(not records.has(r, p) for p in args.missing)]
    elif args.all:
        chosen = records.every()
    else:
        chosen = [_sermon(s) for s in args.sermons]
    for record in chosen:
        record["flow"] = {"name": flow.name, "steps": {}}
        records.save(record)
    print(f"{len(chosen)} sermons are now on the flow {flow.name!r}.")
    return 0


def cmd_use(args) -> int:
    record = _sermon(args.sermon)
    step = flows.Step(id=args.tool, tool=args.tool, settings=_pairs(args.rest))
    tool = tools.get(args.tool)
    if problems := tools.settings_problems(tool, step.settings, "the settings given"):
        raise SystemExit("\n".join(problems))
    return _print_result(runner.do(None, step, record, done=False))


def cmd_plan(args) -> int:
    from . import plan

    return plan.main(args)


def cmd_reference(args) -> int:
    from . import reference

    return reference.main(check=args.check)


def commands() -> argparse.ArgumentParser:
    """Every command and what it takes."""
    parser = argparse.ArgumentParser(prog="kit", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    sub.add_parser("check", help="check the settings, data, tools and flows").set_defaults(run=cmd_check)
    p = sub.add_parser("build", help="build the website, and any other product, into dist/")
    p.add_argument("product", nargs="?", help="one product's name; every product when left out")
    p.add_argument("--base", default="/", help="URL path the site is served from, e.g. /sermons/")
    p.add_argument("--no-pagefind", action="store_true", help="skip the search index (faster, for a look)")
    p.set_defaults(run=cmd_build)
    p = sub.add_parser("migrate", help="bring a church from the earlier layout to this one")
    p.add_argument("--dry-run", action="store_true", help="say what would change and change nothing")
    p.set_defaults(run=cmd_migrate)
    p = sub.add_parser("pieces", help="every piece of sermon data")
    p.add_argument("--schema", action="store_true")
    p.set_defaults(run=cmd_pieces)
    p = sub.add_parser("tasks", help="every task, or one")
    p.add_argument("name", nargs="?")
    p.add_argument("--schema", action="store_true", help="print the JSON Schema of the task's input and output")
    p.set_defaults(run=cmd_tasks)
    sub.add_parser("tools", help="every tool, and whether it is set up").set_defaults(run=cmd_tools)
    p = sub.add_parser("tool", help="one tool or product: what it does, its settings and its set-up")
    p.add_argument("name")
    p.add_argument("--prompt", action="store_true", help="print what an agent's tool asks, as this church has it")
    p.set_defaults(run=cmd_tool)
    sub.add_parser("products", help="every product made from the sermon data").set_defaults(run=cmd_products)
    sub.add_parser("checks", help="the church's own checks").set_defaults(run=cmd_checks)
    p = sub.add_parser("flows", help="list the flows, or write their pages")
    p.add_argument("action", nargs="?", choices=["list", "write"], default="list")
    p.set_defaults(run=cmd_flows)
    p = sub.add_parser("start", help="begin sermons on a flow")
    p.add_argument("flow")
    p.add_argument("rest", nargs=argparse.REMAINDER, help="what the starting tool takes, as --name value")
    p.set_defaults(run=cmd_start)
    p = sub.add_parser("next", help="what is next, and who does it")
    p.add_argument("sermon", nargs="?")
    p.add_argument("--flow")
    p.set_defaults(run=cmd_next)
    p = sub.add_parser("do", help="do one step for one sermon")
    p.add_argument("sermon")
    p.add_argument("step")
    p.add_argument("--again", action="store_true", help="do it even though it is done")
    p.add_argument("--done", action="store_true", help="for an agent's step with nothing to hand back: record it as done")
    p.set_defaults(run=cmd_do)
    p = sub.add_parser("go", help="do every next step that code can do")
    p.add_argument("sermons", nargs="*")
    p.add_argument("--flow")
    p.add_argument("--limit", type=int, default=None, help="at most this many sermons, newest first")
    p.add_argument("--start", action="store_true", help="first run the flow's import, to find new sermons")
    p.set_defaults(run=cmd_go)
    p = sub.add_parser("pass", help="record that a pause has happened")
    p.add_argument("sermon")
    p.add_argument("step")
    p.add_argument("--by", required=True, help="who said yes, by role: \"the pastor\"")
    p.add_argument("--note", default="")
    p.set_defaults(run=cmd_pass)
    p = sub.add_parser("set", help="a person's word for one piece of a sermon")
    p.add_argument("sermon")
    p.add_argument("piece")
    p.add_argument("value")
    p.set_defaults(run=cmd_set)
    p = sub.add_parser("unset", help="take a piece off a sermon, so that it can be filled again")
    p.add_argument("sermon")
    p.add_argument("piece", help="a piece's name; for one place, places.NAME or wording.NAME")
    p.set_defaults(run=cmd_unset)
    p = sub.add_parser("show", help="what a sermon has")
    p.add_argument("sermon")
    p.set_defaults(run=cmd_show)
    p = sub.add_parser("join", help="put sermons that already exist on a flow")
    p.add_argument("flow")
    p.add_argument("sermons", nargs="*")
    p.add_argument("--all", action="store_true")
    p.add_argument("--missing", nargs="+", metavar="PIECE", help="every sermon that lacks any of these pieces")
    p.set_defaults(run=cmd_join)
    p = sub.add_parser("use", help="run one tool on one sermon, outside any flow")
    p.add_argument("tool")
    p.add_argument("sermon")
    p.add_argument("rest", nargs=argparse.REMAINDER, help="settings for this run, as --name value")
    p.set_defaults(run=cmd_use)
    p = sub.add_parser("plan", help="draft a flow from what the church wants")
    p.add_argument("name", help="the new flow's name, such as weekly")
    p.add_argument("--from", dest="start", required=True, help="how a sermon begins: a starting tool's name, or \"existing\"")
    p.add_argument("--want", nargs="+", required=True, metavar="GOAL", help="what to end with: pieces (summary, picture, subtitles ...), places (youtube, podcast ...), a tool's name, or website")
    p.add_argument("--use", nargs="+", default=[], metavar="TOOL", help="where several tools can give a piece, the one to use")
    p.add_argument("--approve", action="store_true", help="add a pause for the church before anything is posted or pushed")
    p.add_argument("--print", action="store_true", dest="show", help="print the flow and write nothing")
    p.set_defaults(run=cmd_plan)
    p = sub.add_parser("reference", help="(for the kit's maintainers) write docs/tasks.md and docs/tools.md")
    p.add_argument("--check", action="store_true")
    p.set_defaults(run=cmd_reference)
    return parser


def main(argv: list[str] | None = None) -> None:
    for stream in (sys.stdout, sys.stderr):  # sermon titles are not always plain ASCII
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = commands().parse_args(argv)
    try:
        code = args.run(args)
    except ConfigError:
        raise
    raise SystemExit(code or 0)


if __name__ == "__main__":
    main()

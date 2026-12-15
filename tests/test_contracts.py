"""The contracts, the tools that fulfil them, and the pages written from them."""

import pytest

from kit import KIT, check, contracts, products, tools


def test_the_contracts_agree_with_each_other():
    assert contracts.problems() == []
    assert len(contracts.pieces()) == 21 and len(contracts.tasks()) == 17


def test_every_tool_is_sound_and_fulfils_a_task():
    every = tools.every()
    assert len(every) == 21
    assert sorted(every) == sorted(check.KIT_TOOLS) == sorted(p.name for p in (KIT / "tools").iterdir() if (p / "tool.toml").exists())
    for tool in every.values():
        assert tool.problems == [], tool.name
        assert tool.contract is not None, tool.name
        assert tool.best and tool.cost, f"{tool.name} should say where it works best and what it costs"
        assert tools.settings_problems(tool, tools.config(tool.name), f"config/{tool.name}.toml") == []


def test_every_task_has_a_tool():
    for task in contracts.tasks().values():
        assert tools.for_task(task.name), task.name


@pytest.mark.parametrize(
    "piece, value",
    [
        ("title", "The Good Shepherd"),
        ("date", "2026-03-08"),
        ("passage", "John 10:1-18"),
        ("topics", ["Grace", "Prayer"]),
        ("sections", [{"topic": "Grace", "start": 60, "end": 300, "note": "what grace is"}]),
        ("bounds", {"start": 1684, "end": 4373}),
        ("picture", {"url": "https://example.org/p.jpg"}),
        ("picture", {"file": "pictures/2026-03-08-the-good-shepherd.jpg"}),
        ("places", {"youtube": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678", "offset": -12.5}}),
        ("wording", {"youtube": {"title": "T", "words": "W"}}),
        ("published", "2026-03-08T17:30:00+00:00"),
    ],
)
def test_a_piece_in_its_shape_passes(piece, value):
    assert contracts.validate(piece, value) == []


@pytest.mark.parametrize(
    "piece, value, message",
    [
        ("date", "March 8", "is not a date"),
        ("published", "soon", "is not a date-time"),
        ("title", "", "title: is empty"),
        ("title", "  ", "title: is empty"),
        ("bounds", {"start": 5}, "is missing 'end'"),
        ("recording", {"file": "a.mp3", "kind": "tape"}, "should be one of: audio, video"),
        ("duration", "1800", "should be a number"),
        ("passage", "the whole Bible", "is not read as a Scripture reference"),
        ("bounds", {"start": 500, "end": 100}, "'start' must come before 'end'"),
        ("sections", [{"topic": "Grace", "start": 300, "end": 60, "note": ""}], "'start' must come before 'end'"),
        ("places", {"youtube": {"url": "youtu.be/x"}}, "is not an https address"),
        ("places", {"youtube": {"password": "x"}}, "has what the kit does not know: 'password'"),
        ("picture", {"url": "http://example.org/p.jpg"}, "picture"),
        ("colour", "red", "is not a piece of sermon data"),
    ],
)
def test_a_piece_out_of_shape_is_said_plainly(piece, value, message):
    problems = contracts.validate(piece, value)
    assert problems and any(message in p for p in problems), problems


def test_a_tasks_answer_may_only_hold_what_the_task_gives():
    from kit import runner

    task = contracts.tasks()["read-the-transcript"]
    assert runner.check_output(task, task.can_give, {"summary": "S", "topics": None, "bounds": None}) == []
    problems = runner.check_output(task, task.can_give, {"summary": "S", "video": {"file": "v.mp4"}})
    assert len(problems) == 1 and "'video' is not something" in problems[0]
    assert runner.check_output(task, task.can_give, ["not", "an", "object"])
    assert any("summary" in p for p in runner.check_output(task, task.can_give, {"summary": 12}))


def test_the_reference_guides_match_the_kit():
    """docs/tasks.md, docs/tools.md and each product's docs/settings.md are written by `uv run kit reference`."""
    from kit import reference

    assert reference.stale() == [], "run `uv run kit reference`"


def test_settings_come_from_the_tool_then_the_church_then_the_step(church):
    tools = church.tools
    tool = tools.get("transcribe")
    assert tools.settings_for(tool)["model"] == "large-v3-turbo"
    church.write("config/transcribe.toml", 'model = "small"\nhint = "Pastor Chad"\n')
    tools.config.cache_clear()
    assert tools.settings_for(tool)["model"] == "small"
    assert tools.settings_for(tool, {"model": "tiny"}) == {**tools.settings_for(tool), "model": "tiny"}
    assert tools.settings_for(tool)["hint"] == "Pastor Chad"
    assert any("'colour' is not a setting" in p for p in tools.settings_problems(tool, {"colour": "red"}, "config/transcribe.toml"))
    assert any("device" in p for p in tools.settings_problems(tool, {"device": 5}, "config/transcribe.toml"))

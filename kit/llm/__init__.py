"""Language-model services the kit can call itself, for a church with no agent, or one
that wants to save its agent's effort.

When an agent runs the kit, the agent is the language model: it reads a step's job and
writes the answer (see kit.runner). A service is the other way to answer the same job:
code sends the same instructions and material to a model over the network.

A service is an object with a `model` attribute (the name saved with the result) and one
method, `generate(system, prompt, image=None)`, which returns the model's text reply.
`image`, when given, is one picture to look at as well, as a `(mime type, bytes)` pair.

To add a service, write a module here with a `create(model)` function and add it to
SERVICES, and to SERVICES in kit.tools. `create` should raise `Unavailable` with a short
reason when it cannot run (for example, no key).
"""

from __future__ import annotations

import importlib
from typing import Protocol

SERVICES = {"gemini": "kit.llm.gemini"}


class Unavailable(SystemExit):
    """The service can't run here, for example because its key is not set."""


class Service(Protocol):
    model: str

    def generate(self, system: str, prompt: str, image: tuple[str, bytes] | None = None) -> str: ...


def service(name: str, model: str = "") -> Service:
    if name not in SERVICES:
        raise Unavailable(f"there is no language-model service named {name!r}. Known: {', '.join(sorted(SERVICES))}.")
    return importlib.import_module(SERVICES[name]).create(model)

"""Hand the sermon's picture to whoever reads it."""

from __future__ import annotations

from string import Template

from kit import media, tools


def prepare(job) -> dict:
    image = media.picture(job.needs.get("picture"))
    if image is None:
        raise SystemExit("The sermon's picture could not be opened, so there is nothing to read.")
    return {"instructions": Template(tools.prompt(job.tool)).safe_substitute(job.settings),
            "material": "The picture is attached.", "image": image}

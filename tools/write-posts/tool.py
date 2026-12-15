"""Give the writer the sermon's summary and details, and the transcript only when the
church has asked for that."""

from __future__ import annotations

import json
from string import Template

from kit import contracts, tools
from kit.text import marked


def prepare(job) -> dict:
    settings = job.settings
    own = []
    for place, rules in (settings.get("per_place") or {}).items():
        if place in settings["places"] and isinstance(rules, dict):
            said = [f"its voice: {rules['voice']}" for _ in [0] if rules.get("voice")]
            said += [f"its title pattern: `{rules['title']}`" for _ in [0] if rules.get("title")]
            if said:
                own.append(f"- `{place}`: " + "; ".join(said))
    values = {**settings, "places": ", ".join(settings["places"]), "church": job.church["church"]["name"],
              "per_place": "\n".join(own) or "None. Every place follows what is above."}
    parts = []
    for piece, value in job.needs.items():
        title = contracts.pieces()[piece].title
        if piece == "transcript":
            if settings["from_transcript"]:
                parts.append(f"### {title}\n\n{marked(value['segments'])}")
        elif isinstance(value, (dict, list)):
            parts.append(f"### {title}\n\n```json\n{json.dumps(value, ensure_ascii=False, indent=1)}\n```")
        else:
            parts.append(f"### {title}\n\n{value}")
    return {"instructions": Template(tools.prompt(job.tool)).safe_substitute(values), "material": "\n\n".join(parts)}

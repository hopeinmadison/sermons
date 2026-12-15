"""Draw a sermon's slide from its details."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont


def _font(job, name: str, size: int):
    if name:
        path = job.resources / name
        if not path.exists():
            raise SystemExit(f"config/slide-plain.toml names the font {name!r}, which is not in {job.resources}.")
        return ImageFont.truetype(str(path), size)
    return ImageFont.load_default(size)


def wrap(draw: ImageDraw.ImageDraw, text: str, font, width: int) -> list[str]:
    lines, current = [], ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if current and draw.textlength(trial, font=font) > width:
            lines.append(current)
            current = word
        else:
            current = trial
    return lines + [current] if current else lines


def fitted(draw, job, text: str, name: str, width: int, sizes: range, most_lines: int):
    """The largest size at which the text fits the width in at most `most_lines` lines."""
    for size in sizes:
        font = _font(job, name, size)
        lines = wrap(draw, text, font, width)
        if len(lines) <= most_lines and all(draw.textlength(line, font=font) <= width for line in lines):
            return font, lines
    return font, lines[:most_lines]


def long_date(iso: str) -> str:
    day = date.fromisoformat(iso)
    return f"{day:%B} {day.day}, {day.year}"


def draw_slide(job) -> Image.Image:
    settings, needs = job.settings, job.needs
    colors = job.church.get("branding", {}).get("colors", {})
    width, height = int(settings["width"]), int(settings["height"])
    unit = height / 1080
    slide = Image.new("RGB", (width, height), settings["background"] or colors.get("band") or "#0a0a0b")
    if settings["background_picture"]:
        path = job.resources / settings["background_picture"]
        if not path.exists():
            raise SystemExit(f"config/slide-plain.toml names the picture {settings['background_picture']!r}, which is not in {job.resources}.")
        with Image.open(path) as behind:
            behind = behind.convert("RGB")
            scale = max(width / behind.width, height / behind.height)
            behind = behind.resize((round(behind.width * scale) + 1, round(behind.height * scale) + 1))
            left, top = (behind.width - width) // 2, (behind.height - height) // 2
            behind = behind.crop((left, top, left + width, top + height))
            slide = ImageEnhance.Brightness(behind).enhance(1 - float(settings["darken"]))
    draw = ImageDraw.Draw(slide)
    margin = round(140 * unit)
    room = width - 2 * margin
    text, accent = settings["text"], settings["accent"] or colors.get("accent") or "#56b4f2"

    title_font, title_lines = fitted(draw, job, needs["title"], settings["font_bold"] or settings["font"], room,
                                     range(round(132 * unit), round(56 * unit), -4), 4)
    under = []
    for part in settings["show"]:
        value = needs.get(part)
        if value:
            under.append((part, long_date(value) if part == "date" else str(value)))
    small = _font(job, settings["font"], round(46 * unit))
    passage_font = _font(job, settings["font"], round(58 * unit))

    line_height = lambda font: round(font.size * 1.18)
    block = len(title_lines) * line_height(title_font) + round(70 * unit)
    block += sum(line_height(passage_font if part == "passage" else small) for part, _ in under)
    y = (height - block) // 2
    for line in title_lines:
        draw.text((margin, y), line, font=title_font, fill=text)
        y += line_height(title_font)
    y += round(22 * unit)
    draw.rectangle((margin, y, margin + round(160 * unit), y + round(8 * unit)), fill=accent)
    y += round(48 * unit)
    for part, value in under:
        font = passage_font if part == "passage" else small
        draw.text((margin, y), value, font=font, fill=accent if part == "passage" else text)
        y += line_height(font)

    if settings["logo"]:
        path = job.resources / settings["logo"]
        if not path.exists():
            raise SystemExit(f"config/slide-plain.toml names the logo {settings['logo']!r}, which is not in {job.resources}.")
        with Image.open(path) as logo:
            logo = logo.convert("RGBA")
            tall = round(90 * unit)
            logo = logo.resize((max(round(logo.width * tall / logo.height), 1), tall))
            slide.paste(logo, (width - margin - logo.width, height - round(80 * unit) - tall), logo)
    return slide


def run(job) -> dict:
    target = job.folder / "slide.png"
    draw_slide(job).save(target)
    return {"picture": {"file": str(target)}}

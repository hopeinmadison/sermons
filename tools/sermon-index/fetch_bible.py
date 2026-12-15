"""Download the public-domain Bible texts into bible/ (run once; results are committed).

* bsb.json - Berean Standard Bible, shown on the site (public domain, bereanbible.com).
* kjv.json, asv.json - used only to recognise Scripture being read aloud, because their
  wording is close to what is read from the pulpit. Never displayed.

Each file is {book name: [chapter, ...]} where a chapter is a list of verse strings.
"""

from __future__ import annotations

import json
import re
import urllib.request

from kit.bible import BOOK_NAMES, CHAPTERS

from .readings import BIBLE_DIR

BSB_URL = "https://bereanbible.com/bsb.txt"
SCROLLMAPPER = "https://raw.githubusercontent.com/scrollmapper/bible_databases/master/formats/json/{}.json"


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 sermon-archive"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read()


def _empty() -> dict[str, list[list[str]]]:
    return {b: [[] for _ in range(CHAPTERS[b])] for b in BOOK_NAMES}


def _put(bible: dict, book: str, chapter: int, verse: int, text: str) -> None:
    verses = bible[book][chapter - 1]
    while len(verses) < verse:
        verses.append("")
    verses[verse - 1] = re.sub(r"\s+", " ", text).strip()


def bsb() -> dict:
    bible = _empty()
    for line in _get(BSB_URL).decode("utf-8-sig").splitlines():
        m = re.match(r"(.+) (\d+):(\d+)\t(.*)", line)
        if m:
            book = "Psalms" if m.group(1) == "Psalm" else m.group(1)
            _put(bible, book, int(m.group(2)), int(m.group(3)), m.group(4))
    return bible


def scrollmapper(code: str) -> dict:
    bible = _empty()
    books = json.loads(_get(SCROLLMAPPER.format(code)))["books"]
    assert len(books) == 66, len(books)
    for name, book in zip(BOOK_NAMES, books):  # same canonical order
        for chapter in book["chapters"]:
            for verse in chapter["verses"]:
                _put(bible, name, chapter["chapter"], verse["verse"], verse["text"])
    return bible


def main() -> None:
    BIBLE_DIR.mkdir(parents=True, exist_ok=True)
    for name, bible in (("bsb", bsb()), ("kjv", scrollmapper("KJV")), ("asv", scrollmapper("ASV"))):
        count = sum(len(ch) for chapters in bible.values() for ch in chapters)
        path = BIBLE_DIR / f"{name}.json"
        path.write_text(json.dumps(bible, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"{name}: {count} verses -> {path}")


if __name__ == "__main__":
    main()

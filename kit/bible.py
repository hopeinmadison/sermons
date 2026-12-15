"""Scripture reference parsing.

Two modes:

* strict=False (transcripts): full, capitalised book names only, and a chapter
  number is required. Tuned to avoid false positives in ordinary speech.
* strict=True (episode descriptions): also accepts abbreviations ("Rev 19:1-5"),
  bare books ("2 John") and dash-separated forms ("Matthew 11-25-20").
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# (name, chapters, testament, extra full-name aliases, abbreviations)
_BOOKS = [
    ("Genesis", 50, "OT", [], ["Gen"]),
    ("Exodus", 40, "OT", [], ["Ex", "Exod"]),
    ("Leviticus", 27, "OT", [], ["Lev"]),
    ("Numbers", 36, "OT", [], ["Num"]),
    ("Deuteronomy", 34, "OT", [], ["Deut"]),
    ("Joshua", 24, "OT", [], ["Josh"]),
    ("Judges", 21, "OT", [], ["Judg"]),
    ("Ruth", 4, "OT", [], []),
    ("1 Samuel", 31, "OT", [], ["Sam"]),
    ("2 Samuel", 24, "OT", [], ["Sam"]),
    ("1 Kings", 22, "OT", [], ["Kgs"]),
    ("2 Kings", 25, "OT", [], ["Kgs"]),
    ("1 Chronicles", 29, "OT", [], ["Chron", "Chr"]),
    ("2 Chronicles", 36, "OT", [], ["Chron", "Chr"]),
    ("Ezra", 10, "OT", [], []),
    ("Nehemiah", 13, "OT", [], ["Neh"]),
    ("Esther", 10, "OT", [], ["Esth"]),
    ("Job", 42, "OT", [], []),
    ("Psalms", 150, "OT", ["Psalm"], ["Ps", "Psa"]),
    ("Proverbs", 31, "OT", [], ["Prov"]),
    ("Ecclesiastes", 12, "OT", [], ["Eccl", "Ecc"]),
    ("Song of Solomon", 8, "OT", ["Song of Songs"], ["Song"]),
    ("Isaiah", 66, "OT", [], ["Isa"]),
    ("Jeremiah", 52, "OT", [], ["Jer"]),
    ("Lamentations", 5, "OT", [], ["Lam"]),
    ("Ezekiel", 48, "OT", [], ["Ezek"]),
    ("Daniel", 12, "OT", [], ["Dan"]),
    ("Hosea", 14, "OT", [], ["Hos"]),
    ("Joel", 3, "OT", [], []),
    ("Amos", 9, "OT", [], []),
    ("Obadiah", 1, "OT", [], ["Obad"]),
    ("Jonah", 4, "OT", [], []),
    ("Micah", 7, "OT", [], ["Mic"]),
    ("Nahum", 3, "OT", [], ["Nah"]),
    ("Habakkuk", 3, "OT", [], ["Hab"]),
    ("Zephaniah", 3, "OT", [], ["Zeph"]),
    ("Haggai", 2, "OT", [], ["Hag"]),
    ("Zechariah", 14, "OT", [], ["Zech"]),
    ("Malachi", 4, "OT", [], ["Mal"]),
    ("Matthew", 28, "NT", [], ["Matt", "Mt"]),
    ("Mark", 16, "NT", [], ["Mk"]),
    ("Luke", 24, "NT", [], ["Lk"]),
    ("John", 21, "NT", [], ["Jn"]),
    ("Acts", 28, "NT", [], []),
    ("Romans", 16, "NT", [], ["Rom"]),
    ("1 Corinthians", 16, "NT", [], ["Cor"]),
    ("2 Corinthians", 13, "NT", [], ["Cor"]),
    ("Galatians", 6, "NT", [], ["Gal"]),
    ("Ephesians", 6, "NT", [], ["Eph"]),
    ("Philippians", 4, "NT", [], ["Phil"]),
    ("Colossians", 4, "NT", [], ["Col"]),
    ("1 Thessalonians", 5, "NT", [], ["Thess"]),
    ("2 Thessalonians", 3, "NT", [], ["Thess"]),
    ("1 Timothy", 6, "NT", [], ["Tim"]),
    ("2 Timothy", 4, "NT", [], ["Tim"]),
    ("Titus", 3, "NT", [], []),
    ("Philemon", 1, "NT", [], ["Phlm"]),
    ("Hebrews", 13, "NT", [], ["Heb"]),
    ("James", 5, "NT", [], ["Jas"]),
    ("1 Peter", 5, "NT", [], ["Pet"]),
    ("2 Peter", 3, "NT", [], ["Pet"]),
    ("1 John", 5, "NT", [], ["Jn"]),
    ("2 John", 1, "NT", [], ["Jn"]),
    ("3 John", 1, "NT", [], ["Jn"]),
    ("Jude", 1, "NT", [], []),
    ("Revelation", 22, "NT", ["Revelations"], ["Rev"]),
]

BOOK_NAMES = [b[0] for b in _BOOKS]
CHAPTERS = {b[0]: b[1] for b in _BOOKS}
TESTAMENT = {b[0]: b[2] for b in _BOOKS}
BOOK_ORDER = {name: i for i, name in enumerate(BOOK_NAMES)}
MAX_VERSE = 176  # Psalm 119

_PREFIXES = {
    "1": ["1", "1st", "First", "first", "I"],
    "2": ["2", "2nd", "Second", "second", "II"],
    "3": ["3", "3rd", "Third", "third", "III"],
}


def _aliases(strict: bool) -> dict[str, str]:
    out: dict[str, str] = {}
    for name, _, _, extra, abbrevs in _BOOKS:
        names = [name, *extra]
        if strict:
            names += abbrevs
        if name[0].isdigit():
            num, base = name.split(" ", 1)
            bases = [base] + (abbrevs if strict else [])
            for prefix in _PREFIXES[num]:
                for b in bases:
                    out[f"{prefix} {b}"] = name
        else:
            for n in names:
                out[n] = name
    return out


def _book_regex(aliases: dict[str, str]) -> re.Pattern:
    alts = sorted(aliases, key=len, reverse=True)
    body = "|".join(re.escape(a).replace(r"\ ", r"\s+") for a in alts)
    return re.compile(rf"(?<![A-Za-z0-9])(?:{body})(?![A-Za-z])\.?")


_ALIASES = {False: _aliases(False), True: _aliases(True)}
_BOOK_RE = {k: _book_regex(v) for k, v in _ALIASES.items()}
_ALIAS_LOOKUP = {
    k: {re.sub(r"\s+", " ", a): name for a, name in v.items()} for k, v in _ALIASES.items()
}

_UNITS = "one two three four five six seven eight nine".split()
_TEENS = (
    "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
)
_TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
_U, _TE, _T = "|".join(_UNITS), "|".join(_TEENS), "|".join(_TENS)
_SMALL = rf"(?:(?:{_T})(?:[-\s](?:{_U}))?|{_TE}|{_U})"
_WORDNUM = rf"(?:(?:(?:one|a)\s+)?hundred(?:\s+and)?(?:\s+{_SMALL})?|{_SMALL})"
_NUM = rf"(?:\d{{1,3}}(?!\d)|{_WORDNUM}\b)"
_NUMBERED_BASES = "Samuel|Kings|Chronicles|Corinthians|Thessalonians|Timothy|Peter|John"
_NOT_A_COUNT = (
    r"(?!\s*(?:%|percent|years?|times|days?|weeks?|months?|hours?|minutes?|people|"
    r"o'clock|dollars|hundred|thousand|million)\b)"
)

_TAIL = re.compile(
    rf"""
    (?:
        ,?\s+(?:chapters?|ch\.)\s+(?P<cw>{_NUM})
      |
        \s*(?P<cd>\d{{1,5}})(?!\d){_NOT_A_COUNT}
    )
    (?:
        (?:
            \s*:\s*
          |
            \.(?=\d)  # speech-to-text often writes "John 3.16"
          |
            ,?\s+(?:and\s+)?(?:(?:starting|beginning)\s+(?:in|at|with)\s+)?(?:verses?|vv?\.)\s+
        )
        (?P<v>{_NUM})
        (?:
            \s*(?:[-–—]|through|thru|to|and)\s*
            (?:(?P<c2>\d{{1,3}})\s*:\s*)?
            (?P<v2>{_NUM})(?![\d:])
            (?!\s+(?:{_NUMBERED_BASES})\b)
        )?
      |
        ,\s*(?P<cv>\d{{1,3}})\s*(?:[-–—]|through|thru|to)\s*(?P<cv2>\d{{1,3}})(?![\d:])
      |
        \s*[-–—]\s*(?P<cend>\d{{1,3}})(?![\d:]|\s*[-–—])
    )?
    """,
    re.X | re.I,
)

# "Matthew 11-25-20" meaning 11:25-20 (seen in a few episode descriptions).
_DASHED = re.compile(r"\s*(?P<c>\d{1,3})\s*-\s*(?P<v>\d{1,3})\s*-\s*(?P<v2>\d{1,3})(?![\d:-])")


def _to_int(token: str | None) -> int | None:
    if token is None:
        return None
    token = token.lower().strip()
    if token.isdigit():
        return int(token)
    total = 0
    for word in re.split(r"[-\s]+", token):
        if word in ("and", "a"):
            continue
        if word == "hundred":
            total = max(total, 1) * 100
        elif word in _UNITS:
            total += _UNITS.index(word) + 1
        elif word in _TEENS:
            total += _TEENS.index(word) + 10
        elif word in _TENS:
            total += (_TENS.index(word) + 2) * 10
    return total or None


@dataclass(frozen=True)
class Ref:
    book: str
    chapter: int | None = None
    verse: int | None = None
    end_chapter: int | None = None  # set for chapter ranges and cross-chapter passages
    end_verse: int | None = None
    start: int = 0  # character span in the source text
    end: int = 0

    @property
    def label(self) -> str:
        name = "Psalm" if self.book == "Psalms" and self.chapter and not self.end_chapter else self.book
        if self.chapter is None:
            return name
        out = f"{name} {self.chapter}"
        if self.verse is None:
            return out + (f"-{self.end_chapter}" if self.end_chapter else "")
        out += f":{self.verse}"
        if self.end_chapter:
            out += f"-{self.end_chapter}:{self.end_verse}"
        elif self.end_verse:
            out += f"-{self.end_verse}"
        return out

    @property
    def verses(self) -> str:
        """Verse part only, e.g. '15-21' (empty when the whole chapter)."""
        return self.label.split(":", 1)[1] if self.verse is not None else ""

    @property
    def chapters(self) -> list[int]:
        if self.chapter is None:
            return []
        return list(range(self.chapter, (self.end_chapter or self.chapter) + 1))

    @property
    def sort_key(self) -> tuple:
        return (BOOK_ORDER[self.book], self.chapter or 0, self.verse or 0)


def _split_run_together(book: str, digits: str) -> tuple[int, int] | None:
    """'John 316' -> (3, 16) when exactly one chapter/verse split is plausible."""
    options = []
    if len(digits) < 3:  # "Acts 29" is a church network, not Acts 2:9
        return None
    for i in range(1, len(digits)):
        c, v = digits[:i], digits[i:]
        if v[0] == "0":
            continue
        if 1 <= int(c) <= CHAPTERS[book] and 1 <= int(v) <= MAX_VERSE:
            options.append((int(c), int(v)))
    return options[0] if len(options) == 1 else None


def _build(book: str, m: re.Match, start: int) -> Ref | None:
    g = m.groupdict()
    chapter = _to_int(g.get("cw") or g.get("cd") or g.get("c"))
    verse, verse2 = _to_int(g.get("v") or g.get("cv")), _to_int(g.get("v2") or g.get("cv2"))
    chapter2, chapter_end = _to_int(g.get("c2")), _to_int(g.get("cend"))
    if chapter is None:
        return None
    limit = CHAPTERS[book]

    if verse is None and limit == 1 and (chapter > 1 or chapter_end):
        # Single-chapter books: "Jude 17-25" is verses, not chapters.
        verse, verse2, chapter, chapter_end = chapter, chapter_end, 1, None
    if chapter > limit:
        split = _split_run_together(book, g.get("cd") or "") if verse is None else None
        if not split:
            return None
        chapter, verse = split
        chapter_end = None
    if verse is not None and not 1 <= verse <= MAX_VERSE:
        return None

    end_chapter = end_verse = None
    if verse is None:
        if chapter_end and chapter < chapter_end <= limit:
            end_chapter = chapter_end
    elif verse2 is not None and verse2 <= MAX_VERSE:
        if chapter2 and chapter < chapter2 <= limit:
            end_chapter, end_verse = chapter2, verse2
        elif not chapter2 and verse2 > verse:
            end_verse = verse2
    return Ref(book, chapter, verse, end_chapter, end_verse, start, m.end())


def find_refs(text: str, strict: bool = False) -> list[Ref]:
    refs: list[Ref] = []
    pos = 0
    book_re, lookup = _BOOK_RE[strict], _ALIAS_LOOKUP[strict]
    while True:
        bm = book_re.search(text, pos)
        if not bm:
            break
        alias = re.sub(r"\s+", " ", bm.group().rstrip("."))
        book = lookup[alias]
        ref = None
        if strict and (dm := _DASHED.match(text, bm.end())):
            ref = _build(book, dm, bm.start())
        if ref is None and (tm := _TAIL.match(text, bm.end())):
            ref = _build(book, tm, bm.start())
        # A bare book ("2 John") counts only when spelled out and not a person's
        # first name ("Mark Smith", "Philip Jones").
        if (
            ref is None
            and strict
            and alias in _ALIAS_LOOKUP[False]
            and not re.match(r"\s+[A-Z][a-z]", text[bm.end() :])
        ):
            ref = Ref(book, start=bm.start(), end=bm.end())
        if ref:
            refs.append(ref)
            pos = ref.end
        else:
            pos = bm.end()
    return refs


def book_aliases() -> dict[str, str]:
    """Every accepted spelling of a book name (full names and abbreviations) -> book."""
    return dict(_ALIAS_LOOKUP[True])


def slug(book: str) -> str:
    return book.lower().replace(" ", "-")


def narrows(exact: str, given: str) -> bool:
    """True when `exact` is a more exact form of the passage a sermon was given: the given
    passage names only a book or whole chapters ("Ephesians 6"), and the other gives
    verses inside them ("Ephesians 6:10-20")."""
    wide, close = find_refs(given, strict=True), find_refs(exact, strict=True)
    if not wide or not close or any(g.verse is not None for g in wide):
        return False

    def inside(ref: Ref) -> bool:
        if ref.verse is None:
            return False
        last = ref.end_chapter or ref.chapter
        return any(
            g.book == ref.book and (g.chapter is None or g.chapter <= ref.chapter and last <= (g.end_chapter or g.chapter))
            for g in wide
        )

    return all(inside(r) for r in close)

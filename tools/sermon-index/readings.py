"""Detect transcript sentences where Scripture is being read aloud.

The preachers read from a translation we can't store, so a sentence is compared with the
passages the sermon refers to in several public-domain translations at once (by default
BSB, KJV and ASV; the tool's 'bible' setting lists them under 'match').
If nearly all of a sentence's meaningful words appear in a few consecutive verses, it is
treated as a reading of those verses. This is a heuristic: it catches most sustained
readings and will miss loose quotations.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache

from pathlib import Path

from kit.bible import Ref

# The Bibles are the same for every church, so they stay with the tool.
BIBLE_DIR = Path(__file__).resolve().parent / "bible"
DEFAULT_MATCH = ("bsb", "kjv", "asv")

WINDOW = 3  # verses considered together, since a sentence can span verse breaks
STRONG, WEAK = 0.75, 0.6

_STOP = set(
    """a an and are as at be been being but by for from had has have he her hers him his i if in
    into is it its me my no nor not o of on or our ours out she so than that the their theirs them
    then there these they this those to too up upon us was we were what when where which who whom
    whose why will with would you your yours also all any am did do does done just now one say
    says said saying shall very yet oh lo yes amen o unto thus about over before after again here
    how let may might must can could should even more most much such only own same each other some
    go went come came got get make made know see like well""".split()
)
_ARCHAIC = {
    "thee": "you", "thou": "you", "ye": "you", "thy": "your", "thine": "your",
    "hath": "has", "doth": "does", "saith": "says", "spake": "spoke", "shew": "show",
    "jehovah": "lord", "behold": "behold", "wherefore": "therefore",
}


def _stem(word: str) -> str:
    word = _ARCHAIC.get(word, word)
    for suffix in ("eth", "est", "ing", "ed", "es", "s"):
        if len(word) - len(suffix) >= 3 and word.endswith(suffix):
            return word[: -len(suffix)]
    return word


def content_words(text: str) -> list[str]:
    words = re.findall(r"[a-z]+", text.lower().replace("’", "'").replace("'s", ""))
    return [s for w in words if (s := _stem(w)) not in _STOP and len(s) > 1]


@lru_cache(maxsize=None)
def bible(name: str) -> dict:
    path = BIBLE_DIR / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


@lru_cache(maxsize=4096)
def chapter_vocab(book: str, chapter: int, translations: tuple[str, ...]) -> tuple[frozenset[str], ...]:
    """Per verse, the content words of that verse across all match translations."""
    verses: list[set[str]] = []
    for name in translations:
        chapters = bible(name).get(book, [])
        if chapter > len(chapters):
            continue
        for i, text in enumerate(chapters[chapter - 1]):
            while len(verses) <= i:
                verses.append(set())
            verses[i].update(content_words(text))
    return tuple(frozenset(v) for v in verses)


def _best(
    words: set[str], chapters: list[tuple[str, int]], translations: tuple[str, ...]
) -> tuple[float, str, int, int, int]:
    """Best (score, book, chapter, first verse, last verse) for a sentence."""
    best = (0.0, "", 0, 0, 0)
    for book, chapter in chapters:
        vocab = chapter_vocab(book, chapter, translations)
        for start in range(len(vocab)):
            if not words & vocab[start]:
                continue
            window: set[str] = set()
            for end in range(start, min(start + WINDOW, len(vocab))):
                window |= vocab[end]
                score = len(words & window) / len(words)
                # On a tie, prefer the tightest window.
                tighter = abs(score - best[0]) < 1e-9 and end - start < best[4] - best[3]
                if score > best[0] + 1e-9 or tighter:
                    best = (score, book, chapter, start + 1, end + 1)
    return best


def find_readings(
    segments: list[list], refs: list[Ref], translations: tuple[str, ...] | None = None
) -> dict[int, Ref]:
    """Map segment index -> the verses being read in that segment."""
    translations = tuple(translations or DEFAULT_MATCH)
    chapters = list(dict.fromkeys((r.book, c) for r in refs for c in r.chapters))
    if not chapters or not bible(translations[0]):
        return {}
    scored = []
    for seg in segments:
        words = set(content_words(seg[2]))
        scored.append((words, _best(words, chapters, translations) if len(words) >= 2 else (0.0, "", 0, 0, 0)))

    found: dict[int, tuple] = {
        i: best for i, (words, best) in enumerate(scored) if len(words) >= 5 and best[0] >= STRONG
    }
    # Short or slightly looser sentences count when they continue a reading next to them.
    changed = True
    while changed:
        changed = False
        for i, (words, best) in enumerate(scored):
            if i in found or best[0] < WEAK or len(words) < 2:
                continue
            for j in (i - 1, i + 1):
                near = found.get(j)
                if near and near[1:3] == best[1:3] and abs(near[3] - best[3]) <= WINDOW + 1:
                    found[i] = best
                    changed = True
                    break
    # Bridge a single unmatched sentence in the middle of a reading (a verse whose
    # wording differs too much between translations to match on its own).
    for i, (words, best) in enumerate(scored):
        before, after = found.get(i - 1), found.get(i + 1)
        if i in found or not before or not after or len(words) > 10:
            continue
        if before[1:3] == after[1:3] and 0 <= after[3] - before[4] <= 2:
            found[i] = (0.0, before[1], before[2], before[4], after[3])
    return {
        i: Ref(book, chapter, first, None, last if last > first else None)
        for i, (_, book, chapter, first, last) in found.items()
    }

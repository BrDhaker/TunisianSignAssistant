"""Word and character error rates on normalized Arabic text."""

import re
import unicodedata
from collections.abc import Sequence

_DIACRITICS = re.compile(r"[\u064B-\u0652\u0670\u0640]")  # harakat, superscript alef, tatweel
_LETTERS = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي"})
_NOT_WORD = re.compile(r"[^\w\s]")


def normalize_arabic(text: str) -> str:
    """Spelling-insensitive form: Derja has no standard orthography, so alef, ya and ta marbuta variants match."""
    text = unicodedata.normalize("NFKC", text)
    text = _DIACRITICS.sub("", text).translate(_LETTERS)
    return " ".join(_NOT_WORD.sub(" ", text).split())


def edit_distance(reference: Sequence[str], hypothesis: Sequence[str]) -> int:
    previous = list(range(len(hypothesis) + 1))
    for i, ref_item in enumerate(reference, start=1):
        current = [i]
        for j, hyp_item in enumerate(hypothesis, start=1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (ref_item != hyp_item)))
        previous = current
    return previous[-1]


def word_errors(reference: str, hypothesis: str) -> tuple[int, int]:
    """(edit distance, reference length) in words, on normalized text."""
    ref, hyp = normalize_arabic(reference).split(), normalize_arabic(hypothesis).split()
    return edit_distance(ref, hyp), len(ref)


def char_errors(reference: str, hypothesis: str) -> tuple[int, int]:
    """(edit distance, reference length) in characters without spaces, on normalized text."""
    ref, hyp = normalize_arabic(reference).replace(" ", ""), normalize_arabic(hypothesis).replace(" ", "")
    return edit_distance(ref, hyp), len(ref)

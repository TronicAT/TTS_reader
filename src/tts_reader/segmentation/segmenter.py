"""Turn a blob of text into a list of sentences.

TTS engines sound best (and stay responsive) when fed one sentence at a time,
so we split on sentence-ending punctuation. This is a deliberately simple,
dependency-free splitter: good enough for M1, easy to replace later with a
proper sentence tokenizer if needed.
"""

from __future__ import annotations

import re

# Abbreviations whose trailing period must NOT end a sentence.
# Finnish first, then a few common Latin/English ones.
_ABBREVIATIONS = {
    "esim",  # esimerkiksi
    "ks",    # katso
    "mm",    # muun muassa
    "ns",    # niin sanottu
    "nk",    # niin kutsuttu
    "jne",   # ja niin edelleen
    "ym",    # ynnä muuta
    "yms",   # ynnä muuta sellaista
    "ko",    # kyseessä oleva
    "tms",   # tai muuta sellaista
    "vrt",   # vertaa
    "huom",  # huomautus
    "n",     # noin
    "nro",   # numero
    "os",    # osoite
    "puh",   # puhelin
    "ti",    # tiistai (and other weekday abbrevs are rare)
    "tri",   # tohtori
    "prof",  # professori
    "s",     # sivu
    "vol",
    "etc",
    "e.g",
    "i.e",
    "mr",
    "mrs",
    "dr",
    "no",
}

# A placeholder we temporarily swap in for "protected" periods so the sentence
# splitter can't break on them, then swap back afterwards.
_DOT = "\u0001"

# Matches a period that directly follows one of our abbreviations (word boundary
# before it), case-insensitive.
_ABBR_RE = re.compile(
    r"\b(" + "|".join(re.escape(a) for a in sorted(_ABBREVIATIONS, key=len, reverse=True)) + r")\.",
    re.IGNORECASE,
)

# A number with a decimal point/comma, e.g. 3.14 or 1.000 — don't split inside.
_NUMBER_DOT_RE = re.compile(r"(\d)\.(\d)")

# Split AFTER . ! ? … (optionally repeated / with closing quote or bracket),
# followed by whitespace.
_SPLIT_RE = re.compile(r"(?<=[.!?…])[\"'»”’)\]]?\s+")


def _para_break(match: re.Match) -> str:
    """Make a paragraph break a sentence boundary.

    If the paragraph already ends in sentence punctuation, keep it as-is;
    otherwise add a period so a heading/line without terminal punctuation
    still gets read as its own unit (and we don't produce a doubled '..').
    """
    last_char = match.group(1)
    if last_char in ".!?…":
        return f"{last_char} \n"
    return f"{last_char}. \n"


def _normalize_whitespace(text: str) -> str:
    """Collapse runs of whitespace, but keep paragraph breaks as sentence ends."""
    # Turn paragraph breaks into a sentence boundary (see _para_break).
    text = re.sub(r"(\S)[ \t]*\n\s*\n+", _para_break, text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", " ", text)
    return text.strip()


def segment_text(text: str) -> list[str]:
    """Split `text` into a list of non-empty, trimmed sentences."""
    if not text or not text.strip():
        return []

    protected = _normalize_whitespace(text)

    # Protect decimals and abbreviation periods from the splitter.
    protected = _NUMBER_DOT_RE.sub(lambda m: f"{m.group(1)}{_DOT}{m.group(2)}", protected)
    protected = _ABBR_RE.sub(lambda m: f"{m.group(1)}{_DOT}", protected)

    parts = _SPLIT_RE.split(protected)

    sentences = []
    for part in parts:
        restored = part.replace(_DOT, ".").strip()
        if restored:
            sentences.append(restored)
    return sentences

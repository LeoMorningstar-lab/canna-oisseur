"""Strain-name cleanup and matching keys.

normalize_name() turns a lab record's product name into a clean strain name,
keeping the original capitalization. key_of() turns any name into the matching
key the app and the build both use (app/js/normalize.js must give the same key).
"""

import re
import unicodedata

# Removed as whole words, case-insensitive, in this order. "Pre" alone is never removed.
NOISE = [
    "lab sample", "test batch", "for testing",
    "pre-roll material", "pre roll material", "pre-roll", "pre roll", "preroll",
    "untrimmed", "trimmed", "bulk", "dry", "flowers", "flower", "buds", "bud",
    "popcorn", "smalls", "shake", "trim", "cured", "tops", "sample", "lot",
    "cultivation", "dried",
]
# Brand or label words that sit in front of a strain name with only a space between them
# (found by matching names whose remainder is already a strain, 12-19). Dropped only as the first word.
LEADING_LABELS = {"trb", "natures", "curaleaf", "sb", "oi"}
# Name segments (between spaced dashes) that are brands, producers or labels, never a strain.
PREFIXES = {
    "unprocessed", "tcvg", "cookies", "motivator", "mix", "each", "summa", "bulk",
    "sativa", "indica", "hybrid", "concentrate", "infused", "premium", "house",
}
# Spaced dashes, underscores and pipes separate a brand, code or label from the strain.
_SEGMENT_SPLIT = re.compile(r"\s+-\s*|\s*-\s+|[_|]")
# A lot or batch code such as ELR110823BLD: no spaces, four or more digits in a row.
_CODE_RE = re.compile(r"^(?=[A-Za-z0-9]*\d{4})[A-Za-z0-9]+$")
_LOT_RE = re.compile(r"\blot\s*#?\s*(?=[A-Za-z0-9-]*\d)[A-Za-z0-9-]+", re.IGNORECASE)
# UTF-8 text that was decoded as Windows-1252 somewhere upstream ("PiÃ±ata").
_MOJIBAKE = ("\u00c3", "\u00e2\u20ac", "\u00c2")
_NOISE_RES = [re.compile(r"(?<!\w)" + re.escape(w) + r"(?!\w)", re.IGNORECASE) for w in NOISE]
_WEIGHT_RE = re.compile(r"\b\d+(\.\d+)?\s?(g|mg|oz|grams?)\b|\b\d+/\d+(\s?(oz|g))?\b", re.IGNORECASE)
_PARENS_RE = re.compile(r"\([^)]*\)")
# Real strain names that contain a noise word; masked so the noise pass leaves them whole.
PROTECTED = ["big bud", "moon flower", "dry ice"]
_PROTECTED_RES = [re.compile(r"(?<!\w)" + re.escape(p) + r"(?!\w)", re.IGNORECASE) for p in PROTECTED]
_LONG_NUMBER_RE = re.compile(r"\b\d{6,}\b")
_OG_RE = re.compile(r"\bo\.g\.?(?=\s|$)", re.IGNORECASE)
_HASH_RE = re.compile(r"(?<=[A-Za-z])#")


def normalize_name(raw: str) -> str:
    text = _repair((raw or "").replace("\ufffd", " ").replace("\x00", ""))
    for segment in _SEGMENT_SPLIT.split(text):
        cleaned = _clean(segment)
        if cleaned and key_of(cleaned) not in PREFIXES and not _CODE_RE.match(cleaned):
            return cleaned
    return ""


def _repair(text: str) -> str:
    if not any(mark in text for mark in _MOJIBAKE):
        return text
    for encoding in ("cp1252", "latin-1"):
        try:
            return text.encode(encoding).decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            continue
    return text


def _clean(text: str) -> str:
    while _PARENS_RE.search(text):  # nested groups take more than one pass
        text = _PARENS_RE.sub(" ", text)
    text = text.split("(", 1)[0].replace(")", " ")
    kept: list[str] = []
    for pattern in _PROTECTED_RES:
        def mask(match: re.Match) -> str:
            kept.append(match.group(0))
            return f"\x00{len(kept) - 1}\x00"
        text = pattern.sub(mask, text)
    text = _LOT_RE.sub(" ", text)
    for pattern in _NOISE_RES:
        text = pattern.sub(" ", text)
    text = _WEIGHT_RE.sub(" ", text)
    text = _LONG_NUMBER_RE.sub(" ", text)
    text = _OG_RE.sub("OG", text)
    text = _HASH_RE.sub(" #", text)
    text = re.sub("\x00(\\d+)\x00", lambda m: kept[int(m.group(1))], text)
    words = text.split()
    if len(words) > 1 and key_of(words[0]) in LEADING_LABELS:
        words = words[1:]
    return " ".join(words).strip(" -_|/.,")


def key_of(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text or "")
    stripped = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]", "", stripped.lower())


# Labels that show up where a strain name should be, but name no strain.
NOT_STRAINS = {"gh", "in", "og", "cbd", "thc", "na", "tbd", "test", "sample", "mix", "mixed", "various", "assorted", "blend"}


def is_strain_name(name: str) -> bool:
    key = key_of(name)
    return len(key) >= 2 and key not in NOT_STRAINS and not key.isdigit()

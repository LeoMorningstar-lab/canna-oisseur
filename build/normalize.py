"""Strain-name cleanup and matching keys.

normalize_name() turns a lab record's product name into a clean strain name,
keeping the original capitalization. key_of() turns any name into the matching
key the app and the build both use (app/js/normalize.js must give the same key).
"""

import re
import unicodedata

# Removed as whole words, case-insensitive, in this order. "Pre" alone is never removed.
NOISE = [
    "pre-roll material", "pre roll material", "pre-roll", "pre roll", "preroll",
    "untrimmed", "trimmed", "bulk", "dry", "flowers", "flower", "buds", "bud",
    "popcorn", "smalls", "shake", "trim", "cured", "tops",
]
# Name segments (between spaced dashes) that are brands, producers or labels, never a strain.
PREFIXES = {
    "unprocessed", "tcvg", "cookies", "motivator", "mix", "each", "summa", "bulk",
    "sativa", "indica", "hybrid", "concentrate", "infused", "premium", "house",
}
_SEGMENT_SPLIT = re.compile(r"\s+-\s*|\s*-\s+")
_NOISE_RES = [re.compile(r"(?<![\w-])" + re.escape(w) + r"(?![\w-])", re.IGNORECASE) for w in NOISE]
_WEIGHT_RE = re.compile(r"\b\d+(\.\d+)?\s?(g|mg|oz|grams?)\b", re.IGNORECASE)
_LONG_NUMBER_RE = re.compile(r"\b\d{6,}\b")
_OG_RE = re.compile(r"\bo\.g\.?(?=\s|$)", re.IGNORECASE)
_HASH_RE = re.compile(r"(?<=[A-Za-z])#")


def normalize_name(raw: str) -> str:
    text = (raw or "").replace("\ufffd", " ")
    for segment in _SEGMENT_SPLIT.split(text):
        cleaned = _clean(segment)
        if cleaned and key_of(cleaned) not in PREFIXES:
            return cleaned
    return ""


def _clean(text: str) -> str:
    text = text.split("(", 1)[0]
    for pattern in _NOISE_RES:
        text = pattern.sub(" ", text)
    text = _WEIGHT_RE.sub(" ", text)
    text = _LONG_NUMBER_RE.sub(" ", text)
    text = _OG_RE.sub("OG", text)
    text = _HASH_RE.sub(" #", text)
    return " ".join(text.split())


def key_of(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text or "")
    stripped = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]", "", stripped.lower())


# Labels that show up where a strain name should be, but name no strain.
NOT_STRAINS = {"gh", "in", "og", "cbd", "thc", "na", "tbd", "test", "sample", "mix", "mixed", "various", "assorted", "blend"}


def is_strain_name(name: str) -> bool:
    key = key_of(name)
    return len(key) >= 2 and key not in NOT_STRAINS

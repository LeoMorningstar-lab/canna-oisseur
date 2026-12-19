"""Load the researched lineage list and the nickname (alias) list.

Every lineage row must cite a source. A file with any bad row is rejected whole,
with every problem listed by line number, so a bad edit never ships quietly.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from datetime import date

from build.normalize import key_of

TYPES = {"Indica", "Mostly indica", "Hybrid", "Mostly sativa", "Sativa", ""}
MAX_AROMA = 5
_PARENT_SPLIT = re.compile(r"\s+[×x]\s+")


class LineageError(ValueError):
    pass


@dataclass
class Lineage:
    name: str
    parents: list[str]
    breeder: str
    type: str
    source_title: str
    source_url: str
    accessed: str
    notes: str
    aroma: list[str] = field(default_factory=list)


def split_parents(text: str) -> list[str]:
    return [p.strip() for p in _PARENT_SPLIT.split(text.strip()) if p.strip()]


def _iso_date(text: str) -> bool:
    try:
        date.fromisoformat(text)
        return True
    except ValueError:
        return False


def load_lineage(path: str) -> dict[str, Lineage]:
    found: dict[str, Lineage] = {}
    problems: list[str] = []
    with open(path, newline="", encoding="utf-8") as handle:
        for line_no, row in enumerate(csv.DictReader(handle), start=2):
            row = {k: (v or "").strip() for k, v in row.items() if k}
            entry = Lineage(
                name=row.get("name", ""),
                parents=split_parents(row.get("parents", "")),
                breeder=row.get("breeder", ""),
                type=row.get("type", ""),
                source_title=row.get("source_title", ""),
                source_url=row.get("source_url", ""),
                accessed=row.get("accessed", ""),
                notes=row.get("notes", ""),
                aroma=[w.strip().lower() for w in row.get("aroma", "").split(";") if w.strip()],
            )
            issues = []
            if not entry.name:
                issues.append("name is empty")
            if not entry.parents:
                issues.append("parents is empty")
            if entry.type not in TYPES:
                issues.append(f"type '{entry.type}' must be Indica, Mostly indica, Hybrid, Mostly sativa, Sativa or empty")
            if len(entry.aroma) > MAX_AROMA:
                issues.append(f"aroma has {len(entry.aroma)} words; at most {MAX_AROMA}")
            if not entry.source_url.startswith("https://"):
                issues.append("source_url must start with https://")
            if not _iso_date(entry.accessed):
                issues.append("accessed must be a date like 2026-12-18")
            key = key_of(entry.name)
            if key and key in found:
                issues.append(f"duplicate of '{found[key].name}'")
            if issues:
                problems.append(f"line {line_no} ({entry.name or 'no name'}): " + "; ".join(issues))
            elif key:
                found[key] = entry
    if problems:
        raise LineageError("lineage.csv has problems:\n" + "\n".join(problems))
    return found


class AliasMap(dict):
    """key_of(alias) -> canonical strain name; .originals keeps each alias as typed."""

    def __init__(self):
        super().__init__()
        self.originals: dict[str, str] = {}


def load_aliases(path: str) -> AliasMap:
    aliases = AliasMap()
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            alias, name = (row.get("alias") or "").strip(), (row.get("name") or "").strip()
            if alias and name:
                aliases[key_of(alias)] = name
                aliases.originals[key_of(alias)] = alias
    return aliases


def load_not_found(path: str) -> set[str]:
    """Strains checked against every allowed source with no published genetics, so they aren't researched twice."""
    keys: set[str] = set()
    problems: list[str] = []
    with open(path, newline="", encoding="utf-8") as handle:
        for line_no, row in enumerate(csv.DictReader(handle), start=2):
            name, checked = (row.get("name") or "").strip(), (row.get("checked") or "").strip()
            if not name or not _iso_date(checked):
                problems.append(f"line {line_no} ({name or 'no name'}): needs a name and a checked date like 2026-12-19")
            else:
                keys.add(key_of(name))
    if problems:
        raise LineageError("lineage-not-found.csv has problems:\n" + "\n".join(problems))
    return keys

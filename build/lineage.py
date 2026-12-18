"""Load the researched lineage list and the nickname (alias) list.

Every lineage row must cite a source. A file with any bad row is rejected whole,
with every problem listed by line number, so a bad edit never ships quietly.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from datetime import date

from build.normalize import key_of

TYPES = {"Indica", "Sativa", "Hybrid", ""}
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
            )
            issues = []
            if not entry.name:
                issues.append("name is empty")
            if not entry.parents:
                issues.append("parents is empty")
            if entry.type not in TYPES:
                issues.append(f"type '{entry.type}' must be Indica, Sativa, Hybrid or empty")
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

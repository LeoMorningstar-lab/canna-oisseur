"""Group lab test rows by strain, attach lineage, and produce the app's strains.json data.

Ranges: 10th to 90th percentile when n >= 5, lowest to highest when n is 3 or 4,
no range below 3. Every strain with 3+ tests or a lineage row is included.
"""

from __future__ import annotations

import statistics
from collections import Counter, defaultdict
from datetime import date
from typing import Iterable

import pandas as pd

from build.lineage import Lineage
from build.normalize import key_of
from build.sources import StateStats, TestRow

MIN_TESTS = 3
EARLIEST_LAB_DATE = "2014-01-01"  # before any of these states' legal markets
MAX_ALIASES = 12
KEEP_UPPER = {"OG", "GG", "GSC", "GMO", "SFV", "NYC", "BX", "AK", "LA", "SF", "UK", "GDP", "CBD", "THC", "XXX", "BC", "PB", "OZ", "OGKB", "MKUL"}


def tidy_case(name: str) -> str:
    """Title-case a name typed all in upper or all in lower case; leave mixed case alone."""
    if name != name.upper() and name != name.lower():
        return name
    words = []
    for word in name.split(" "):
        if word.upper() in KEEP_UPPER or any(ch.isdigit() for ch in word) and word[:1].isalpha():
            words.append(word.upper())
        elif word[:1].isalpha():
            words.append(word[:1].upper() + word[1:].lower())
        else:
            words.append(word.lower())
    return " ".join(words)


def value_range(values: list[float], decimals: int) -> dict | None:
    n = len(values)
    if n < MIN_TESTS:
        return None
    series = pd.Series(values, dtype="float64")
    lo, hi = (series.quantile(0.1), series.quantile(0.9)) if n >= 5 else (series.min(), series.max())
    return {"n": n, "lo": round(float(lo), decimals), "hi": round(float(hi), decimals)}


def _lineage_json(entry: Lineage) -> dict:
    return {
        "parents": entry.parents,
        "breeder": entry.breeder,
        "type": entry.type,
        "aroma": entry.aroma,
        "notes": entry.notes,
        "source": {"title": entry.source_title, "url": entry.source_url, "accessed": entry.accessed},
    }


def aggregate(rows: Iterable[TestRow], lineage: dict[str, Lineage], aliases: dict[str, str],
              today: str | None = None) -> dict:
    def group_key(name: str) -> str:
        key = key_of(name)
        return key_of(aliases[key]) if key in aliases else key

    groups: dict[str, dict] = defaultdict(lambda: {"own": Counter(), "other": Counter(), "rows": []})
    for r in rows:
        own_key = key_of(r.name)
        if not own_key:
            continue
        g = groups[group_key(r.name)]
        g["rows"].append(r)
        (g["own"] if own_key == group_key(r.name) else g["other"])[r.name] += 1

    canonical = {key_of(name): name for name in aliases.values()}
    lineage_by_group = {group_key(entry.name): entry for entry in lineage.values()}
    originals = getattr(aliases, "originals", {})
    alias_spellings: dict[str, list[str]] = defaultdict(list)
    for alias_key, target in aliases.items():
        if alias_key in originals:
            alias_spellings[key_of(target)].append(originals[alias_key])

    strains, used_dates = [], []
    for key in set(groups) | set(lineage_by_group):
        g = groups.get(key, {"own": Counter(), "other": Counter(), "rows": []})
        entry = lineage_by_group.get(key)
        if len(g["rows"]) < MIN_TESTS and entry is None:
            continue
        if entry is not None:
            name = entry.name
        elif g["own"]:
            name = tidy_case(g["own"].most_common(1)[0][0])
        else:
            name = canonical.get(key) or tidy_case(g["other"].most_common(1)[0][0])

        seen = {key_of(name)}
        aka = []
        spellings = [s for s, _ in (g["own"] + g["other"]).most_common()]
        for spelling in spellings + alias_spellings.get(key, []):
            k = key_of(spelling)
            if k and k not in seen:
                seen.add(k)
                aka.append(tidy_case(spelling))
        terp_values: dict[str, list[float]] = defaultdict(list)
        for r in g["rows"]:
            for terp, value in r.terpenes.items():
                terp_values[terp].append(value)
            if r.date and EARLIEST_LAB_DATE <= r.date <= (today or date.today().isoformat()):
                used_dates.append(r.date)
        terpenes = []
        for terp, values in terp_values.items():
            rng = value_range(values, 2)
            if rng:
                terpenes.append({"id": terp, "n": rng["n"], "lo": rng["lo"],
                                 "med": round(statistics.median(values), 2), "hi": rng["hi"]})
        terpenes.sort(key=lambda t: (-t["med"], t["id"]))
        strains.append({
            "key": key,
            "name": name,
            "aliases": aka[:MAX_ALIASES],
            "tests": len(g["rows"]),
            "states": sorted({r.state.upper() for r in g["rows"]}),
            "terpStates": sorted({r.state.upper() for r in g["rows"] if r.terpenes}),
            "thc": value_range([r.thc for r in g["rows"] if r.thc is not None], 1),
            "cbd": value_range([r.cbd for r in g["rows"] if r.cbd is not None], 1),
            "terpenes": terpenes,
            "lineage": _lineage_json(entry) if entry else None,
        })
    strains.sort(key=lambda s: (-s["tests"], s["name"].lower()))
    return {
        "generated": today or date.today().isoformat(),
        "labDates": {"from": min(used_dates), "to": max(used_dates)} if used_dates else None,
        "strains": strains,
    }


def write_report(stats_by_state: dict[str, StateStats], data: dict, path: str,
                 single_names: Counter | None = None, not_found: set[str] = frozenset()) -> None:
    md = lambda text: str(text).replace("|", "\\|")
    dates = data["labDates"]
    span = f"{dates['from']} to {dates['to']}" if dates else "none"
    lines = ["# Canna-oisseur build report", "", f"Generated {data['generated']}; "
             f"{len(data['strains'])} strains; lab dates {span}.", "",
             "## Per state", "",
             "| state | rows read | flower rows | named rows | rows with terpenes | median myrcene | median limonene |",
             "|---|---|---|---|---|---|---|"]
    for state, st in stats_by_state.items():
        if st.missing:
            lines.append(f"| {state} | missing | | | | | |")
            continue
        if st.error:
            lines.append(f"| {state} | failed: {st.error.replace('|', '/')} | | | | | |")
            continue
        med = lambda v: f"{statistics.median(v):.3f}" if v else ""
        lines.append(f"| {state} | {st.rows_read} | {st.flower_rows} | {st.named_rows} | "
                     f"{st.terpene_rows} | {med(st.myrcene)} | {med(st.limonene)} |")
    lines += ["", "## Product types (top 10 per state)", ""]
    for state, st in stats_by_state.items():
        if not st.missing and not st.error:
            top = ", ".join(f"{name or '(blank)'} ({count})" for name, count in st.product_types.most_common(10))
            lines.append(f"- {state}: {top}")
    lines += ["", "## Research queue (most-tested strains with no genetics row and not yet checked)", "",
              "| rank | name | tests | states |", "|---|---|---|---|"]
    queue = [s for s in data["strains"] if not s["lineage"] and s["key"] not in not_found][:500]
    for i, s in enumerate(queue, 1):
        lines.append(f"| {i} | {md(s['name'])} | {s['tests']} | {', '.join(s['states'])} |")
    lines += ["", "## Alias candidates (names seen only once or twice)", ""]
    for name, count in (single_names or Counter()).most_common(50):
        lines.append(f"- {md(name)} ({count})")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")

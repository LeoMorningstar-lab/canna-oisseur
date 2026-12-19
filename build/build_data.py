"""Build app/data/strains.json and a Markdown report from the state lab files.

Usage:
  python build/build_data.py --input-dir sources --lineage data/lineage.csv \
      --aliases data/aliases.csv --out app/data/strains.json --report build-report.md
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from build.aggregate import aggregate, write_report  # noqa: E402
from build.lineage import load_aliases, load_lineage, load_not_found  # noqa: E402
from build.normalize import key_of  # noqa: E402
from build.sources import STATES, StateStats, read_state  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input-dir", required=True)
    parser.add_argument("--lineage", required=True)
    parser.add_argument("--not-found", help="strains checked with no published genetics")
    parser.add_argument("--aliases", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args(argv)

    lineage = load_lineage(args.lineage)
    aliases = load_aliases(args.aliases)
    rows, stats = [], {}
    for state in STATES:
        path = Path(args.input_dir) / f"{state}-results-latest.csv"
        stats[state] = StateStats()
        if not path.exists():
            stats[state].missing = True
            print(f"{state}: file missing, skipped")
            continue
        try:
            state_rows = list(read_state(str(path), state, stats=stats[state]))
        except Exception as exc:  # one bad file must not sink the other states
            stats[state] = StateStats(error=f"{type(exc).__name__}: {exc}"[:200])
            print(f"::warning::{state} could not be read: {stats[state].error}")
            continue
        rows.extend(state_rows)
        print(f"{state}: {len(state_rows)} flower rows")

    data = aggregate(rows, lineage, aliases)
    included = {s["key"] for s in data["strains"]}

    def group_key(name: str) -> str:
        key = key_of(name)
        return key_of(aliases[key]) if key in aliases else key

    rare = Counter(r.name for r in rows if group_key(r.name) not in included)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    not_found = load_not_found(args.not_found) if args.not_found else set()
    write_report(stats, data, args.report, rare, not_found=not_found)
    print(f"{len(data['strains'])} strains written to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

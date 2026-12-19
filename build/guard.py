"""Floor check before deploy: refuse to publish a build that lost most of its data.

The service worker replaces every installed copy with whatever is deployed, so a bad
upstream file (a malformed line, a renamed column) must stop the run here, not reach phones.
Usage: python build/guard.py PREVIOUS_STRAINS_JSON NEW_STRAINS_JSON
"""

import json
import sys
from collections import Counter
from pathlib import Path

MIN_TOTAL_RATIO = 0.8    # the new build keeps at least 80% of the last published strain count
MIN_STATE_RATIO = 0.5    # and every sizable state keeps at least half its strains
MIN_STATE_STRAINS = 100  # states smaller than this are not checked on their own


def _state_counts(data: dict, field: str = "states") -> Counter:
    return Counter(state for strain in data.get("strains", []) for state in strain.get(field) or [])


def load_exceptions(path: str, today: str | None = None) -> set[str]:
    """States allowed to shrink until a date, for a deliberate cleanup (data/floor-exceptions.csv: state,until,reason)."""
    import csv
    from datetime import date

    today = today or date.today().isoformat()
    if not Path(path).exists():
        return set()
    with open(path, newline="", encoding="utf-8") as handle:
        return {row["state"].strip().lower() for row in csv.DictReader(handle) if row.get("until", "") >= today}


def floor_problems(previous: dict | None, current: dict, allowed: set[str] = frozenset()) -> list[str]:
    if not previous or not previous.get("strains"):
        return []
    problems = []
    # A state allowed to shrink doesn't count toward the total either; strains it shares with others still do.
    counted = lambda d: sum(1 for s in d.get("strains", [])
                            if not s.get("states") or any(st.lower() not in allowed for st in s["states"]))
    old_total, new_total = counted(previous), counted(current)
    if new_total < MIN_TOTAL_RATIO * old_total:
        problems.append(f"strain count fell from {old_total} to {new_total} (floor {MIN_TOTAL_RATIO:.0%})")
    for field, what in (("states", "strains"), ("terpStates", "strains with terpene results")):
        # Terpenes too: a renamed terpene column would empty them while every strain still appears.
        old_states, new_states = _state_counts(previous, field), _state_counts(current, field)
        for state, old in sorted(old_states.items()):
            new = new_states.get(state, 0)
            if state.lower() not in allowed and old >= MIN_STATE_STRAINS and new < MIN_STATE_RATIO * old:
                problems.append(f"{state}: {what} fell from {old} to {new}")
    return problems


def main(argv: list[str]) -> int:
    previous_path, current_path = Path(argv[0]), Path(argv[1])
    previous = json.loads(previous_path.read_text(encoding="utf-8")) if previous_path.exists() else None
    allowed = load_exceptions(argv[2]) if len(argv) > 2 else set()
    for state in sorted(allowed):
        print(f"Floor check: {state} may shrink this run (data/floor-exceptions.csv)")
    problems = floor_problems(previous, json.loads(current_path.read_text(encoding="utf-8")), allowed)
    for problem in problems:
        print(f"::error::Not publishing: {problem}")
    print("Floor check passed" if not problems else "Floor check failed; the last published data stays live")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

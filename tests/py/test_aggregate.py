import json
import shutil
import subprocess
import sys
from pathlib import Path

from build.aggregate import aggregate
from build.lineage import Lineage
from build.normalize import key_of
from build.sources import TestRow

ROOT = Path(__file__).parents[2]


def row(name, thc=20.0, state="mi", terpenes=None, date="2022-01-01"):
    return TestRow(state=state, date=date, raw_name=name, name=name, thc=thc, cbd=None, terpenes=terpenes or {})


def lineage(name, parents):
    return {key_of(name): Lineage(name, parents, "Example Breeder", "Hybrid", "Example page",
                                  "https://example.org/x", "2026-12-18", "")}


def by_key(data):
    return {s["key"]: s for s in data["strains"]}


def test_percentile_range_five_or_more():
    data = aggregate([row("Blue Dream", thc=v) for v in [10, 20, 30, 40, 50]], {}, {})
    thc = by_key(data)["bluedream"]["thc"]
    assert thc == {"n": 5, "lo": 14.0, "hi": 46.0}


def test_min_max_for_three_or_four():
    data = aggregate([row("Blue Dream", thc=v) for v in [18, 20, 25]], {}, {})
    assert by_key(data)["bluedream"]["thc"] == {"n": 3, "lo": 18.0, "hi": 25.0}


def test_no_range_under_three():
    two = [row("Blue Dream"), row("Blue Dream")]
    assert "bluedream" not in by_key(aggregate(two, {}, {}))
    data = aggregate(two, lineage("Blue Dream", ["Blueberry", "Haze"]), {})
    strain = by_key(data)["bluedream"]
    assert strain["tests"] == 2 and strain["thc"] is None


def test_alias_merges_groups():
    rows = [row("GSC")] * 3 + [row("Girl Scout Cookies")] * 3
    data = aggregate(rows, {}, {"gsc": "Girl Scout Cookies"})
    strain = by_key(data)["girlscoutcookies"]
    assert strain["name"] == "Girl Scout Cookies"
    assert strain["tests"] == 6
    assert "GSC" in strain["aliases"]
    assert "gsc" not in by_key(data)


def test_numbering_variants_merge():
    rows = [row("Gelato #33")] * 2 + [row("Gelato 33")] + [row("Gelato #41")] * 3
    strains = by_key(aggregate(rows, {}, {}))
    assert strains["gelato33"]["tests"] == 3
    assert strains["gelato33"]["name"] == "Gelato #33"
    assert strains["gelato41"]["tests"] == 3


def test_lineage_only_strain():
    data = aggregate([], lineage("Apple Fritter", ["Sour Apple", "Animal Cookies"]), {})
    strain = by_key(data)["applefritter"]
    assert strain["tests"] == 0
    assert strain["terpenes"] == []
    assert strain["thc"] is None and strain["cbd"] is None
    assert strain["lineage"]["parents"] == ["Sour Apple", "Animal Cookies"]
    assert strain["lineage"]["source"]["url"] == "https://example.org/x"


def test_display_name_title_cased():
    data = aggregate([row("MRS MAC")] * 3 + [row("og kush")] * 3, {}, {})
    strains = by_key(data)
    assert strains["mrsmac"]["name"] == "Mrs Mac"
    assert strains["ogkush"]["name"] == "OG Kush"


def test_terpenes_sorted_and_states_and_dates():
    rows = [
        row("Blue Dream", state="nv", terpenes={"beta_myrcene": 0.5, "d_limonene": 0.2}, date="2021-01-02"),
        row("Blue Dream", state="nv", terpenes={"beta_myrcene": 0.7, "d_limonene": 0.3}, date="2021-03-04"),
        row("Blue Dream", state="mi", terpenes={"beta_myrcene": 0.6, "d_limonene": 0.1}, date="2020-06-22"),
        row("Blue Dream", state="md", date="2021-02-01"),
    ]
    data = aggregate(rows, {}, {})
    strain = by_key(data)["bluedream"]
    assert [t["id"] for t in strain["terpenes"]] == ["beta_myrcene", "d_limonene"]
    assert strain["terpenes"][0] == {"id": "beta_myrcene", "n": 3, "lo": 0.5, "med": 0.6, "hi": 0.7}
    assert strain["states"] == ["MD", "MI", "NV"]
    assert strain["terpStates"] == ["MI", "NV"]
    assert data["labDates"] == {"from": "2020-06-22", "to": "2021-03-04"}


def test_cli_smoke(tmp_path):
    src = tmp_path / "in"
    src.mkdir()
    for st in ["nv", "mi", "ny", "md"]:
        shutil.copy(ROOT / "tests" / "fixtures" / f"{st}-sample.csv", src / f"{st}-results-latest.csv")
    out, report = tmp_path / "s.json", tmp_path / "r.md"
    result = subprocess.run(
        [sys.executable, str(ROOT / "build" / "build_data.py"), "--input-dir", str(src),
         "--lineage", str(ROOT / "data" / "lineage.csv"), "--aliases", str(ROOT / "data" / "aliases.csv"),
         "--not-found", str(ROOT / "data" / "lineage-not-found.csv"),
         "--out", str(out), "--report", str(report)],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert set(data) == {"generated", "labDates", "strains"}
    text = report.read_text(encoding="utf-8")
    assert "Research queue" in text and "| nv |" in text and "missing" in text
    assert "## Product types" in text and "Marijuana Flowers/Buds (1)" in text and "Infused Edible (1)" in text


def test_cli_one_bad_state_file_is_reported_not_fatal(tmp_path):
    src = tmp_path / "in"
    src.mkdir()
    shutil.copy(ROOT / "tests" / "fixtures" / "mi-sample.csv", src / "mi-results-latest.csv")
    (src / "md-results-latest.csv").write_text('date_tested,strain_name,product_type\n"unclosed,Buds\n', encoding="utf-8")
    out, report = tmp_path / "s.json", tmp_path / "r.md"
    result = subprocess.run(
        [sys.executable, str(ROOT / "build" / "build_data.py"), "--input-dir", str(src),
         "--lineage", str(ROOT / "data" / "lineage.csv"), "--aliases", str(ROOT / "data" / "aliases.csv"),
         "--out", str(out), "--report", str(report)],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "::warning::md" in result.stdout
    assert "| md | failed:" in report.read_text(encoding="utf-8")


def test_implausible_dates_ignored_for_lab_dates():
    rows = [row("Blue Dream", date="2008-11-12"), row("Blue Dream", date="2021-05-01"), row("Blue Dream", date="2022-02-02")]
    assert aggregate(rows, {}, {})["labDates"] == {"from": "2021-05-01", "to": "2022-02-02"}


def test_lineage_json_carries_aroma_and_notes():
    entry = Lineage("Apple Fritter", ["Sour Apple", "Animal Cookies"], "Lumpy", "Hybrid", "t",
                    "https://example.org/a", "2026-12-19", "also sold as X", aroma=["apple", "vanilla"])
    lin = aggregate([], {"applefritter": entry}, {})["strains"][0]["lineage"]
    assert lin["aroma"] == ["apple", "vanilla"] and lin["notes"] == "also sold as X"


def test_report_queue_skips_strains_checked_and_not_found(tmp_path):
    from build.aggregate import write_report
    data = aggregate([row("Chocolope")] * 3 + [row("Runtz")] * 3, {}, {})
    out = tmp_path / "r.md"
    write_report({}, data, str(out), not_found={"chocolope"})
    queue = out.read_text(encoding="utf-8").split("## Research queue")[1].split("## ")[0]
    assert "Runtz" in queue and "Chocolope" not in queue


def test_report_formats_dates_and_escapes_pipes(tmp_path):
    from build.aggregate import write_report
    data = aggregate([row("Foo | Bar")] * 3, {}, {})
    out = tmp_path / "r.md"
    write_report({}, data, str(out))
    text = out.read_text(encoding="utf-8")
    assert "{'from'" not in text
    assert "Foo \\| Bar" in text


def test_tidy_case_keeps_known_abbreviations():
    from build.aggregate import tidy_case
    assert tidy_case("OGKB") == "OGKB" and tidy_case("mkul") == "MKUL"

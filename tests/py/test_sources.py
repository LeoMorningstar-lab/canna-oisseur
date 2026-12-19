from dataclasses import replace
from pathlib import Path

import pytest

from build.sources import STATES, read_state

FIX = Path(__file__).parents[1] / "fixtures"


def rows(name, state, config=None):
    return list(read_state(str(FIX / name), state, config))


def test_nv_reads_flower_only():
    got = rows("nv-sample.csv", "nv")
    assert len(got) == 1
    row = got[0]
    assert row.name == "Cherry Kush"
    assert row.thc == pytest.approx(22.85, abs=0.01)
    assert row.terpenes == {"beta_myrcene": 0.13, "d_limonene": 0.16, "beta_caryophyllene": 0.66, "linalool": 0.21}
    assert row.date == "2021-01-19"
    assert row.state == "nv"


def test_mi_thc_only_includes_preroll_material():
    got = rows("mi-sample.csv", "mi")
    assert [r.name for r in got] == ["Tropicana Cookies #21", "Skunkberry"]
    assert all(r.terpenes == {} for r in got)
    assert got[0].thc == pytest.approx(20.891)


def test_results_mode_units_and_synonyms():
    config = replace(STATES["ny"], terp_mode="results")
    got = rows("ny-sample.csv", "ny", config)
    assert got[0].name == "Gelato Cake"
    assert got[0].terpenes == {"alpha_pinene": 0.5, "d_limonene": 0.4}


def test_out_of_range_terpene_dropped():
    got = rows("ny-sample.csv", "ny")
    papa = [r for r in got if r.name == "Papa Smurf"][0]
    assert "beta_myrcene" not in papa.terpenes
    assert papa.terpenes == {"d_limonene": 0.3}


def test_md_formula_and_us_date():
    got = rows("md-sample.csv", "md")
    assert got[0].thc == pytest.approx(32.68, abs=0.01)
    assert got[0].date == "2023-10-10"


def test_ut_terpenes_enabled():
    # First full build: Utah reports percent (median myrcene 0.33, total terpenes about 1.2).
    assert STATES["ut"].terpenes_enabled is True


def test_flower_labels_from_first_build():
    assert "Small/Popcorn Buds" in STATES["nv"].flower_types
    assert {"Flower", "Packaged Flower", "Bulk Flower"} <= STATES["ut"].flower_types
    assert "Flower, Inhalable" in STATES["ca"].flower_types
    assert "flower" in STATES["ma"].flower_types
    assert {"Flower", "Flower Inhalable"} <= STATES["fl"].flower_types


def test_invalid_utf8_bytes_do_not_stop_the_read(tmp_path):
    path = tmp_path / "nv-bad-bytes.csv"
    header = b"product_name,product_type,date_tested,delta_9_thc,thca,beta_myrcene\n"
    path.write_bytes(header + b"Cherry Kush \x86,Marijuana Flowers/Buds,2021-01-19,0.16,25.87,0.13\n"
                     + b"Blue Dream,Marijuana Flowers/Buds,2021-01-20,0.2,20.0,0.3\n")
    got = list(read_state(str(path), "nv"))
    assert [r.name for r in got] == ["Cherry Kush", "Blue Dream"]


def test_mixed_timezone_dates(tmp_path):
    path = tmp_path / "nv-mixed-tz.csv"
    path.write_text(
        "product_name,product_type,date_tested,delta_9_thc,thca\n"
        "Cherry Kush,Marijuana Flowers/Buds,2021-01-19T10:00:00-08:00,0.16,25.87\n"
        "Blue Dream,Marijuana Flowers/Buds,2021-01-20,0.2,20.0\n",
        encoding="utf-8",
    )
    assert [r.date for r in read_state(str(path), "nv")] == ["2021-01-19", "2021-01-20"]


def test_malformed_line_is_skipped_not_fatal(tmp_path):
    lines = (FIX / "nv-sample.csv").read_text(encoding="utf-8").splitlines()
    bad = tmp_path / "nv.csv"
    bad.write_text("\n".join(lines + [lines[1] + ",extra,fields"]) + "\n", encoding="utf-8")
    assert len(list(read_state(str(bad), "nv"))) == len(rows("nv-sample.csv", "nv"))


def test_plausible_thc_drops_near_zero_unless_cbd_dominant():
    from build.sources import plausible_thc
    assert plausible_thc(0.0, None) is None
    assert plausible_thc(0.8, 0.1) is None
    assert plausible_thc(0.4, 10.0) == 0.4
    assert plausible_thc(21.5, None) == 21.5
    assert plausible_thc(None, 5.0) is None


def test_terpene_entries_match_any_case_and_w_w_units():
    from build.sources import _terpenes_from_results
    cell = [{"analysis": "Terpenes", "key": "beta_myrcene", "value": "0.52", "units": "% w/w"},
            {"analysis": "terpenes", "key": "d_limonene", "value": "0.3", "units": "%w/w"}]
    assert _terpenes_from_results(cell) == {"beta_myrcene": 0.52, "d_limonene": 0.3}

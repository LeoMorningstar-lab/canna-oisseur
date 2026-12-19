import csv

import pytest

from build.ct_registry import convert, ct_strain_name, is_preroll
from build.sources import read_state


@pytest.mark.parametrize("raw, name", [
    ("FIND. Whole Flower 3.5g Bomboloni (I) 01793 TC 39.965%", "Bomboloni"),
    ("Savvy Flower 3.5g OG Durban H 28208", "OG Durban"),
    ("Comffy|Flower 7g|Night Cap 00436", "Night Cap"),
    ("Sunshine Daydream Flower T29.61% I 01202", "Sunshine Daydream"),
    ("Rythm 3.5g Blueberry Diesel (S) 02081", "Blueberry Diesel"),
    ("Lung Buster Whole Flower 3.5g (H) 00806", "Lung Buster"),
    ("Curaleaf Whole Flower 3.5g Rare Darkness (I)", "Rare Darkness"),
    ("MF-107 Flower T23.90% S 01203", "MF-107"),
    ("Brix Cannabis Permanent Marker 3.5g 00412", "Permanent Marker"),
    ("all:hours Mule Fuel part:timers 7g 01022", "Mule Fuel"),
    ("Some Serious Lemon OG 3.5g 00175", "Lemon OG"),
    ("SF Durban Z 3.5g 00901", "Durban Z"),
    ("Small Cherry Maui Wowie 14g 00377", "Cherry Maui Wowie"),
    ("Lexikan Flower T31 SC 25012", "Lexikan"),
    ("Ivory FL 3.5g 00222", "Ivory"),
    ("Indicol BC 29.11 NDC: C0040000123", "Indicol BC"),
    ("Purple Punch 2.0 3.5g 00410", "Purple Punch 2.0"),
    ("Brand 3.5g Moon Flower (I) 00123", "Moon Flower"),
    ("Lemon Haze 1/8 oz 00456", "Lemon Haze"),
])
def test_ct_strain_name(raw, name):
    assert ct_strain_name(raw) == name


@pytest.mark.parametrize("name", [
    "Lexikan 1g PR 00123", "AGL 5 Pack Minis Animal Face 20711", "Zuava Shorties 2g/5pk",
    "Ice Cream Cake Minis 0.4g 20pk", "Colorado Haze Infused PR", "Green G PR Minis 0311", "Blue Doobies 5 x .5g",
])
def test_connecticut_preroll_words(name):
    assert is_preroll(name)


def test_cone_in_a_strain_name_is_not_a_preroll():
    assert not is_preroll("Snow Cone 3.5g 00999")


def test_prerolls_are_recognized():
    assert is_preroll("Some Serious Lemon OG 1g Pre-Roll 00175")
    assert is_preroll("Let's Burn GovernMint Oasis 5 x .5g Pre-roll Pack 0201")
    assert not is_preroll("Rythm 3.5g Blueberry Diesel (S) 02081")


def test_convert_feeds_the_normal_reader(tmp_path):
    src = tmp_path / "ct-registry.csv"
    cols = ["brand_name", "dosage_form", "approval_date", "tetrahydrocannabinol_thc", "tetrahydrocannabinol_acid_thca",
            "cannabidiols_cbd", "cannabidiol_acid_cbda", "b_myrcene", "limonene", "b_caryophyllene", "linalool_lin"]
    with open(src, "w", newline="", encoding="utf-8") as handle:
        w = csv.writer(handle)
        w.writerow(cols)
        w.writerow(["Rythm 3.5g Blueberry Diesel (S) 02081", "Usable Marijuana", "2026-12-17T00:00:00.000",
                    "0.716", "31.380", "0", "0", "1.23", "0", "", "0.2"])
        w.writerow(["Some Serious Lemon OG 1g Pre-Roll 00175", "Usable Marijuana", "2026-12-18T00:00:00.000",
                    "0.903", "19.444", "0", "0", "", "", "", ""])
        w.writerow(["BUDR Vape 4803", "Vape Cartridge", "2025-03-14T00:00:00.000", "85.94", "0", "0", "0", "", "", "", ""])
    out = tmp_path / "ct-results-latest.csv"
    assert convert(str(src), str(out)) == 1
    rows = list(read_state(str(out), "ct"))
    assert len(rows) == 1
    row = rows[0]
    assert row.name == "Blueberry Diesel"
    assert row.thc == pytest.approx(0.716 + 0.877 * 31.38, abs=0.01)
    assert row.terpenes == {"beta_myrcene": 1.23, "linalool": 0.2}


def test_one_batch_registered_several_ways_counts_once(tmp_path):
    src = tmp_path / "ct-registry.csv"
    cols = ["brand_name", "dosage_form", "approval_date", "tetrahydrocannabinol_thc", "tetrahydrocannabinol_acid_thca",
            "cannabidiols_cbd", "cannabidiol_acid_cbda", "b_myrcene"]
    with open(src, "w", newline="", encoding="utf-8") as handle:
        w = csv.writer(handle)
        w.writerow(cols)
        for name in ["A1 Haze Flower T21.97% H 24816", "A1 Haze SC T21.97% H 24817", "A1 Haze GR T21.97% H 24819"]:
            w.writerow([name, "Usable Marijuana", "2026-01-05T00:00:00.000", "0.5", "24.5", "0", "0", "0.4"])
        w.writerow(["A1 Haze Flower T23.10% H 25001", "Usable Marijuana", "2026-03-01T00:00:00.000", "0.6", "25.8", "0", "0", "0.5"])
    assert convert(str(src), str(tmp_path / "out.csv")) == 2

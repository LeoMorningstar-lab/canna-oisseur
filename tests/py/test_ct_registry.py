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
    ("AGL 5 Pack Minis Animal Face 20711", "Animal Face"),
    ("Brix Cannabis Permanent Marker 3.5g 00412", "Permanent Marker"),
    ("all:hours Mule Fuel part:timers 7g 01022", "Mule Fuel"),
    ("Some Serious Lemon OG 3.5g 00175", "Lemon OG"),
    ("SF Durban Z 3.5g 00901", "Durban Z"),
    ("Small Cherry Maui Wowie 14g 00377", "Cherry Maui Wowie"),
    ("Green G PR Minis 0311", "Green G"),
])
def test_ct_strain_name(raw, name):
    assert ct_strain_name(raw) == name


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

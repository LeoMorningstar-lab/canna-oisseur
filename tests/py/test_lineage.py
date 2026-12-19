from pathlib import Path

import pytest

from build.lineage import LineageError, load_aliases, load_lineage

ROOT = Path(__file__).parents[2]
FIX = ROOT / "tests" / "fixtures"
HEADER = "name,parents,breeder,type,source_title,source_url,accessed,notes\n"


def test_parents_split_both_separators():
    lin = load_lineage(str(FIX / "lineage-good.csv"))
    assert lin["bluedream"].parents == ["Blueberry", "Haze"]
    assert lin["bluedreamalt"].parents == ["Blueberry", "Haze"]
    assert lin["landracetest"].parents == ["Unknown"]
    assert lin["bluedream"].type == "Hybrid"


def test_bad_rows_reported_with_line_numbers():
    with pytest.raises(LineageError) as err:
        load_lineage(str(FIX / "lineage-bad.csv"))
    message = str(err.value)
    assert "line 3" in message and "line 4" in message
    assert "line 2" not in message


def test_duplicate_keys_rejected(tmp_path):
    path = tmp_path / "dup.csv"
    path.write_text(
        HEADER
        + "Gelato #33,Sunset Sherbet × Thin Mint GSC,Example,Hybrid,Page,https://example.org/a,2026-12-18,\n"
        + "Gelato 33,Sunset Sherbet × Thin Mint GSC,Example,Hybrid,Page,https://example.org/b,2026-12-18,\n",
        encoding="utf-8",
    )
    with pytest.raises(LineageError) as err:
        load_lineage(str(path))
    assert "line 3" in str(err.value)


def test_aliases_keyed():
    aliases = load_aliases(str(ROOT / "data" / "aliases.csv"))
    assert aliases["gsc"] == "Girl Scout Cookies"
    assert aliases["dosidos"] == "Do Si Do"


def test_shipped_lineage_file_is_valid():
    load_lineage(str(ROOT / "data" / "lineage.csv"))


GENETICS_HEADER = "name,parents,breeder,type,aroma,source_title,source_url,accessed,notes\n"


def test_aroma_words_and_mostly_types(tmp_path):
    path = tmp_path / "lin.csv"
    path.write_text(GENETICS_HEADER + "Chocolope,Chocolate Thai × Cannalope Haze,DNA Genetics,Mostly sativa,"
                    "Cocoa; coffee; melon,DNA Genetics: Chocolope,https://example.org/c,2026-12-19,\n", encoding="utf-8")
    entry = load_lineage(str(path))["chocolope"]
    assert entry.type == "Mostly sativa" and entry.aroma == ["cocoa", "coffee", "melon"]


def test_too_many_aroma_words_and_loose_type_rejected(tmp_path):
    path = tmp_path / "lin.csv"
    path.write_text(GENETICS_HEADER + "X,A × B,Br,Sativa dominant,a;b;c;d;e;f,T,https://example.org/x,2026-12-19,\n",
                    encoding="utf-8")
    with pytest.raises(LineageError) as err:
        load_lineage(str(path))
    assert "type" in str(err.value) and "aroma" in str(err.value)


def test_load_not_found(tmp_path):
    from build.lineage import load_not_found
    path = tmp_path / "nf.csv"
    path.write_text("name,checked\nChocolope Parfait #5,2026-12-19\n", encoding="utf-8")
    assert load_not_found(str(path)) == {"chocolopeparfait5"}
    path.write_text("name,checked\nX,yesterday\n", encoding="utf-8")
    with pytest.raises(LineageError):
        load_not_found(str(path))


def test_shipped_not_found_file_is_valid():
    from build.lineage import load_not_found
    load_not_found(str(ROOT / "data" / "lineage-not-found.csv"))

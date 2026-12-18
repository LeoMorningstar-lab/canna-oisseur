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

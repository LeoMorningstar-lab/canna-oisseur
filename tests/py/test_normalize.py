import json
from pathlib import Path

import pytest

from build.normalize import key_of, normalize_name

CASES = json.loads((Path(__file__).parents[1] / "fixtures" / "names.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("raw,display,key", CASES)
def test_normalize_name(raw, display, key):
    assert normalize_name(raw) == display


@pytest.mark.parametrize("raw,display,key", CASES)
def test_key_of(raw, display, key):
    assert key_of(display) == key


@pytest.mark.parametrize("name,ok", [
    ("Gh", False), ("A", False), ("In", False), ("OG", False), ("CBD", False), ("", False),
    ("G6", True), ("C99", True), ("G13", True), ("24k", True), ("Blue Dream", True),
])
def test_is_strain_name(name, ok):
    from build.normalize import is_strain_name
    assert is_strain_name(name) is ok


def test_digits_only_name_is_not_a_strain():
    from build.normalize import is_strain_name
    assert is_strain_name("100") is False
    assert is_strain_name("707 Headband") is True


def test_stray_control_characters_cannot_break_a_state():
    from build.normalize import normalize_name
    assert normalize_name("Blue\x000\x00 Dream") == "Blue0 Dream"

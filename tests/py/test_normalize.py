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

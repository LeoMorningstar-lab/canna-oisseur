"""Read one state's lab-results CSV (Cannlytics cannabis_results) into TestRow records.

Only flower is kept, as each state's product_type labels it. Terpenes come out in
percent, THC and CBD as total percentages. Values outside the sanity limits are dropped.
"""

from __future__ import annotations

import ast
import json
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Iterator

import pandas as pd

from build.normalize import is_strain_name, normalize_name

TERPENE_IDS = {
    "alpha_pinene", "beta_pinene", "beta_myrcene", "d_limonene", "beta_caryophyllene",
    "alpha_humulene", "linalool", "terpinolene", "alpha_ocimene", "beta_ocimene",
    "alpha_bisabolol", "nerolidol", "caryophyllene_oxide", "guaiol", "valencene",
    "camphene", "delta_3_carene", "eucalyptol", "alpha_terpineol", "fenchol",
    "borneol", "geraniol",
}
SYNONYMS = {
    "limonene": "d_limonene", "myrcene": "beta_myrcene", "caryophyllene": "beta_caryophyllene",
    "humulene": "alpha_humulene", "trans_nerolidol": "nerolidol", "cineole": "eucalyptol",
    "1_8_cineole": "eucalyptol", "terpineol": "alpha_terpineol",
}
UNIT_FACTORS = {"percent": 1.0, "%": 1.0, "% w/w": 1.0, "%w/w": 1.0, "w/w %": 1.0, "mg/g": 0.1, "ppm": 0.0001}
TERPENE_MAX, THC_MAX, CBD_MAX = 10.0, 40.0, 30.0
THCA_FACTOR = 0.877  # decarboxylation: THCA weight to THC weight (same factor for CBDA to CBD)
EMPTY_NAMES = {"n/a", "na", "none", "unknown", "null"}
CHUNK_ROWS = 50_000


@dataclass(frozen=True)
class StateConfig:
    name_cols: tuple[str, ...]
    flower_types: frozenset[str]
    terp_mode: str  # "columns" | "results" | "none"
    terpenes_enabled: bool
    thc_mode: str  # "total" | "formula" | "total_or_formula"


@dataclass
class TestRow:
    state: str
    date: str
    raw_name: str
    name: str
    thc: float | None
    cbd: float | None
    terpenes: dict[str, float] = field(default_factory=dict)

    __test__ = False  # not a pytest test class


@dataclass
class StateStats:
    rows_read: int = 0
    flower_rows: int = 0
    named_rows: int = 0
    terpene_rows: int = 0
    myrcene: list[float] = field(default_factory=list)
    limonene: list[float] = field(default_factory=list)
    missing: bool = False
    error: str = ""
    product_types: Counter = field(default_factory=Counter)


def _cfg(names, flowers, terp_mode, thc_mode, enabled=True):
    return StateConfig(tuple(names), frozenset(flowers), terp_mode, enabled and terp_mode != "none", thc_mode)


STATES: dict[str, StateConfig] = {
    "nv": _cfg(["product_name"], ["Marijuana Flowers/Buds", "Small/Popcorn Buds"], "columns", "formula"),
    "ut": _cfg(["strain_name"], ["Flower", "Packaged Flower", "Bulk Flower"], "columns", "total"),
    "ny": _cfg(["strain_name", "product_name"], ["Flower", "Plant, Flower - Cured"], "columns", "total_or_formula"),
    "ca": _cfg(["strain_name", "product_name"], ["Flower", "Flower, Inhalable"], "results", "total"),
    "ma": _cfg(["product_name"], ["Flower", "flower"], "results", "total"),
    "fl": _cfg(["strain_name", "product_name"], ["Flower", "Flower Inhalable"], "results", "total"),
    "mi": _cfg(["product_name"], ["Flower"], "none", "total"),
    "md": _cfg(["strain_name"], ["Buds"], "none", "formula"),
    # Connecticut product registry, reshaped by build/ct_registry.py (product_type is already "Flower").
    "ct": _cfg(["product_name"], ["Flower"], "columns", "formula"),
}


def canonical_terpene(raw_key: str) -> str | None:
    key = re.sub(r"[^a-z0-9]+", "_", str(raw_key).strip().lower()).strip("_")
    key = SYNONYMS.get(key, key)
    return key if key in TERPENE_IDS else None


def _num(cell) -> float | None:
    if cell is None:
        return None
    if isinstance(cell, (int, float)):
        value = float(cell)
    else:
        text = str(cell).strip().rstrip("%").strip()
        if not text:
            return None
        try:
            value = float(text)
        except ValueError:
            return None
    return value if math.isfinite(value) else None


THC_FLOOR = 1.0  # percent: flower at or under this is a failed or mislabeled test unless CBD leads


def plausible_thc(thc: float | None, cbd: float | None) -> float | None:
    if thc is None or (thc <= THC_FLOOR and not (cbd is not None and cbd > thc)):
        return None
    return thc


def _limited(value: float | None, maximum: float) -> float | None:
    if value is None or value < 0 or value > maximum:
        return None
    return value


def _total(row: dict, total_col: str, base: str, acid: str, mode: str) -> float | None:
    total = _num(row.get(total_col))
    if mode == "total":
        return total
    if mode == "total_or_formula" and total is not None:
        return total
    neutral, acidic = _num(row.get(base)), _num(row.get(acid))
    if neutral is None and acidic is None:
        return None
    return round((neutral or 0.0) + THCA_FACTOR * (acidic or 0.0), 4)


def parse_results(cell) -> list:
    if cell is None:
        return []
    text = str(cell).strip()
    if not text:
        return []
    try:
        parsed = json.loads(text)
    except (ValueError, TypeError):
        try:
            parsed = ast.literal_eval(re.sub(r"\bnan\b", "None", text))
        except (ValueError, SyntaxError):
            return []
    return parsed if isinstance(parsed, list) else []


def _terpenes_from_results(cell) -> dict[str, float]:
    out: dict[str, float] = {}
    for entry in parse_results(cell):
        if not isinstance(entry, dict) or str(entry.get("analysis", "")).strip().lower() != "terpenes":
            continue
        terp = canonical_terpene(entry.get("key", ""))
        factor = UNIT_FACTORS.get(str(entry.get("units", "")).strip().lower())
        value = _num(entry.get("value"))
        if terp is None or factor is None or value is None:
            continue
        value = _limited(round(value * factor, 4), TERPENE_MAX)
        if value is not None and value > 0:
            out[terp] = value
    return out


def _terpenes_from_columns(row: dict, columns: dict[str, str]) -> dict[str, float]:
    out: dict[str, float] = {}
    for column, terp in columns.items():
        value = _limited(_num(row.get(column)), TERPENE_MAX)
        if value is not None and value > 0:
            out[terp] = value
    return out


def _raw_name(row: dict, name_cols) -> str:
    for col in name_cols:
        value = str(row.get(col) or "").strip()
        if value and value.lower() not in EMPTY_NAMES:
            return value
    return ""


def read_state(path: str, state: str, config: StateConfig | None = None,
               stats: StateStats | None = None) -> Iterator[TestRow]:
    cfg = config or STATES[state]
    stats = stats if stats is not None else StateStats()
    read = dict(dtype=str, encoding="utf-8", encoding_errors="replace")
    header = pd.read_csv(path, nrows=0, **read).columns.tolist()
    terp_columns = {}
    if cfg.terpenes_enabled and cfg.terp_mode == "columns":
        terp_columns = {c: t for c in header if (t := canonical_terpene(c))}
    for chunk in pd.read_csv(path, keep_default_na=False, chunksize=CHUNK_ROWS, on_bad_lines="warn", **read):
        dates = pd.to_datetime(chunk.get("date_tested"), format="mixed", errors="coerce", utc=True) \
            if "date_tested" in chunk else pd.Series([pd.NaT] * len(chunk), index=chunk.index)
        for (_, series), when in zip(chunk.iterrows(), dates):
            row = series.to_dict()
            stats.rows_read += 1
            product_type = str(row.get("product_type", "")).strip()
            stats.product_types[product_type] += 1
            if product_type not in cfg.flower_types:
                continue
            stats.flower_rows += 1
            raw = _raw_name(row, cfg.name_cols)
            name = normalize_name(raw)
            if not is_strain_name(name):
                continue
            stats.named_rows += 1
            if not cfg.terpenes_enabled:
                terpenes = {}
            elif cfg.terp_mode == "results":
                terpenes = _terpenes_from_results(row.get("results"))
            else:
                terpenes = _terpenes_from_columns(row, terp_columns)
            if terpenes:
                stats.terpene_rows += 1
                if "beta_myrcene" in terpenes:
                    stats.myrcene.append(terpenes["beta_myrcene"])
                if "d_limonene" in terpenes:
                    stats.limonene.append(terpenes["d_limonene"])
            cbd = _limited(_total(row, "total_cbd", "cbd", "cbda", cfg.thc_mode), CBD_MAX)
            thc = plausible_thc(_limited(_total(row, "total_thc", "delta_9_thc", "thca", cfg.thc_mode), THC_MAX), cbd)
            yield TestRow(
                state=state,
                date="" if pd.isna(when) else when.strftime("%Y-%m-%d"),
                raw_name=raw,
                name=name,
                thc=thc,
                cbd=cbd,
                terpenes=terpenes,
            )

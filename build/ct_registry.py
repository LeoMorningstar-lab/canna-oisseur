"""Connecticut's Cannabis Product Registry (data.ct.gov, dataset egd5-wb6r, public domain).

Each row is one registered product with its lab results. This adapter keeps flower
(dropping pre-rolls, which share the "Usable Marijuana" form), pulls the strain name out
of the product name, and writes the column layout build/sources.read_state already reads.
Usage: python -m build.ct_registry REGISTRY_CSV OUT_CSV
"""

import csv
import re
import sys

FLOWER_FORMS = {"Usable Marijuana", "Raw material (flower)", "Flower", "Raw Flower"}
# Registry terpene columns that match the app's terpene ids (ocimene is left out: it doesn't say which isomer).
TERPENE_COLUMNS = {
    "a_pinene": "alpha_pinene", "b_pinene": "beta_pinene", "b_myrcene": "beta_myrcene", "limonene": "d_limonene",
    "b_caryophyllene": "beta_caryophyllene", "humulene_hum": "alpha_humulene", "linalool_lin": "linalool",
    "terpinolene": "terpinolene", "a_bisabolol": "alpha_bisabolol", "carene": "delta_3_carene", "camphene": "camphene",
    "caryophyllene_oxide": "caryophyllene_oxide", "eucalyptol": "eucalyptol", "geraniol": "geraniol", "guaiol": "guaiol",
    "terpineol": "alpha_terpineol", "valencene": "valencene", "fenchol": "fenchol", "borneol": "borneol",
    "trans_nerolidol": "nerolidol",
}
OUT_COLUMNS = ["product_name", "product_type", "date_tested", "delta_9_thc", "thca", "cbd", "cbda", *TERPENE_COLUMNS.values()]

# Connecticut writes pre-roll packs many ways ("PR", "Minis", "Shorties", "20pk"); infused ones carry concentrate.
_PREROLL = re.compile(r"pre[-\s]?rolls?|\bjoints?\b|\bblunts?\b|\bdogwalkers?\b|\bPR\b|\bminis\b|\bshorties\b|"
                      r"\b\d+\s*pk\b|\bdoobies\b|\bspliffs?\b|\binfused\b", re.IGNORECASE)
_THC_LABEL = re.compile(r"\b[TC][AC]?\s?\d+(\.\d+)?\s?%|\b\d+(\.\d+)?\s?%", re.IGNORECASE)
_TYPE_TAG = re.compile(r"\((I|S|H)\)|(?<=\s)[ISH](?=\s|$)")
_TRAILING_IDS = re.compile(r"(\s+\d{4,6})+\s*$")
_WEIGHT = re.compile(r"\b\d+/\d+(\s?(g|oz))?\b|\b\d*\.?\d+\s?(g|oz)\b", re.IGNORECASE)
# Label leftovers: an NDC code and everything after it, a THC tag without "%" (T31), a bare two-digit potency (29.11).
_LABELS = re.compile(r"\bNDC:?.*$|\bT\d{2}(\.\d+)?\b|\b\d{2}\.\d{1,3}\b", re.IGNORECASE)
# Format suffixes on one strain's products: FL (flower), GR (ground), SC (small cut).
_SUFFIX = re.compile(r"(\s+(FL|GR|SC))+$", re.IGNORECASE)
_PACKAGING = re.compile(r"\b(whole flower|(?<!moon )flower(?! power)|pre-?pack|pocket pack|\d+\s*pack|smalls|select grind|"
                        r"grind|second cut|part:timers)(?=\s|$)", re.IGNORECASE)
# Brand or size words Connecticut producers put before the strain (found in the 12-19 build).
_LEADING = re.compile(r"^(AGL|Brix Cannabis|all:hours|SF|Some Serious|Small)\s+", re.IGNORECASE)


def is_preroll(name: str) -> bool:
    return bool(_PREROLL.search(name or ""))


def _tidy(text: str) -> str:
    text = " ".join(_PACKAGING.sub(" ", text).split())
    while _LEADING.match(text):
        text = _LEADING.sub("", text, count=1)
    return _SUFFIX.sub("", text).strip(" -|.,:")


def ct_strain_name(raw: str) -> str:
    """'FIND. Whole Flower 3.5g Bomboloni (I) 01793 TC 39.965%' -> 'Bomboloni'."""
    text = (raw or "").split("|")[-1]
    text = _LABELS.sub(" ", _THC_LABEL.sub(" ", text))
    text = _TYPE_TAG.sub(" ", text)
    text = _TRAILING_IDS.sub("", " ".join(text.split()))
    weight = _WEIGHT.search(text)
    if weight:
        # The strain usually follows the pack size; the brand comes before it.
        return _tidy(text[weight.end():]) or _tidy(text[:weight.start()])
    return _tidy(text)


def convert(src: str, out: str) -> int:
    kept = 0
    seen: set[tuple] = set()
    with open(src, newline="", encoding="utf-8", errors="replace") as handle, \
            open(out, "w", newline="", encoding="utf-8") as sink:
        writer = csv.DictWriter(sink, fieldnames=OUT_COLUMNS)
        writer.writeheader()
        for row in csv.DictReader(handle):
            name = row.get("brand_name", "")
            if row.get("dosage_form") not in FLOWER_FORMS or is_preroll(name):
                continue
            record = {
                "product_name": ct_strain_name(name), "product_type": "Flower",
                "date_tested": row.get("approval_date", ""),
                "delta_9_thc": row.get("tetrahydrocannabinol_thc", ""), "thca": row.get("tetrahydrocannabinol_acid_thca", ""),
                "cbd": row.get("cannabidiols_cbd", ""), "cbda": row.get("cannabidiol_acid_cbda", ""),
            }
            record.update({ours: row.get(theirs, "") for theirs, ours in TERPENE_COLUMNS.items()})
            # One lab batch is often registered as several products (flower, small cut, ground); count it once.
            batch = tuple(record[c] for c in OUT_COLUMNS if c not in ("product_type", "date_tested"))
            if batch in seen:
                continue
            seen.add(batch)
            writer.writerow(record)
            kept += 1
    return kept


if __name__ == "__main__":
    print(f"Connecticut flower products kept: {convert(sys.argv[1], sys.argv[2])}")

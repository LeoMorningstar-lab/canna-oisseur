# Canna-oisseur

Canna-oisseur is a free, installable web app for budtenders. Type a strain name and it shows the strain's lineage, its typical terpene and THC/CBD ranges from state lab tests, and aroma notes drawn from its terpenes, with the source of every number on the card.

## Data credits

- Lab results: Cannlytics, "cannabis_results" (CC BY 4.0), https://huggingface.co/datasets/cannlytics/cannabis_results
- Lineage: `data/lineage.csv`, each row citing the breeder's published cross.
- Search: Fuse.js (Apache-2.0).

## Running the tests

```
pip install -r build/requirements.txt
python -m pytest -q
npm ci
npm run test:js
```

## Data notes

Decisions from the first full build (2026-12-18):

- Flower labels counted per state: Nevada "Marijuana Flowers/Buds" and "Small/Popcorn Buds"; Utah "Flower", "Packaged Flower", "Bulk Flower"; New York "Flower", "Plant, Flower - Cured"; California "Flower", "Flower, Inhalable"; Massachusetts "Flower", "flower"; Florida "Flower", "Flower Inhalable"; Michigan "Flower"; Maryland "Buds".
- Terpene units: every state that reports terpenes reports percent. Utah's medians (myrcene 0.33%, total about 1.2%) confirmed it, so Utah terpenes are on.
- Michigan and Maryland report THC only.
- Product names that lead with a brand or label ("Unprocessed Flower - Wonka Bars #13", "TCVG - Flower - Crunch Berries") use the first segment that is a strain name; the skipped prefixes are listed in `build/normalize.py`.
- Lab files are read as UTF-8 with bad bytes replaced, and mixed time-zone dates are read as UTC dates.
- A state file that can't be read is listed as failed in the build report; the other states still build.
- Names shorter than two characters and a short list of non-strain labels (GH, OG, CBD and similar) are dropped. Lab dates before 2014 are ignored for the date range.
- Known gaps: Utah puts most strain names inside a long product description, and California shows terpenes on few flower rows.

# Canna-oisseur

Canna-oisseur is a free, installable web app for budtenders. Type a strain name and it shows its typical terpene and THC/CBD ranges from state lab tests and aroma notes drawn from its terpenes, with the source of every number on the card.

## Data credits

- Lab results: Cannlytics, "cannabis_results" (CC BY 4.0), https://huggingface.co/datasets/cannlytics/cannabis_results
- Connecticut lab results: Connecticut Department of Consumer Protection, Cannabis Product Registry (public domain), https://data.ct.gov/d/egd5-wb6r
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
- Terpene units: every state that reports terpenes reports percent (entries marked "% w/w" count as percent). Utah terpenes are switched on, but the latest build found no Utah flower row with both a usable name and terpene results.
- Michigan and Maryland report THC only.
- Product names that lead with a brand or label ("Unprocessed Flower - Wonka Bars #13", "TCVG - Flower - Crunch Berries") use the first segment that is a strain name; the skipped prefixes are listed in `build/normalize.py`.
- Lab files are read as UTF-8 with bad bytes replaced, and mixed time-zone dates are read as UTC dates.
- A state file that can't be read is listed as failed in the build report; the other states still build.
- Names shorter than two characters and a short list of non-strain labels (GH, OG, CBD and similar) are dropped. Lab dates before 2014 are ignored for the date range.
- Connecticut: read from the state's Cannabis Product Registry (data.ct.gov, dataset egd5-wb6r, public domain) by `build/ct_registry.py`, which keeps flower forms, drops pre-rolls (PR, Minis, Shorties, "20pk", infused), strips label leftovers (T31, NDC codes, FL/GR/SC suffixes), counts a lab result registered under several product names once, and pulls the strain out of names like "Brand 3.5g Strain (I) 01793". One row per registered result, from 2015 to the present. A deliberate shrink can pass the floor check through a dated line in `data/floor-exceptions.csv`.
- Known gaps: Utah puts most strain names inside a long product description, California shows terpenes on few flower rows, Massachusetts leaves the product type blank on most rows (those rows are skipped), and Michigan results end in early 2023 because they came from a one-time public records release.
- Schedule: GitHub pauses scheduled workflows in public repositories after 60 days with no repository activity. If the monthly build stops, turn it back on from the Actions tab or push any commit.

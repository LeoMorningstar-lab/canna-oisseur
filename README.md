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

#!/usr/bin/env bash
# Download each state's lab-results CSV from Cannlytics' public dataset (CC BY 4.0).
# Usage: bash build/fetch_sources.sh DIR
set -euo pipefail
dir="${1:?usage: fetch_sources.sh DIR}"
mkdir -p "$dir"
base="https://huggingface.co/datasets/cannlytics/cannabis_results/resolve/main/data"
for st in nv ut ny ca ma fl mi md; do
  echo "Downloading $st"
  curl -fL --retry 3 --retry-delay 5 -o "$dir/$st-results-latest.csv" "$base/$st/$st-results-latest.csv"
done
# Connecticut: the state's Cannabis Product Registry (public domain), flower forms only, reshaped for the reader.
echo "Downloading ct"
if curl -fsSL --retry 3 --retry-delay 5 -G "https://data.ct.gov/resource/egd5-wb6r.csv" \
    --data-urlencode "\$where=dosage_form in('Usable Marijuana','Raw material (flower)','Flower','Raw Flower')" \
    --data-urlencode "\$limit=100000" --data-urlencode "\$order=:id" -o "$dir/ct-registry.csv" \
  && python -m build.ct_registry "$dir/ct-registry.csv" "$dir/ct-results-latest.csv"; then
  :
else
  rm -f "$dir/ct-results-latest.csv"
  echo "::warning::Connecticut registry download failed; the floor check will hold this update and keep last month's data live"
fi
ls -la "$dir"

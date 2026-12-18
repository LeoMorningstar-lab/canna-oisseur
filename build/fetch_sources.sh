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
ls -la "$dir"

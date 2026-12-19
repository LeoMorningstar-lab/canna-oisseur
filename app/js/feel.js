// "Likely feel": strength from THC ranked against every strain on file, plus plain feel words
// for the few terpenes a published review links to a feeling (mostly animal research):
//   Russo, Ethan B. "Taming THC: Potential Cannabis Synergy and Phytocannabinoid-Terpenoid
//   Entourage Effects." British Journal of Pharmacology, vol. 163, no. 7, 2011, pp. 1344-64.
// Limonene and α-pinene were dropped after review: Russo only speculates about α-pinene and
// alertness, and limonene's "mood-lifting" leaned toward a medical claim. Other terpenes
// (β-caryophyllene included) get no word. No medical claims.
// Strength is relative to strains on file, not a prediction of how high someone gets.

export const FEEL_WORDS = {
  beta_myrcene: { word: "relaxing", name: "myrcene" },
  linalool: { word: "calming", name: "linalool" },
};
const LABELS = [
  [25, "THC lower than most strains on file"],
  [75, "THC about average for strains on file"],
  [Infinity, "THC higher than most strains on file"],
];
const TOP_TERPENES = 3;
// Below this share of the flower's weight a terpene is a trace, far under the doses studied: no word.
const FEEL_MIN_PERCENT = 0.1;

const midpoint = (strain) => (strain?.thc ? (strain.thc.lo + strain.thc.hi) / 2 : null);

export function strengthScale(strains) {
  return strains.map(midpoint).filter((m) => m !== null).sort((a, b) => a - b);
}

// Number of scale entries strictly below value (binary search).
function countBelow(scale, value) {
  let lo = 0;
  let hi = scale.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (scale[mid] < value) lo = mid + 1;
    else hi = mid;
  }
  return lo;
}

export function strengthOf(strain, scale) {
  const mid = midpoint(strain);
  if (mid === null || !scale.length) return null;
  // A THC rank means little for CBD-dominant flower, so it gets none.
  if (strain.cbd && (strain.cbd.lo + strain.cbd.hi) / 2 > mid) return null;
  const higherThan = Math.round((100 * countBelow(scale, mid)) / scale.length);
  const label = LABELS.find(([limit]) => higherThan < limit)[1];
  return { label, higherThan };
}

export function feelWords(strain) {
  const top = [...(strain?.terpenes ?? [])].sort((a, b) => b.med - a.med).slice(0, TOP_TERPENES);
  const words = [];
  const from = [];
  for (const t of top) {
    if (t.med < FEEL_MIN_PERCENT) continue;
    const entry = FEEL_WORDS[t.id];
    if (entry && !words.includes(entry.word)) {
      words.push(entry.word);
      from.push(entry.name);
    }
  }
  return { words, from };
}

export function feelModel(strain, scale) {
  const strength = strengthOf(strain, scale);
  const { words, from } = feelWords(strain);
  if (!strength && !words.length) return null;
  return { strength, words, from };
}

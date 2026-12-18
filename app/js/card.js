import { keyOf } from "./normalize.js";
import { TERPENES } from "./terpenes.js";

export const LAB_SOURCE = {
  label: "Lab data: Cannlytics (CC BY 4.0)",
  url: "https://huggingface.co/datasets/cannlytics/cannabis_results",
};
const MAX_AROMA_WORDS = 4;

export function formatRange(r, decimals, unit = "%") {
  const lo = Number(r.lo).toFixed(decimals);
  const hi = Number(r.hi).toFixed(decimals);
  return lo === hi ? `${lo}${unit}` : `${lo}–${hi}${unit}`;
}

const terpName = (id) => TERPENES[id]?.name ?? id;

// Aroma words from the top terpenes, taken in turn (first word of each, then second...),
// de-duplicated, at most four.
function aromaLine(top) {
  const lists = top.map((t) => TERPENES[t.id]?.aroma ?? []);
  const words = [];
  for (let i = 0; i < 3; i++) {
    for (const list of lists) {
      const word = list[i];
      if (word && !words.includes(word) && words.length < MAX_AROMA_WORDS) words.push(word);
    }
  }
  return words.length ? `${words.join(", ")} (from its terpenes)` : null;
}

export function cardModel(strain, byKey) {
  const terpenes = strain.terpenes ?? [];
  const lineage = strain.lineage ?? null;
  const top = terpenes.slice(0, 3);
  const tested = Math.max(0, ...terpenes.map((t) => t.n ?? 0));
  const states = (strain.terpStates ?? []).join(", ");

  const missing = [];
  if (!lineage) missing.push("Lineage not on file");
  if ((strain.tests ?? 0) === 0) {
    missing.push("No lab tests on file");
  } else {
    if (!terpenes.length) missing.push("No terpene lab data on file");
    if (!strain.thc) missing.push("No THC lab data on file");
  }

  const sources = [{ ...LAB_SOURCE }];
  if (lineage?.source?.url) sources.push({ label: `Lineage: ${lineage.source.title}`, url: lineage.source.url });

  return {
    title: strain.name,
    type: lineage?.type || null,
    breeder: lineage?.breeder || null,
    lineage: lineage
      ? lineage.parents.map((name) => {
          const k = keyOf(name);
          return { name, key: byKey.has(k) ? k : null };
        })
      : null,
    terpTop: top.map((t) => ({ name: terpName(t.id), range: formatRange(t, 2) })),
    terpMore: terpenes.slice(3).map((t) => ({ name: terpName(t.id), range: formatRange(t, 2) })),
    terpNote: terpenes.length
      ? `from ${tested} lab ${tested === 1 ? "test" : "tests"}${states ? ` (${states})` : ""} · batches vary, check the label`
      : null,
    thc: strain.thc ? formatRange(strain.thc, 1) : null,
    cbd: strain.cbd ? formatRange(strain.cbd, 1) : null,
    aroma: aromaLine(top),
    sources,
    missing,
  };
}

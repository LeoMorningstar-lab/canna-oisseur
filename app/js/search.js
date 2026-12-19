import Fuse from "../vendor/fuse.mjs";
import { keyOf } from "./normalize.js";

const MAX_QUERY = 60;
const pick = (s) => ({ key: s.key, name: s.name });

// strains: the strains.json array (already sorted most-tested first).
export function createSearch(strains) {
  const byKey = new Map();
  const byAlias = new Map();
  const aliasKeys = new Map(); // computed once, not on every keystroke
  for (const s of strains) {
    byKey.set(s.key, s);
    aliasKeys.set(s.key, (s.aliases ?? []).map(keyOf));
    for (const alias of s.aliases ?? []) {
      const k = keyOf(alias);
      if (k && !byAlias.has(k)) byAlias.set(k, s);
    }
  }
  const fuse = new Fuse(strains, {
    keys: [{ name: "name", weight: 2 }, "aliases"],
    threshold: 0.35,
    ignoreLocation: true,
  });

  const clean = (query) => String(query ?? "").trim().slice(0, MAX_QUERY);
  const exactFor = (k) => byKey.get(k) ?? byAlias.get(k) ?? null;
  const startsWith = (s, k) => s.key.startsWith(k) || aliasKeys.get(s.key).some((a) => a.startsWith(k));
  const MIN_PREFIX = 3; // shorter partial names are too ambiguous to open on Enter

  function lookup(query) {
    const text = clean(query);
    const k = keyOf(text);
    if (!k) return { strain: null, closest: [] };
    const exact = exactFor(k);
    if (exact) return { strain: exact, closest: [] };
    // Enter on a partial name opens the most-tested strain it starts (strains are sorted that way).
    // ...but never across a number: "Chem 9" shouldn't open "Chem 91".
    const crossesNumber = (s) => /\d$/.test(k) && /\d/.test(s.key[k.length] ?? "");
    const prefix = k.length >= MIN_PREFIX ? strains.find((s) => startsWith(s, k) && !crossesNumber(s)) : null;
    if (prefix) return { strain: prefix, closest: [] };
    return { strain: null, closest: fuse.search(text, { limit: 5 }).map((r) => pick(r.item)) };
  }

  function suggest(query, limit = 8) {
    const text = clean(query);
    const k = keyOf(text);
    if (!k) return [];
    const out = [];
    const seen = new Set();
    const add = (s) => {
      if (s && !seen.has(s.key) && out.length < limit) {
        seen.add(s.key);
        out.push(pick(s));
      }
    };
    add(exactFor(k));
    for (const s of strains) {
      if (out.length >= limit) break;
      if (startsWith(s, k)) add(s);
    }
    for (const r of fuse.search(text, { limit })) add(r.item);
    return out;
  }

  return { suggest, lookup };
}

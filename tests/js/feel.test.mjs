import { test } from "node:test";
import assert from "node:assert/strict";
import { feelModel, feelWords, strengthOf, strengthScale } from "../../app/js/feel.js";

const withThc = (key, lo, hi) => ({ key, thc: { n: 9, lo, hi }, terpenes: [] });
const strains = [withThc("a", 8, 12), withThc("b", 13, 17), withThc("c", 18, 22), withThc("d", 23, 27), withThc("e", 28, 32), { key: "f", thc: null, terpenes: [] }];
const scale = strengthScale(strains);
const terp = (id, med) => ({ id, n: 9, lo: med / 2, med, hi: med * 1.5 });

test("scale holds the THC midpoints of strains that have THC, sorted", () => {
  assert.deepEqual(scale, [10, 15, 20, 25, 30]);
});

test("strength ranks a strain against all strains on file", () => {
  assert.deepEqual(strengthOf(strains[4], scale), { label: "Very strong", higherThan: 80 });
  assert.deepEqual(strengthOf(strains[2], scale), { label: "Moderate", higherThan: 40 });
  assert.deepEqual(strengthOf(strains[3], scale), { label: "Strong", higherThan: 60 });
  assert.deepEqual(strengthOf(strains[0], scale), { label: "Mild", higherThan: 0 });
  assert.equal(strengthOf(strains[5], scale), null);
});

test("feel words come from the top three terpenes the review supports", () => {
  const strain = { terpenes: [terp("beta_myrcene", 0.6), terp("beta_caryophyllene", 0.5), terp("d_limonene", 0.4), terp("linalool", 0.3)] };
  assert.deepEqual(feelWords(strain), { words: ["relaxing", "mood-lifting"], from: ["myrcene", "limonene"] });
});

test("unsupported terpenes give no words", () => {
  assert.deepEqual(feelWords({ terpenes: [terp("beta_caryophyllene", 0.5)] }), { words: [], from: [] });
});

test("feel model combines strength and words, or is null with neither", () => {
  const strain = { ...withThc("x", 23, 27), terpenes: [terp("alpha_pinene", 0.3)] };
  assert.deepEqual(feelModel(strain, scale), { strength: { label: "Strong", higherThan: 60 }, words: ["alert"], from: ["α-pinene"] });
  assert.equal(feelModel({ thc: null, terpenes: [terp("guaiol", 0.2)] }, scale), null);
  assert.deepEqual(feelModel({ thc: null, terpenes: [terp("linalool", 0.2)] }, scale), { strength: null, words: ["calming"], from: ["linalool"] });
});

test("trace terpenes (under 0.1%) get no feel word", () => {
  const s = { key: "x", thc: null, terpenes: [terp("beta_myrcene", 0.05), terp("d_limonene", 0.4)] };
  assert.deepEqual(feelWords(s).words, ["mood-lifting"]);
});

import { test } from "node:test";
import assert from "node:assert/strict";
import { cardModel, formatRange } from "../../app/js/card.js";
import { TERPENES } from "../../app/js/terpenes.js";

const LAB = { label: "Lab data: Cannlytics (CC BY 4.0)", url: "https://huggingface.co/datasets/cannlytics/cannabis_results" };
const KEPT = ["alpha_pinene", "beta_pinene", "beta_myrcene", "d_limonene", "beta_caryophyllene", "alpha_humulene",
  "linalool", "terpinolene", "alpha_ocimene", "beta_ocimene", "alpha_bisabolol", "nerolidol", "caryophyllene_oxide",
  "guaiol", "valencene", "camphene", "delta_3_carene", "eucalyptol", "alpha_terpineol", "fenchol", "borneol", "geraniol"];

const terp = (id, lo, med, hi, n = 9) => ({ id, n, lo, med, hi });
const full = {
  key: "bluedream", name: "Blue Dream", aliases: [], tests: 12, states: ["MI", "NV", "NY"], terpStates: ["NV", "NY"],
  thc: { n: 12, lo: 17.2, hi: 24.1 }, cbd: null,
  terpenes: [terp("beta_myrcene", 0.3, 0.5, 0.9, 9), terp("d_limonene", 0.2, 0.3, 0.6, 8),
    terp("beta_caryophyllene", 0.21, 0.3, 0.58, 9), terp("linalool", 0.05, 0.1, 0.2, 7), terp("alpha_pinene", 0.04, 0.08, 0.1, 6)],
  lineage: { parents: ["Blueberry", "Haze"], breeder: "Example Breeder", type: "Hybrid",
    source: { title: "Example page", url: "https://example.org/blue-dream", accessed: "2026-12-18" } },
};
const byKey = new Map([["bluedream", full], ["blueberry", { key: "blueberry", name: "Blueberry" }]]);

test("every kept terpene id has a name and an aroma list", () => {
  for (const id of KEPT) {
    assert.ok(TERPENES[id], id);
    assert.equal(typeof TERPENES[id].name, "string");
    assert.ok(Array.isArray(TERPENES[id].aroma));
  }
});

test("formatRange uses an en dash and collapses equal ends", () => {
  assert.equal(formatRange({ lo: 0.21, hi: 0.58 }, 2), "0.21–0.58%");
  assert.equal(formatRange({ lo: 0.3, hi: 0.3 }, 2), "0.30%");
  assert.equal(formatRange({ lo: 17.2, hi: 24.1 }, 1), "17.2–24.1%");
});

test("full strain card", () => {
  const card = cardModel(full, byKey);
  assert.equal(card.title, "Blue Dream");
  assert.equal(card.type, "Hybrid");
  assert.equal(card.breeder, "Example Breeder");
  assert.deepEqual(card.terpTop.map((t) => t.name), ["Myrcene", "Limonene", "β-Caryophyllene"]);
  assert.equal(card.terpTop[2].range, "0.21–0.58%");
  assert.equal(card.terpMore.length, 2);
  assert.equal(card.terpNote, "from 9 lab tests (NV, NY) · batches vary, check the label");
  assert.equal(card.thc, "17.2–24.1%");
  assert.equal(card.cbd, null);
  assert.equal(card.aroma, "musky, citrus, spicy, earthy (from its terpenes)");
  assert.deepEqual(card.sources, [LAB, { label: "Lineage: Example page", url: "https://example.org/blue-dream" }]);
  assert.deepEqual(card.missing, []);
});

test("parents link only when the parent is in the app", () => {
  const card = cardModel(full, byKey);
  assert.deepEqual(card.lineage, [{ name: "Blueberry", key: "blueberry" }, { name: "Haze", key: null }]);
});

test("lineage-only strain says no lab tests and never undefined or NaN", () => {
  const strain = { ...full, key: "applefritter", name: "Apple Fritter", tests: 0, states: [], terpStates: [], thc: null, terpenes: [] };
  const card = cardModel(strain, byKey);
  assert.deepEqual(card.missing, ["No lab tests on file"]);
  assert.equal(card.terpNote, null);
  assert.equal(card.aroma, null);
  assert.ok(!/undefined|NaN/.test(JSON.stringify(card)));
});

test("THC-only strain without lineage lists what is missing", () => {
  const strain = { key: "skunkberry", name: "Skunkberry", aliases: [], tests: 4, states: ["MI"], terpStates: [],
    thc: { n: 4, lo: 18.2, hi: 23.1 }, cbd: null, terpenes: [], lineage: null };
  const card = cardModel(strain, byKey);
  assert.deepEqual(card.missing, ["Lineage not on file", "No terpene lab data on file"]);
  assert.equal(card.aroma, null);
  assert.equal(card.type, null);
  assert.deepEqual(card.sources, [LAB]);
  assert.ok(!/undefined|NaN/.test(JSON.stringify(card)));
});

test("a single terpene test reads 'test'", () => {
  const strain = { ...full, terpenes: [terp("beta_myrcene", 0.3, 0.3, 0.3, 1)], terpStates: ["NV"] };
  assert.equal(cardModel(strain, byKey).terpNote, "from 1 lab test (NV) · batches vary, check the label");
});

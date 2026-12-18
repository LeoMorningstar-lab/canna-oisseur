import { test } from "node:test";
import assert from "node:assert/strict";
import { PALETTES, budSvg, budVariant, terpeneFamily } from "../../app/js/bud.js";

const strain = (lead, key = "teststrain") => ({
  key, name: "Test", terpenes: lead ? [{ id: lead, n: 9, lo: 0.2, med: 0.5, hi: 0.8 }, { id: "linalool", n: 9, lo: 0.01, med: 0.05, hi: 0.1 }] : [],
});

test("leading terpene picks the family", () => {
  assert.equal(terpeneFamily(strain("d_limonene")), "citrus");
  assert.equal(terpeneFamily(strain("beta_myrcene")), "earthy");
  assert.equal(terpeneFamily(strain("beta_caryophyllene")), "spicy");
  assert.equal(terpeneFamily(strain("linalool")), "floral");
  assert.equal(terpeneFamily(strain("alpha_pinene")), "piney");
  assert.equal(terpeneFamily(strain(null)), "neutral");
  assert.equal(terpeneFamily({ key: "x", terpenes: undefined }), "neutral");
});

test("variant is stable and in range", () => {
  const v = budVariant("bluedream");
  assert.equal(budVariant("bluedream"), v);
  for (const key of ["a", "gmocookies", "weddingcake", "x".repeat(40)]) {
    const n = budVariant(key);
    assert.ok(Number.isInteger(n) && n >= 0 && n <= 2, key);
  }
});

test("svg carries the family colors and a label", () => {
  const svg = budSvg(strain("d_limonene"));
  assert.ok(svg.startsWith("<svg"));
  for (const color of PALETTES.citrus.calyx) assert.ok(svg.includes(color), color);
  assert.ok(svg.includes('aria-label="Illustration of a bud, colored by its terpenes"'));
  assert.ok(!/undefined|NaN/.test(svg));
  assert.ok(!/undefined|NaN/.test(budSvg(strain(null, "nothing"))));
});

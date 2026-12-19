import { test } from "node:test";
import assert from "node:assert/strict";
import { profileParagraphs, profileSentences } from "../../app/js/profile.js";

const t = (id, med) => ({ id, n: 9, lo: med / 2, med, hi: med * 1.5 });
const kushMints = {
  key: "kushmints", name: "Kush Mints", tests: 961, states: ["CA", "FL", "MA", "MD", "MI", "NV"],
  thc: { n: 932, lo: 20.6, hi: 30.9 }, cbd: { n: 508, lo: 0, hi: 0 },
  terpenes: [t("d_limonene", 0.56), t("beta_caryophyllene", 0.4), t("beta_myrcene", 0.22), t("linalool", 0.22)],
  lineage: { parents: ["Bubba Kush", "Animal Mints"], breeder: "Seed Junky Genetics", type: "Hybrid" },
};

test("a THC-dominant strain with a cross and terpenes reads as one scientific profile", () => {
  assert.deepEqual(profileSentences(kushMints), [
    "Kush Mints is a Type I chemovar: THC dominates its cannabinoid fraction.",
    "Across 932 lab tests from California, Florida, Massachusetts, Maryland, Michigan and Nevada, total THC typically runs 20.6–30.9%, with CBD near zero.",
    "It descends from Bubba Kush and Animal Mints, a cross made by Seed Junky Genetics.",
    "Growers usually class it as a hybrid.",
    "Its terpene fraction is led by limonene (median 0.56%), a monoterpene with citrus, lemon and orange notes.",
    "β-Caryophyllene (0.40%) and myrcene (0.22%) follow.",
    "β-Caryophyllene is a common cannabis terpene reported to bind the CB2 receptor of the endocannabinoid system, though later cell studies found that action weak or absent.",
  ]);
});

test("a CBD-dominant strain is Type III and gives both ranges", () => {
  const s = profileSentences({ name: "ACDC", tests: 20, states: ["CA"], thc: { n: 20, lo: 0.4, hi: 0.9 },
    cbd: { n: 20, lo: 12, hi: 16 }, terpenes: [], lineage: null });
  assert.deepEqual(s, [
    "ACDC is a Type III chemovar: CBD dominates and THC is minor.",
    "Across 20 lab tests from California, total THC typically runs 0.4–0.9% and total CBD 12.0–16.0%.",
  ]);
});

test("comparable THC and CBD is Type II", () => {
  const s = profileSentences({ name: "Even", tests: 9, states: ["NV"], thc: { n: 9, lo: 6, hi: 9 }, cbd: { n: 9, lo: 5, hi: 8 }, terpenes: [] });
  assert.equal(s[0], "Even is a Type II chemovar, carrying THC and CBD in comparable amounts.");
});

test("no CBD reported means no chemotype is assigned", () => {
  const s = profileSentences({ name: "Chocolope", tests: 37, states: ["MA", "MI"], thc: { n: 31, lo: 18.3, hi: 23.6 }, cbd: null, terpenes: [] });
  assert.deepEqual(s, [
    "Chocolope’s lab record reports THC but not CBD, so its chemotype isn’t assigned here.",
    "Across 31 lab tests from Massachusetts and Michigan, total THC typically runs 18.3–23.6%.",
  ]);
});

test("a strain with no lab tests gives its cross only", () => {
  assert.deepEqual(profileSentences({ name: "Mystery", tests: 0, states: [], thc: null, cbd: null, terpenes: [],
    lineage: { parents: ["A", "B", "C"], breeder: "", type: "" } }), [
    "No lab tests for Mystery are on file yet.",
    "It descends from A, B and C.",
  ]);
});

test("the CB2 note appears only when β-caryophyllene is among the top three terpenes", () => {
  const s = profileSentences({ ...kushMints, terpenes: [t("beta_myrcene", 0.5), t("d_limonene", 0.3), t("linalool", 0.2), t("beta_caryophyllene", 0.1)] });
  assert.ok(!s.some((x) => x.includes("CB2")));
  assert.equal(s.at(-1), "Limonene (0.30%) and linalool (0.20%) follow.");
});

test("the profile splits into chemistry, ancestry and terpene paragraphs", () => {
  const p = profileParagraphs(kushMints);
  assert.equal(p.length, 3);
  assert.equal(p[0].length, 2);
  assert.equal(p[1][0], "It descends from Bubba Kush and Animal Mints, a cross made by Seed Junky Genetics.");
  assert.ok(p[2][0].startsWith("Its terpene fraction"));
  assert.deepEqual(p.flat(), profileSentences(kushMints));
});

test("large test counts get a thousands separator", () => {
  const s = profileSentences({ ...kushMints, thc: { n: 1321, lo: 15.5, hi: 24.6 } });
  assert.ok(s[1].startsWith("Across 1,321 lab tests"));
});

test("a landrace parent reads with an article", () => {
  const s = profileSentences({ name: "X", tests: 0, states: [], thc: null, terpenes: [],
    lineage: { parents: ["Afghan landrace", "Black Domina"], breeder: "", type: "" } });
  assert.equal(s[1], "It descends from an Afghan landrace and Black Domina.");
});

test("tests on file but too few THC results says so plainly", () => {
  const s = profileSentences({ name: "Bolo", tests: 8, states: ["CA"], thc: null, cbd: null, terpenes: [] });
  assert.deepEqual(s, ["Bolo has 8 lab tests on file, but too few usable THC results to give a range."]);
});

test("a single parent reads as a selection, not a cross", () => {
  const sel = (parents, breeder) => profileSentences({ name: "X", tests: 0, states: [], thc: null, terpenes: [],
    lineage: { parents, breeder, type: "Indica" } });
  assert.deepEqual(sel(["OG Kush"], "DNA Genetics"), [
    "No lab tests for X are on file yet.", "It was selected from OG Kush by DNA Genetics.", "Growers usually class it as an indica.",
  ]);
  assert.equal(sel(["South African landrace"], "")[1], "It was selected from a South African landrace.");
});

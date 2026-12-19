import { test } from "node:test";
import assert from "node:assert/strict";
import { createSearch } from "../../app/js/search.js";

const strain = (key, name, aliases = []) => ({ key, name, aliases, tests: 5, states: [], thc: null, cbd: null, terpenes: [], lineage: null });

const strains = [
  strain("bluedream", "Blue Dream"),
  strain("girlscoutcookies", "Girl Scout Cookies", ["GSC"]),
  strain("gelato33", "Gelato #33", ["Gelato 33"]),
  strain("gelato41", "Gelato #41"),
  strain("weddingcake", "Wedding Cake"),
  strain("cherrykush", "Cherry Kush"),
];
const search = createSearch(strains);

test("alias finds the strain", () => {
  assert.equal(search.lookup("gsc").strain.name, "Girl Scout Cookies");
});

test("numbering variant finds the right number only", () => {
  assert.equal(search.lookup("Gelato 33").strain.key, "gelato33");
  assert.equal(search.lookup("gelato#33").strain.key, "gelato33");
  assert.equal(search.lookup("Gelato #41").strain.key, "gelato41");
});

test("typos still suggest the strain first", () => {
  assert.equal(search.suggest("blu dreem")[0].name, "Blue Dream");
});

test("partial name suggests by prefix first", () => {
  assert.equal(search.suggest("wedd")[0].name, "Wedding Cake");
});

test("empty and whitespace queries give nothing", () => {
  assert.deepEqual(search.suggest("   "), []);
  assert.deepEqual(search.suggest(""), []);
  assert.deepEqual(search.lookup("  "), { strain: null, closest: [] });
});

test("nonsense returns no strain without throwing", () => {
  const result = search.lookup("zzzz qqqq");
  assert.equal(result.strain, null);
  assert.ok(Array.isArray(result.closest));
});

test("very long query does not throw", () => {
  assert.doesNotThrow(() => search.suggest("x".repeat(500)));
  assert.doesNotThrow(() => search.lookup("blue dream ".repeat(50)));
});

test("suggestions are unique and limited", () => {
  const got = search.suggest("gelato", 8);
  assert.equal(new Set(got.map((s) => s.key)).size, got.length);
  assert.ok(search.suggest("e", 3).length <= 3);
});

test("Enter on a partial name opens the most-tested strain it starts", () => {
  const s = createSearch([{ key: "weddingcake", name: "Wedding Cake", aliases: [] }, { key: "weddingcrasher", name: "Wedding Crasher", aliases: [] }]);
  assert.equal(s.lookup("wedding c").strain.key, "weddingcake");
  assert.equal(s.lookup("we").strain, null);
});

test("Enter doesn't jump across a number to a different strain", () => {
  const s = createSearch([{ key: "chem91", name: "Chem 91", aliases: [] }, { key: "og18", name: "OG 18", aliases: [] }]);
  assert.equal(s.lookup("Chem 9").strain, null);
  assert.equal(s.lookup("OG 1").strain, null);
  assert.equal(s.lookup("Chem").strain.key, "chem91");
});

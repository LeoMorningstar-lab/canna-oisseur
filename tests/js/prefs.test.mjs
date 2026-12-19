import { test } from "node:test";
import assert from "node:assert/strict";
import { ACCENTS, DEFAULT_PREFS, applyPrefs, contrastRatio, loadPrefs, resolvePrefs, savePrefs } from "../../app/js/prefs.js";
import { safeStorage } from "../../app/js/storage.js";

function fakeRoot() {
  const attrs = new Map();
  const vars = new Map();
  return {
    attrs, vars,
    setAttribute: (k, v) => attrs.set(k, String(v)),
    removeAttribute: (k) => attrs.delete(k),
    style: { setProperty: (k, v) => vars.set(k, v) },
  };
}

test("defaults for missing or empty input", () => {
  assert.deepEqual(resolvePrefs(null), DEFAULT_PREFS);
  assert.deepEqual(resolvePrefs("not json"), DEFAULT_PREFS);
});

test("invalid values fall back one by one", () => {
  const got = resolvePrefs({ theme: "purple", text: "large", accent: "#12ab34", motion: "reduce" });
  assert.deepEqual(got, { theme: "auto", text: "large", accent: "#12ab34", motion: "reduce" });
  assert.equal(resolvePrefs({ accent: "red; x" }).accent, "amber");
  assert.equal(resolvePrefs({ accent: "sage" }).accent, "sage");
});

test("contrast ratio uses the WCAG formula", () => {
  assert.equal(contrastRatio("#000000", "#ffffff").toFixed(2), "21.00");
  assert.equal(contrastRatio("#ffffff", "#ffffff").toFixed(2), "1.00");
  assert.ok(contrastRatio(ACCENTS.amber, "#eef0f3") >= 3);
});

test("applyPrefs sets theme, size, motion and accent", () => {
  const root = fakeRoot();
  applyPrefs(root, { theme: "contrast", text: "xlarge", accent: "coral", motion: "reduce" });
  assert.equal(root.attrs.get("data-theme"), "contrast");
  assert.equal(root.attrs.get("data-text"), "xlarge");
  assert.equal(root.attrs.get("data-motion"), "reduce");
  assert.equal(root.vars.get("--resin"), ACCENTS.coral);
  applyPrefs(root, DEFAULT_PREFS);
  assert.equal(root.attrs.has("data-theme"), false);
  assert.equal(root.vars.get("--resin"), ACCENTS.amber);
});

test("prefs round-trip through storage", () => {
  const store = safeStorage(undefined);
  savePrefs(store, { theme: "dark", text: "large", accent: "#336699", motion: "auto" });
  assert.deepEqual(loadPrefs(store), { theme: "dark", text: "large", accent: "#336699", motion: "auto" });
});

test("bar contrast is the weaker of accent-on-page and accent-on-track", async () => {
  const { barContrast } = await import("../../app/js/prefs.js");
  const onPage = contrastRatio("#b8730a", "#eef0f3");
  const onTrack = contrastRatio("#b8730a", "#d6d2da");
  assert.equal(barContrast("#b8730a", "#eef0f3", "#d6d2da"), Math.min(onPage, onTrack));
});

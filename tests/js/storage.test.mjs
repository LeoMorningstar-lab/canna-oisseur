import { test } from "node:test";
import assert from "node:assert/strict";
import { safeStorage } from "../../app/js/storage.js";

test("a backing store that throws falls back to memory", () => {
  const broken = {
    getItem() { throw new Error("SecurityError"); },
    setItem() { throw new Error("QuotaExceededError"); },
  };
  const store = safeStorage(broken);
  assert.equal(store.get("co_age_ok"), null);
  store.set("co_age_ok", "1");
  assert.equal(store.get("co_age_ok"), "1");
});

test("an undefined backing store works the same", () => {
  const store = safeStorage(undefined);
  store.set("co_age_ok", "1");
  assert.equal(store.get("co_age_ok"), "1");
});

test("a working backing store is used", () => {
  const map = new Map();
  const backing = { getItem: (k) => (map.has(k) ? map.get(k) : null), setItem: (k, v) => map.set(k, String(v)) };
  safeStorage(backing).set("co_age_ok", "1");
  assert.equal(map.get("co_age_ok"), "1");
  assert.equal(safeStorage(backing).get("co_age_ok"), "1");
});

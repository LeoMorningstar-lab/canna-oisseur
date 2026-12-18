import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { keyOf } from "../../app/js/normalize.js";

const cases = JSON.parse(readFileSync(new URL("../fixtures/names.json", import.meta.url), "utf8"));

for (const [, display, key] of cases) {
  test(`keyOf(${JSON.stringify(display)}) is ${JSON.stringify(key)}`, () => {
    assert.equal(keyOf(display), key);
  });
}

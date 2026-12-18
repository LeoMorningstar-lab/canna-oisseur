import { test } from "node:test";
import assert from "node:assert/strict";
import { existsSync, readFileSync, readdirSync } from "node:fs";

const APP = new URL("../../app/", import.meta.url);
const sw = readFileSync(new URL("sw.js", APP), "utf8");
const list = JSON.parse(/const PRECACHE = (\[[\s\S]*?\]);/.exec(sw)[1]);

test("every precached file exists (except the data file the build makes)", () => {
  for (const path of list) {
    if (path === "data/strains.json" || path === "./") continue;
    assert.ok(existsSync(new URL(path, APP)), `missing ${path}`);
  }
});

test("every app script, page and style is precached", () => {
  const scripts = readdirSync(new URL("js/", APP)).map((f) => `js/${f}`);
  for (const path of [...scripts, "index.html", "about.html", "settings.html", "css/app.css",
    "vendor/fuse.mjs", "data/strains.json", "manifest.webmanifest"]) {
    assert.ok(list.includes(path), `not precached: ${path}`);
  }
});

test("cache name carries a build stamp placeholder", () => {
  assert.match(sw, /const CACHE = "canna-oisseur-__BUILD__";/);
});

test("manifest is installable", () => {
  const manifest = JSON.parse(readFileSync(new URL("manifest.webmanifest", APP), "utf8"));
  assert.equal(manifest.name, "Canna-oisseur");
  assert.equal(manifest.start_url, "./");
  assert.equal(manifest.scope, "./");
  assert.equal(manifest.display, "standalone");
  const sizes = manifest.icons.map((i) => i.sizes);
  assert.ok(sizes.includes("192x192") && sizes.includes("512x512"));
});

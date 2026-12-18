import { applyPrefs, loadPrefs } from "./prefs.js";
import { createSearch } from "./search.js";
import { safeStorage } from "./storage.js";
import { mountAgeGate, mountApp, showMessage } from "./ui.js";

const AGE_KEY = "co_age_ok";
const OFFLINE_MESSAGE = "Connect once to download the strain list.";
const root = document.getElementById("app");
const store = safeStorage();
applyPrefs(document.documentElement, loadPrefs(store));

async function loadData() {
  const response = await fetch("data/strains.json");
  if (!response.ok) throw new Error(`strains.json: HTTP ${response.status}`);
  return response.json();
}

async function start() {
  let data;
  try {
    data = await loadData();
  } catch {
    showMessage(root, OFFLINE_MESSAGE);
    return;
  }
  mountApp(root, data, createSearch(data.strains));
}

if (store.get(AGE_KEY) === "1") {
  start();
} else {
  mountAgeGate(root, () => {
    store.set(AGE_KEY, "1");
    start();
  });
}

if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("sw.js").catch(() => {
    /* offline support unavailable here; the app still works online */
  });
}

import { ACCENTS, DEFAULT_PREFS, accentHex, applyPrefs, barContrast, loadPrefs, savePrefs } from "./prefs.js";
import { safeStorage } from "./storage.js";

const OPTIONS = {
  theme: [["auto", "Match my phone"], ["light", "Light"], ["dark", "Dark"], ["contrast", "High contrast"]],
  text: [["standard", "Standard"], ["large", "Large"], ["xlarge", "Extra large"]],
  accent: Object.keys(ACCENTS).map((k) => [k, k[0].toUpperCase() + k.slice(1)]),
  motion: [["auto", "Match my phone"], ["reduce", "Less motion"]],
};
const MIN_BAR_CONTRAST = 3;

const store = safeStorage();
const root = document.documentElement;
const custom = document.getElementById("custom-accent");
const warning = document.getElementById("accent-warning");
let prefs = loadPrefs(store);

function choice(name, value, label) {
  const wrap = document.createElement("label");
  wrap.className = "choice";
  const input = document.createElement("input");
  input.type = "radio";
  input.name = name;
  input.value = value;
  const text = document.createElement("span");
  if (name === "accent") {
    const dot = document.createElement("span");
    dot.className = "swatch";
    dot.style.background = ACCENTS[value];
    text.append(dot);
  }
  text.append(label);
  wrap.append(input, text);
  return wrap;
}

for (const group of document.querySelectorAll(".choices")) {
  const name = group.dataset.name;
  for (const [value, label] of OPTIONS[name]) group.append(choice(name, value, label));
}

function trackHex() {
  const track = document.createElement("span");
  track.className = "bar-track";
  document.body.append(track);
  const hex = toHex(getComputedStyle(track).backgroundColor);
  track.remove();
  return hex;
}

const toHex = (css) => "#" + (css.match(/\d+/g) ?? ["214", "210", "218"]).slice(0, 3).map((n) => Number(n).toString(16).padStart(2, "0")).join("");

function backgroundHex() {
  const rgb = getComputedStyle(document.body).backgroundColor.match(/\d+/g) ?? ["238", "240", "243"];
  return "#" + rgb.slice(0, 3).map((n) => Number(n).toString(16).padStart(2, "0")).join("");
}

function show() {
  for (const input of document.querySelectorAll("input[type=radio]")) {
    input.checked = prefs[input.name] === input.value;
  }
  custom.value = accentHex(prefs.accent);
  applyPrefs(root, prefs);
  const ratio = barContrast(accentHex(prefs.accent), backgroundHex(), trackHex());
  warning.textContent = ratio < MIN_BAR_CONTRAST
    ? `This color is hard to see on the range bars (contrast ${ratio.toFixed(1)} to 1). Pick a darker or brighter shade.`
    : "";
}

function update(change) {
  prefs = { ...prefs, ...change };
  savePrefs(store, prefs);
  show();
}

document.getElementById("settings").addEventListener("change", (event) => {
  const input = event.target;
  if (input.type === "radio") update({ [input.name]: input.value });
});
custom.addEventListener("input", () => update({ accent: custom.value }));
document.getElementById("reset").addEventListener("click", () => update({ ...DEFAULT_PREFS }));

show();

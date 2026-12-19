// Display preferences, saved on this device only: theme, text size, accent color, motion.

export const ACCENTS = {
  amber: "#b8730a",
  sage: "#3f8a6e",
  lilac: "#8a5fb8",
  coral: "#d0603f",
  blue: "#2f6fb5",
};
export const DEFAULT_PREFS = { theme: "auto", text: "standard", accent: "amber", motion: "auto" };
const CHOICES = {
  theme: ["auto", "light", "dark", "contrast"],
  text: ["standard", "large", "xlarge"],
  motion: ["auto", "reduce"],
};
const PREFS_KEY = "co_prefs";
const HEX = /^#[0-9a-f]{6}$/i;

export function resolvePrefs(raw) {
  const given = raw && typeof raw === "object" ? raw : {};
  const prefs = { ...DEFAULT_PREFS };
  for (const [key, options] of Object.entries(CHOICES)) {
    if (options.includes(given[key])) prefs[key] = given[key];
  }
  if (typeof given.accent === "string" && (given.accent in ACCENTS || HEX.test(given.accent))) {
    prefs.accent = given.accent.toLowerCase();
  }
  return prefs;
}

export const accentHex = (accent) => ACCENTS[accent] ?? accent;

function luminance(hex) {
  const channels = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255)
    .map((c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
  return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2];
}

export function contrastRatio(hexA, hexB) {
  const [hi, lo] = [luminance(hexA), luminance(hexB)].sort((a, b) => b - a);
  return (hi + 0.05) / (lo + 0.05);
}

export function applyPrefs(root, prefs) {
  if (prefs.theme === "auto") root.removeAttribute("data-theme");
  else root.setAttribute("data-theme", prefs.theme);
  root.setAttribute("data-text", prefs.text);
  root.setAttribute("data-motion", prefs.motion);
  root.style.setProperty("--resin", accentHex(prefs.accent));
}

export function loadPrefs(store) {
  try {
    return resolvePrefs(JSON.parse(store.get(PREFS_KEY) ?? "null"));
  } catch {
    return { ...DEFAULT_PREFS };
  }
}

export function savePrefs(store, prefs) {
  store.set(PREFS_KEY, JSON.stringify(resolvePrefs(prefs)));
}

// The range bar's fill sits on the track, which sits on the page; it must stand out from both.
export function barContrast(accent, background, track) {
  return Math.min(contrastRatio(accent, background), contrastRatio(accent, track));
}

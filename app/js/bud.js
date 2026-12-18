// Original bud illustration, drawn as SVG. Colors follow the strain's leading terpene family;
// the cluster's shape and details vary with the strain's key so cards don't look identical.
// It is an illustration, not a photo of any particular jar, and its label says so.

const FAMILY_OF = {
  d_limonene: "citrus", terpinolene: "citrus", alpha_ocimene: "citrus", beta_ocimene: "citrus", valencene: "citrus",
  beta_myrcene: "earthy", alpha_humulene: "earthy", camphene: "earthy", guaiol: "earthy",
  beta_caryophyllene: "spicy", caryophyllene_oxide: "spicy",
  linalool: "floral", alpha_bisabolol: "floral", geraniol: "floral", nerolidol: "floral",
  alpha_pinene: "piney", beta_pinene: "piney", delta_3_carene: "piney", eucalyptol: "piney",
  borneol: "piney", fenchol: "piney", alpha_terpineol: "piney",
};

export const PALETTES = {
  citrus: { calyx: ["#dbe98c", "#a8c84f", "#6c972c"], leaf: "#4f7a2b", pistil: "#f2a21b", glow: "#f6d55c" },
  earthy: { calyx: ["#9fcb92", "#4f8a55", "#2b5836"], leaf: "#2f5131", pistil: "#c7792b", glow: "#6aa76f" },
  spicy: { calyx: ["#c4cc83", "#87914a", "#565f2e"], leaf: "#4b5329", pistil: "#c2452d", glow: "#d0923c" },
  floral: { calyx: ["#dccaf2", "#99b787", "#6b5a92"], leaf: "#55704a", pistil: "#e9a2c4", glow: "#b9a2e3" },
  piney: { calyx: ["#addccc", "#5f9f92", "#2e6a65"], leaf: "#2d5a52", pistil: "#d98a3a", glow: "#7cc0b4" },
  neutral: { calyx: ["#cbdacd", "#8fae9b", "#5c7d6d"], leaf: "#557064", pistil: "#c9a06a", glow: "#b9c9be" },
};

// Calyxes per row, top to bottom, for each shape variant: classic cone, chunky, spear.
const SHAPES = [[1, 2, 3, 4, 3, 2], [2, 3, 4, 4, 3], [1, 2, 2, 3, 3, 2]];
const LABEL = "Illustration of a bud, colored by its terpenes";

export function terpeneFamily(strain) {
  const terps = strain?.terpenes ?? [];
  if (!terps.length) return "neutral";
  const lead = terps.reduce((a, b) => (b.med > a.med ? b : a));
  return FAMILY_OF[lead.id] ?? "neutral";
}

function hash(text) {
  let h = 2166136261;
  for (const ch of String(text)) h = Math.imul(h ^ ch.codePointAt(0), 16777619);
  return h >>> 0;
}

export const budVariant = (key) => hash(key) % SHAPES.length;

// Small seeded random generator so the same strain always gets the same drawing.
function seeded(seed) {
  let s = seed || 1;
  return () => {
    s = Math.imul(s ^ (s >>> 15), 1 | s);
    s ^= s + Math.imul(s ^ (s >>> 7), 61 | s);
    return ((s ^ (s >>> 14)) >>> 0) / 4294967296;
  };
}

function mix(a, b, t) {
  const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16));
  const pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
  return "#" + pa.map((v, i) => Math.round(v + (pb[i] - v) * t).toString(16).padStart(2, "0")).join("");
}

const f = (n) => Number(n.toFixed(1));
const CALYX = "M0 -26 C 15 -15, 19 6, 0 22 C -19 6, -15 -15, 0 -26 Z";

function serratedLeaf(length, width) {
  const teeth = 7;
  const right = [];
  const left = [];
  for (let i = 1; i < teeth; i++) {
    const y = -(length * i) / teeth;
    const w = width * Math.sin((Math.PI * i) / teeth);
    const notch = w * 0.55;
    right.push(`L ${f(w)} ${f(y + length / teeth / 2)} L ${f(notch)} ${f(y)}`);
    left.unshift(`L ${f(-notch)} ${f(y)} L ${f(-w)} ${f(y + length / teeth / 2)}`);
  }
  return `M 0 0 ${right.join(" ")} L 0 ${-length} ${left.join(" ")} Z`;
}

export function budSvg(strain) {
  const key = strain?.key ?? "bud";
  const palette = PALETTES[terpeneFamily(strain)];
  const rows = SHAPES[budVariant(key)];
  const rand = seeded(hash(key) ^ 0x9e3779b9);
  const id = `b${hash(key).toString(36)}`;
  const cx = 160;
  const rowStep = 25;
  const top = 120 - (rows.length * rowStep) / 2;
  const tilt = (rand() - 0.5) * 10;

  const calyxes = [];
  const tips = [];
  rows.forEach((count, r) => {
    const t = rows.length > 1 ? r / (rows.length - 1) : 0.5;
    const [light, middle, dark] = palette.calyx;
    const fill = t <= 0.5 ? mix(light, middle, t * 2) : mix(middle, dark, (t - 0.5) * 2);
    const edge = mix(fill, "#1b1a17", 0.35);
    for (let i = 0; i < count; i++) {
      const x = cx + (i - (count - 1) / 2) * 31 + (rand() - 0.5) * 6;
      const y = top + r * rowStep + (rand() - 0.5) * 5;
      const scale = 0.9 + rand() * 0.25;
      const turn = (i - (count - 1) / 2) * 9 + (rand() - 0.5) * 10;
      calyxes.push(`<path d="${CALYX}" transform="translate(${f(x)} ${f(y)}) rotate(${f(turn)}) scale(${f(scale)})" fill="${fill}" stroke="${edge}" stroke-width="1.6"/>`);
      if (r < rows.length - 1) tips.push([x, y - 22 * scale]);
    }
  });

  const pistils = tips.filter(() => rand() < 0.7).map(([x, y]) => {
    const dx = (rand() - 0.5) * 26;
    const dy = -10 - rand() * 14;
    return `<path d="M ${f(x)} ${f(y)} q ${f(dx / 2)} ${f(dy)} ${f(dx)} ${f(dy * 0.6)}" stroke="${palette.pistil}" stroke-width="2.4" fill="none" stroke-linecap="round"/>`;
  });

  const frost = Array.from({ length: 36 }, () => {
    const x = cx + (rand() - 0.5) * 120;
    const y = top - 10 + rand() * (rows.length * rowStep + 10);
    return `<circle cx="${f(x)}" cy="${f(y)}" r="${f(0.8 + rand() * 1.2)}" fill="#ffffff" opacity="0.55"/>`;
  });

  const base = top + rows.length * rowStep;
  const leafPath = serratedLeaf(78, 15);
  const leaves = [-48, 48].map((angle) => {
    const at = `translate(${cx} ${f(base + 4)}) rotate(${f(angle + (rand() - 0.5) * 8)})`;
    return `<path d="${leafPath}" transform="${at}" fill="${palette.leaf}" opacity="0.92"/>`
      + `<path d="M 0 -4 L 0 -70" transform="${at}" stroke="${palette.calyx[1]}" stroke-width="1.6" opacity="0.8"/>`;
  });

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 240" role="img" aria-label="${LABEL}">`
    + `<defs><radialGradient id="${id}"><stop offset="0" stop-color="${palette.glow}" stop-opacity="0.55"/>`
    + `<stop offset="1" stop-color="${palette.glow}" stop-opacity="0"/></radialGradient></defs>`
    + `<ellipse cx="${cx}" cy="120" rx="150" ry="112" fill="url(#${id})"/>`
    + `<g transform="translate(${cx} 128) scale(1.2) translate(${-cx} -128) rotate(${f(tilt)} ${cx} 130)">`
    + `<path d="M ${cx} ${f(base - 8)} L ${cx} ${f(base + 30)}" stroke="${palette.leaf}" stroke-width="7" stroke-linecap="round"/>`
    + leaves.join("") + calyxes.join("") + pistils.join("") + frost.join("")
    + `</g></svg>`;
}

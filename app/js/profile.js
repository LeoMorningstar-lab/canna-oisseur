// "Profile": a short scientific write-up generated from this app's own lab data and researched cross.
// Nothing here is copied from another site. No effects and no medical claims (spec "Added 12-19 07:00").
//   Chemotypes by THC:CBD balance: Jikomes and Zoorob, Scientific Reports 8 (2018).
//   β-caryophyllene at CB2: Gertsch et al., PNAS 105 (2008); weak or absent in later cell work:
//   Santiago et al., Cannabis and Cannabinoid Research 4 (2019); Finlay et al., Frontiers in Pharmacology 11 (2020).
import { TERPENES } from "./terpenes.js";

const STATE_NAMES = { NV: "Nevada", UT: "Utah", NY: "New York", CA: "California", MA: "Massachusetts", FL: "Florida", MI: "Michigan", MD: "Maryland", CT: "Connecticut" };
const KIND = {
  beta_myrcene: "monoterpene", d_limonene: "monoterpene", alpha_pinene: "monoterpene", beta_pinene: "monoterpene",
  terpinolene: "monoterpene", alpha_ocimene: "monoterpene", beta_ocimene: "monoterpene", camphene: "monoterpene",
  delta_3_carene: "monoterpene", eucalyptol: "monoterpene ether", linalool: "monoterpene alcohol",
  alpha_terpineol: "monoterpene alcohol", fenchol: "monoterpene alcohol", borneol: "monoterpene alcohol",
  geraniol: "monoterpene alcohol", beta_caryophyllene: "sesquiterpene", alpha_humulene: "sesquiterpene",
  valencene: "sesquiterpene", alpha_bisabolol: "sesquiterpene alcohol", nerolidol: "sesquiterpene alcohol",
  guaiol: "sesquiterpene alcohol", caryophyllene_oxide: "sesquiterpene oxide",
};
const TYPE_WORDS = { Indica: "an indica", "Mostly indica": "mostly indica", Hybrid: "a hybrid", "Mostly sativa": "mostly sativa", Sativa: "a sativa" };
const NEAR_ZERO_CBD = 0.1; // percent; a CBD range topping out here is reported as "near zero"
const TYPE_I_CBD = 0.5;    // percent; typical CBD below this is THC-dominant whatever the ratio
const RATIO = 5;           // one cannabinoid outweighing the other five to one decides Type I or III

const mid = (r) => (r.lo + r.hi) / 2;
const pct = (r, digits) => `${r.lo.toFixed(digits)}–${r.hi.toFixed(digits)}%`;
const list = (items) => (items.length < 2 ? items.join("") : `${items.slice(0, -1).join(", ")} and ${items.at(-1)}`);
const terpName = (id) => TERPENES[id]?.name ?? id;
const lower = (id) => terpName(id).toLowerCase();
// "Afghan landrace" reads as "an Afghan landrace" in a sentence.
const parentPhrase = (p) => (/landrace$/i.test(p) ? `${/^[aeiou]/i.test(p) ? "an" : "a"} ${p}` : p);

function chemotype(name, thc, cbd) {
  if (!cbd) return `${name}’s lab record reports THC but not CBD, so its chemotype isn’t assigned here.`;
  const t = mid(thc);
  const c = mid(cbd);
  if (c < TYPE_I_CBD || t >= RATIO * c) return `${name} is a Type I chemovar: THC dominates its cannabinoid fraction.`;
  if (c >= RATIO * t) return `${name} is a Type III chemovar: CBD dominates and THC is minor.`;
  return `${name} is a Type II chemovar, carrying THC and CBD in comparable amounts.`;
}

function potency(strain) {
  const { thc, cbd } = strain;
  const where = list((strain.states ?? []).map((s) => STATE_NAMES[s] ?? s));
  const tests = `${thc.n.toLocaleString("en-US")} lab ${thc.n === 1 ? "test" : "tests"}${where ? ` from ${where}` : ""}`;
  const cbdPart = !cbd ? "" : cbd.hi <= NEAR_ZERO_CBD ? ", with CBD near zero" : ` and total CBD ${pct(cbd, 1)}`;
  return `Across ${tests}, total THC typically runs ${pct(thc, 1)}${cbdPart}.`;
}

function ancestry(lineage) {
  if (!lineage?.parents?.length) return [];
  const parents = lineage.parents.map(parentPhrase);
  const out = [parents.length === 1
    ? `It was selected from ${parents[0]}${lineage.breeder ? ` by ${lineage.breeder}` : ""}.`
    : `It descends from ${list(parents)}${lineage.breeder ? `, a cross made by ${lineage.breeder}` : ""}.`];
  if (TYPE_WORDS[lineage.type]) out.push(`Growers usually class it as ${TYPE_WORDS[lineage.type]}.`);
  return out;
}

function volatiles(terpenes) {
  const top = [...(terpenes ?? [])].sort((a, b) => b.med - a.med).slice(0, 3);
  if (!top.length) return [];
  const [lead, ...rest] = top;
  const aroma = TERPENES[lead.id]?.aroma ?? [];
  const kind = KIND[lead.id] ? `, a ${KIND[lead.id]}` : "";
  const notes = aroma.length && kind ? ` with ${list(aroma)} notes` : "";
  const out = [`Its terpene fraction is led by ${lower(lead.id)} (median ${lead.med.toFixed(2)}%)${kind}${notes}.`];
  if (rest.length) {
    const named = rest.map((t, i) => `${i === 0 ? terpName(t.id) : lower(t.id)} (${t.med.toFixed(2)}%)`);
    out.push(`${list(named)} ${rest.length === 1 ? "follows" : "follow"}.`);
  }
  if (top.some((t) => t.id === "beta_caryophyllene")) {
    out.push("β-Caryophyllene is a common cannabis terpene reported to bind the CB2 receptor of the endocannabinoid system, though later cell studies found that action weak or absent.");
  }
  return out;
}

// Chemistry, ancestry and terpenes as separate paragraphs; empty ones are left out.
export function profileParagraphs(strain) {
  const name = strain.name;
  let chemistry;
  if (!strain.tests) chemistry = [`No lab tests for ${name} are on file yet.`];
  else if (strain.thc) chemistry = [chemotype(name, strain.thc, strain.cbd), potency(strain)];
  else chemistry = [`${name} has ${strain.tests.toLocaleString("en-US")} lab ${strain.tests === 1 ? "test" : "tests"} on file, but too few usable THC results to give a range.`];
  return [chemistry, ancestry(strain.lineage), volatiles(strain.terpenes)].filter((p) => p.length);
}

export function profileSentences(strain) {
  return profileParagraphs(strain).flat();
}

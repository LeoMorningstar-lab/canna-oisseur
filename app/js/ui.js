import { budSvg } from "./bud.js";
import { cardModel, geneticsModel } from "./card.js";
import { feelModel, strengthScale } from "./feel.js";
import { profileParagraphs } from "./profile.js";

// Keep "β-caryophyllene" and ISO dates from breaking at their hyphens.
const noBreak = (text) => text.replace(/([αβγδ])-/g, "$1\u2011").replace(/(\d)-(\d)/g, "$1\u2011$2");

// Small DOM helper: el("p", {class: "x"}, "text", childNode). Text is always set as text, never HTML.
function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(attrs)) {
    if (value === null || value === undefined || value === false) continue;
    if (name.startsWith("on")) node.addEventListener(name.slice(2), value);
    else node.setAttribute(name, value === true ? "" : value);
  }
  for (const child of children.flat()) {
    if (child === null || child === undefined || child === false) continue;
    node.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return node;
}

export function showMessage(root, text) {
  const message = el("p", { class: "message", tabindex: "-1" }, text);
  root.replaceChildren(message);
  message.focus();
}

export function mountAgeGate(root, onYes) {
  // On a slow first visit the strain list takes a moment; say so, and don't start a second download.
  function confirm() {
    for (const button of gate.querySelectorAll("button")) button.disabled = true;
    gate.append(el("p", { class: "message", role: "status" }, "Loading the strain list…"));
    onYes();
  }
  const gate = el("section", { class: "gate", "aria-labelledby": "gate-title" },
    el("h1", { id: "gate-title" }, "Canna-oisseur"),
    el("p", {}, "Canna-oisseur is for dispensary staff 21 and older. Are you 21 or older?"),
    el("div", { class: "gate-actions" },
      el("button", { class: "btn btn-yes", type: "button", onclick: confirm }, "Yes, I'm 21+"),
      el("button", {
        class: "btn btn-no", type: "button",
        onclick: () => showMessage(root, "Sorry, this app is for adults 21 and older."),
      }, "No")));
  root.replaceChildren(gate);
  gate.querySelector(".btn-yes").focus();
}

const SCALE_STEP = 0.5;

function terpRows(terps, ranges, scaleMax) {
  return terps.map((t, i) => {
    const left = (t.lo / scaleMax) * 100;
    const width = Math.max(((t.hi - t.lo) / scaleMax) * 100, 0);
    const mid = (t.med / scaleMax) * 100;
    return el("li", { class: "terp" },
      el("span", { class: "terp-name" }, ranges[i].name),
      el("span", { class: "bar-track", "aria-hidden": "true" },
        el("span", { class: "bar-span", style: `left:${left}%;width:${width}%` }),
        el("span", { class: "bar-mid", style: `left:${mid}%` })),
      el("span", { class: "terp-range" }, ranges[i].range));
  });
}

const listWords = (items) => (items.length > 1 ? `${items.slice(0, -1).join(", ")} and ${items.at(-1)}` : items[0] ?? "");

function renderFeel(feel) {
  const section = el("section", { class: "facet feel" }, el("h2", {}, "Likely feel"));
  if (feel.strength) {
    section.append(el("p", { class: "feel-strength" },
      el("strong", {}, feel.strength.label),
      ` (ranks above ${feel.strength.higherThan}% of them)`));
  }
  if (feel.words.length) {
    const words = feel.words.join(", ");
    section.append(el("p", { class: "big" }, words[0].toUpperCase() + words.slice(1),
      el("span", { class: "feel-from" }, ` (from ${listWords(feel.from)})`)));
  }
  section.append(el("p", { class: "note" },
    "Based on its THC level and terpenes (mostly animal research). Effects vary by person, dose and tolerance. ",
    el("a", { href: "about.html#likely-feel" }, "How this is worked out")));
  return section;
}

const outLink = (href, text) => el("a", { href, target: "_blank", rel: "noopener noreferrer" }, text);

function renderGenetics(g) {
  const section = el("section", { class: "facet genetics" }, el("h2", {}, "Genetics"));
  if (g.lookup) {
    section.append(el("p", {}, "Genetics not on file yet. ", outLink(g.lookup, "Look up genetics")));
    return section;
  }
  const cross = el("p", { class: "cross" });
  g.parents.forEach((p, i) => {
    if (i) cross.append(" × ");
    cross.append(p.key ? el("a", { href: `#${p.key}` }, p.name) : p.name);
  });
  section.append(cross);
  const meta = [g.breeder && `Bred by ${g.breeder}`, g.type].filter(Boolean).join(" · ");
  if (meta) section.append(el("p", {}, meta));
  if (g.notes) section.append(el("p", { class: "note" }, g.notes));
  if (g.source?.url) {
    section.append(el("p", { class: "note" }, "Source: ", outLink(g.source.url, g.source.title || "breeder page"),
      g.source.accessed ? `, checked ${noBreak(g.source.accessed)}` : ""));
  }
  return section;
}

function renderCard(strain, scale, byKey = new Map()) {
  const card = cardModel(strain);
  const art = el("div", { class: "hero-art" });
  art.innerHTML = budSvg(strain); // our own generated SVG; no strain text is placed in it
  const parts = [
    el("figure", { class: "hero" }, art, el("figcaption", {}, "Illustration, colored by its terpenes")),
    el("h1", { tabindex: "-1" }, card.title),
  ];
  const profile = profileParagraphs(strain);
  if (profile.length) {
    parts.push(el("section", { class: "facet profile" }, el("h2", {}, "Profile"), ...profile.map((p) => el("p", {}, noBreak(p.join(" "))))));
  }
  const feel = feelModel(strain, scale);
  if (feel) parts.push(renderFeel(feel));
  parts.push(renderGenetics(geneticsModel(strain, byKey)));

  if (card.terpTop.length) {
    const terps = strain.terpenes;
    const scaleMax = Math.max(SCALE_STEP, Math.ceil(Math.max(...terps.map((t) => t.hi)) / SCALE_STEP) * SCALE_STEP);
    const list = el("ul", { class: "terps" }, terpRows(terps.slice(0, 3), card.terpTop, scaleMax));
    const section = el("section", { class: "facet" }, el("h2", {}, "Terpenes"), list);
    if (card.terpMore.length) {
      const more = el("ul", { class: "terps", id: "more-terps", hidden: true }, terpRows(terps.slice(3), card.terpMore, scaleMax));
      const button = el("button", { class: "more", type: "button", "aria-expanded": "false", "aria-controls": "more-terps" },
        `More terpenes (${card.terpMore.length})`);
      button.addEventListener("click", () => {
        const open = more.hidden;
        more.hidden = !open;
        button.setAttribute("aria-expanded", String(open));
        button.textContent = open ? "Fewer terpenes" : `More terpenes (${card.terpMore.length})`;
      });
      section.append(more, button);
    }
    section.append(el("p", { class: "scale" }, `Bars run from 0 to ${scaleMax.toFixed(1)}%; the dark tick is the median.`));
    section.append(el("p", { class: "note" }, card.terpNote));
    parts.push(section);
  }

  if (card.thc) {
    parts.push(el("section", { class: "facet" }, el("h2", {}, "THC"),
      el("p", { class: "big" }, card.thc),
      el("p", { class: "note" }, `typical range from ${strain.thc.n} lab ${strain.thc.n === 1 ? "test" : "tests"}`)));
  }
  if (card.cbd) {
    parts.push(el("section", { class: "facet" }, el("h2", {}, "CBD"), el("p", { class: "big" }, card.cbd)));
  }
  if (card.aroma) {
    parts.push(el("section", { class: "facet" }, el("h2", {}, "Aroma"), el("p", {}, card.aroma)));
  }
  if (card.missing.length) {
    parts.push(el("ul", { class: "missing" }, card.missing.map((line) => el("li", {}, line))));
  }
  parts.push(el("section", { class: "facet" }, el("h2", {}, "Sources"),
    el("ul", { class: "sources" }, card.sources.map((s) =>
      el("li", {}, s.url ? el("a", { href: s.url, target: "_blank", rel: "noopener" }, s.label) : s.label)))));

  return el("article", { class: "card" }, parts);
}

function renderNotFound(query, closest) {
  const parts = [el("h1", { tabindex: "-1" }, `No record for “${query}”.`)];
  if (closest.length) {
    parts.push(el("p", {}, "Closest matches:"),
      el("ul", {}, closest.map((s) => el("li", {}, el("a", { href: `#${s.key}` }, s.name)))));
  } else {
    parts.push(el("p", {}, "Nothing close. Check the spelling, or try the strain's other name. House strains often have no record."));
  }
  return el("section", { class: "notfound" }, parts);
}

function renderIntro(data) {
  const dates = data.labDates ? ` Lab results run from ${data.labDates.from.slice(0, 4)} to ${data.labDates.to.slice(0, 4)}.` : "";
  return el("section", { class: "intro" },
    el("p", {}, `Type a strain name to see its terpenes, THC and aroma. ${data.strains.length.toLocaleString()} strains on file.${dates}`),
    el("p", {}, "Batches vary, so the jar's lab label is the final word."));
}

export function mountApp(root, data, search) {
  const byKey = new Map(data.strains.map((s) => [s.key, s]));
  const scale = strengthScale(data.strains);
  const input = el("input", {
    id: "q", type: "search", placeholder: "Strain name", autocomplete: "off",
    autocapitalize: "words", spellcheck: "false", enterkeyhint: "search", "aria-controls": "suggestions",
    role: "combobox", "aria-autocomplete": "list", "aria-expanded": "false",
  });
  const status = el("p", { id: "suggest-status", class: "sr-only", "aria-live": "polite" });
  const list = el("ul", { class: "suggestions", id: "suggestions", "aria-label": "Suggestions" });
  const form = el("form", { class: "search", role: "search" },
    el("label", { for: "q", class: "sr-only" }, "Strain name"), input, list, status);
  // No live region here: the card's title takes focus, which announces it without reading the whole card.
  const result = el("div", { id: "result" });
  root.replaceChildren(
    el("header", { class: "bar" },
      el("div", { class: "bar-top" },
        el("a", { class: "mark", href: "#" }, "Canna-oisseur"),
        el("nav", { "aria-label": "Pages" }, el("a", { href: "settings.html" }, "Settings"), el("a", { href: "about.html" }, "About"))),
      form),
    result);

  const clearSuggestions = () => {
    list.replaceChildren();
    input.setAttribute("aria-expanded", "false");
    status.textContent = "";
  };
  // Tapping the card that's already open has no hash change to react to, so re-show it directly.
  const open = (key) => {
    if (location.hash === `#${key}`) showFromHash();
    else location.hash = key;
  };

  function showFromHash() {
    const match = /^#([a-z0-9]+)$/.exec(location.hash);
    clearSuggestions();
    if (!match) {
      result.replaceChildren(renderIntro(data));
      return;
    }
    const strain = byKey.get(match[1]);
    if (!strain) {
      result.replaceChildren(renderIntro(data));
      return;
    }
    input.value = strain.name;
    input.blur();
    result.replaceChildren(renderCard(strain, scale, byKey));
    window.scrollTo(0, 0);
    result.querySelector("h1")?.focus({ preventScroll: true });
  }

  input.addEventListener("input", () => {
    const items = search.suggest(input.value, 8);
    list.replaceChildren(...items.map((s) =>
      el("li", {}, el("button", { type: "button", onclick: () => open(s.key) }, s.name))));
    input.setAttribute("aria-expanded", String(items.length > 0));
    status.textContent = !input.value.trim() ? "" : items.length === 1 ? "1 suggestion" : `${items.length} suggestions`;
  });
  input.addEventListener("keydown", (event) => {
    if (event.key === "ArrowDown") {
      list.querySelector("button")?.focus();
      event.preventDefault();
    } else if (event.key === "Escape") {
      clearSuggestions();
    }
  });
  list.addEventListener("keydown", (event) => {
    const buttons = [...list.querySelectorAll("button")];
    const i = buttons.indexOf(document.activeElement);
    if (event.key === "ArrowDown" && i < buttons.length - 1) { buttons[i + 1].focus(); event.preventDefault(); }
    if (event.key === "ArrowUp") { (i > 0 ? buttons[i - 1] : input).focus(); event.preventDefault(); }
    if (event.key === "Escape") { clearSuggestions(); input.focus(); }
  });
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const query = input.value.trim();
    if (!query) return;
    const { strain, closest } = search.lookup(query);
    if (strain) {
      if (location.hash === `#${strain.key}`) showFromHash();
      else open(strain.key);
      return;
    }
    clearSuggestions();
    input.blur();
    result.replaceChildren(renderNotFound(query.slice(0, 60), closest));
    result.querySelector("h1")?.focus({ preventScroll: true });
  });

  window.addEventListener("hashchange", showFromHash);
  showFromHash();
  if (!location.hash) input.focus();
}

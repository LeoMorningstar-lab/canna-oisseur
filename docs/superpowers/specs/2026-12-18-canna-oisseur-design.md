# Canna-oisseur: design

Date: 2026-12-18. Status: approved by Bill ("sounds good, and its for only budtenders"); lineage source changed to a curated list ("Build our own lineage list") after SeedFinder's API turned out to be discontinued.

## Intent

A budtender at the counter types a strain name and, within seconds, gets a trustworthy answer: the strain's lineage, its terpenes, its typical THC/CBD and the other known details. The point is a fast, honest answer to "what is this and what's it like" while a customer waits.

## Who it's for

Budtenders only (dispensary staff), at any dispensary, on any phone. Shoppers are not the audience.

## Goals

- Look up any strain by name, forgiving typos and nicknames ("GSC" finds Girl Scout Cookies).
- Every strain in the app opens instantly, with no cell signal.
- Show lineage (parents; tap a parent that is also in the app to open it), breeder and stated type, terpenes as typical ranges from lab tests with the number of tests and the states they came from, THC/CBD ranges, and aroma notes derived from the terpenes.
- Say where every number came from, on the card.
- Free to use, and free to run.

## Non-goals

- Shoppers as an audience, shopper-facing copy, deals.
- Accounts, sync, favorites shared between people.
- Photos of the plant. Flowering time and other grower details.
- Lineage for every strain ever named. Lineage covers the curated list only.

## Anti-goals (would make it a failure even if it works)

- Presenting one terpene profile as "the" profile. Batches vary; the jar's lab label is the final word, and the card says so.
- A lineage entry without a source, or a guessed one. No source found means no entry.
- Ordering, menus, prices, pickup or anything that facilitates a sale.
- Medical or effect claims.
- Using data whose terms forbid it (no Leafly data; no copying SeedFinder's database).
- Ads, tracking, analytics.

## Data sources

| What | Source | Notes |
|---|---|---|
| Terpenes, THC/CBD | Cannlytics "cannabis_results" (CC BY 4.0), state lab results | Individual terpenes: Nevada, Utah, New York (columns); California, Massachusetts, Florida (inside each result's `results` list). THC only: Michigan (June 2020 to January 2023), Maryland. Rhode Island and Oregon have no product names and are skipped. |
| Lineage, breeder, stated type | `data/lineage.csv`, researched by Claude | Starts with the most-tested strains. Each row cites the breeder's own published cross (or a seed bank listing that quotes the breeder), with link and access date. |
| Aroma notes | Fixed terpene-to-aroma table in the app | Each descriptor checked against a cited reference listed on the About page. |

## Constraints

- **Licenses.** Cannlytics data is CC BY 4.0: credit on the card and the About page. Fuse.js is Apache-2.0: keep its notice.
- **Age.** The app lives at a public web address, so it asks "21 or older?" on first open and remembers the answer on that device.
- **Identity.** Personal project: no employer domain, name, logo or accounts anywhere. Hosting and the code repository use Bill's personal GitHub account.
- **Network.** Claude's cloud workspace and Bill's PC shell can't reach Hugging Face, so the data build runs in GitHub Actions (GitHub's own servers), which also publishes the site.

## Approaches considered

| Approach | Trade-off | Verdict |
|---|---|---|
| **A. Web app that installs to the home screen** (Android and iPhone) | One codebase, any phone, free hosting on GitHub Pages. Needs a GitHub account; offline needs caching set up. | **Picked.** Budtenders carry both kinds of phone. |
| B. Native Android app, like Juice of Sky | Reuses Bill's toolchain; leaves out iPhones. | Dropped. |
| C. Wrap an existing strain service | All The Bud shut down 30 Sept 2026; SeedFinder's API was discontinued 1 July 2024; Leafly's terms forbid it. | Ruled out. |

Lineage source options (Bill picked the curated list): ask SeedFinder for permission; build our own list; drop lineage.

## Design

**Search.** One box at the top. Suggestions appear as you type. Matching forgives typos and uses an alias list (common nicknames, "#" numbering, "OG"/"O.G." spellings).

**Result card.**

```
Strain name                          Hybrid (breeder's description)
Bred by Breeder
Lineage    Parent A × Parent B   (tap a parent to open it)
Terpenes   Myrcene x–y% · Limonene x–y% · Caryophyllene x–y%   [More]
           from N lab tests (NV, NY) · batches vary, check the label
THC / CBD  typical ranges from lab tests
Aroma      earthy, citrus, peppery (from its terpenes)
Sources    Lab data: Cannlytics (CC BY 4.0) · Lineage: <breeder page>
```

**Speed.** The whole database ships inside the app, so every lookup is instant and works offline after the first visit.

**Not found.** Shows the closest matches and says plainly there's no record. House strains often have none.

**About page.** Data sources, licenses, credit lines, data dates ("lab results from <earliest> to <latest>"), the batch-variation note, and the aroma reference.

## Builder's calls (Claude's, open to change)

- Plain HTML, CSS and JavaScript web app with an offline cache (service worker); no framework.
- Fuzzy search with Fuse.js 7.5.0 (Apache-2.0). (An earlier draft said MIT; npm lists Apache-2.0.)
- Data build: Python 3 with pandas, run by a GitHub Actions workflow (monthly and on demand) that downloads the state files, builds `strains.json` and publishes the site to GitHub Pages.
- Ranges: 10th to 90th percentile when a strain has 5 or more tests; lowest to highest for 3 or 4 tests; no range under 3.
- Flower only, as each state's lab records label it (no concentrates, edibles, vapes or shake). Michigan labels pre-roll material as flower; it counts, since it is the same batch ground.
- Visual style chosen during the build and shown to Bill before publishing.

## Open items

1. **Units.** Nevada and New York report terpenes in percent. Utah, California, Massachusetts and Florida units are confirmed from the first full build's report before their data is used.
2. **Recency.** The newest lab results in the source sets are from 2023 to 2025. Strains released since then won't have lab ranges; they can still carry lineage.
3. **Name matching quality.** Measured in the first build's report; the alias list grows from the misses.

## Added 2026-12-18 at Bill's request: Settings

"create a settings to change colors, text etc for those that need to." A Settings page, saved on each phone only:

- Theme: follow the phone (default), light, dark, high contrast.
- Text size: standard (default), large, extra large.
- Accent color (the range bars and highlights): presets Amber (default), Sage, Lilac, Coral, Blue, plus a custom color picker. A custom color that is hard to see against the background (contrast below 3:1) gets a warning, not a block.
- Less motion: follow the phone (default) or always reduce.
- Reset to defaults.

Bill also asked for a picture of the flower or bud on the card and for the app to be "as eye appealing and user friendly as possible".

## Added 2026-12-18: bud illustration and app icon (Bill: "An original bud illustration drawn for the app and use the attached for the app icon")

- Every card opens with an original bud illustration drawn in code (SVG), not a photo. Its colors come from the strain's leading terpene family: citrus (limonene, terpinolene, ocimene) lime and gold; earthy (myrcene, humulene, camphene) deep forest green; spicy (caryophyllene) olive with rust hairs; floral (linalool, bisabolol) green with lilac tips; piney (pinene, carene, eucalyptol) blue-green; no terpene data: neutral sage. The cluster's shape varies with the strain's name so cards don't look identical.
- It is labeled as an illustration colored by its terpenes, so no one takes it for a photo of that jar.
- The app icon is Bill's logo (green leaf, gold ring, "Canna-oisseur" lettering on cream), supplied by Bill.


## Lineage sources (Bill, 2026-12-18 11:28)

Accepted: Weedmaps strain pages and GrowDiaries breeder pages, besides a breeder's own page. Any conflicting cross is noted on the row. Excluded: dispensary menus, Leafly, SeedFinder. Research runs in small batches across sessions to conserve usage.

## Changed 2026-12-18 11:42: lineage removed (Bill: "get rid of lineage because nothing comes up on it at all")

Only 7 strains had sourced lineage, so cards no longer show lineage, breeder or type, and the About page drops its lineage section. The 7 researched rows stay in `data/lineage.csv` for possible later use. Lineage research (plan Tasks 10 and 11) is cancelled.

## Added 2026-12-18 11:49: Likely feel (approved by Bill: "yes build it that way")

Every card with THC or a qualifying terpene shows "Likely feel":
- Strength from the THC midpoint ranked against all strains on file: Mild (bottom quarter), Moderate, Strong, Very strong (top quarter), with "typical THC higher than N% of strains on file".
- Up to three feel words from the strain's top three terpenes, only for terpenes the cited review supports: myrcene relaxing, linalool calming, limonene mood-lifting, alpha-pinene alert. β-caryophyllene and others get none.
- Note: "Based on its THC level and terpenes (mostly animal research). Effects vary by person, dose and tolerance." No medical claims.
- About page explains the method and cites Russo (2011) and Santiago et al. (2019, which found no THC-terpene interaction at CB1/CB2).
This supersedes the earlier anti-goal "Medical or effect claims" for effects only; medical claims stay out.

## Changed 21:03: Likely feel wording after the final review (Bill approved)

- THC level reads "THC lower than most strains on file" (bottom quarter), "THC about average for strains on file" (middle half) or "THC higher than most strains on file" (top quarter), followed by "(ranks above N% of them)". The About page says it is a lab number, not a prediction of how high someone gets (Bidwell et al., JAMA Psychiatry, 2020). This replaces Mild / Moderate / Strong / Very strong above.
- Feel words only for myrcene (relaxing) and linalool (calming), and only when the terpene is at least 0.1% in a typical test. Limonene (mood-lifting) and α-pinene (alert) are dropped: the evidence is thin, and "mood-lifting" leaned toward a medical claim.

## Added 12-19 06:40: Genetics (Bill approved: research from breeders; parents and breeder, indica/sativa lean, aroma notes)

- **Why.** Budtenders get asked "what's it crossed with?" and "what's it smell like?" Seed-bank pages (ILGM's Chocolope page, for one) have this, but ILGM's terms §9.2 forbid using its content without written consent, so it joins Leafly and SeedFinder as excluded.
- **Sources, in order.** The breeder's own page; then Weedmaps strain pages and GrowDiaries breeder pages (approved 12-18). Never ILGM, Leafly, SeedFinder, dispensary menus or AI-scraped strain databases. Facts only, in our own words, one source link and access date per strain; a conflicting cross goes in the notes.
- **Fields.** Parents; breeder; type, one of Indica, Mostly indica, Hybrid, Mostly sativa, Sativa; up to five single-word aroma notes as the breeder describes them; notes. No grow info, no seller-reported effects, no seller THC figures (lab data stays the only THC).
- **Coverage.** Research in order of lab-test count, top 500 first (47% of lab tests), about 25 strains per session. A strain whose genetics no allowed source publishes goes in `data/lineage-not-found.csv` (name, checked) so it isn't researched twice.
- **Card.** A "Genetics" section after Likely feel: the cross (each parent links to its own card when on file), "Bred by X · Mostly sativa", "Breeder's aroma notes: …", the note, and "Source: <title>, checked <date>". Without a row: "Genetics not on file yet." plus a "Look up genetics" link to a DuckDuckGo search for "<name> strain genetics breeder" (new tab, no referrer).
- **Not doing.** Grow info; effects; buying links.
- **Changed 12-19 (Bill: "Breeders, then Weedmaps", knowing Weedmaps' Acceptable Use Policy bars copying its pages):** Weedmaps strain pages are an allowed source when no breeder page is used. Their flavors are user-reported, so the card label is "Reported aroma", not "Breeder's aroma notes".

## Added 12-19 07:00: Profile paragraph (Bill: "Yes, let's make this happen. Be the best")

- **Why.** Bill wants every card explained in our own words, in the voice of a cannabis and endocannabinoid scientist, with nothing copied from other sites.
- **What.** A "Profile" section under the strain name, generated in the app from our own data: chemotype (Type I THC-dominant, Type II mixed, Type III CBD-dominant, from the typical THC and CBD; Type I when CBD is under 0.5% or THC outweighs it 5:1, Type III when CBD outweighs THC 5:1), the THC and CBD ranges with test count and state names, the researched cross and breeder, the leading terpenes with their chemical class and aroma, and, when β-caryophyllene is among the top three, that it was reported to bind CB2 (Gertsch et al. 2008) though later cell studies found the effect weak or absent (Santiago et al. 2019; Finlay et al. 2020). No chemotype when CBD isn't reported. No effects or medical claims.
- **Removed.** Weedmaps' user flavor tags (the "Reported aroma" line); the 31 cross notes rewritten in our own words.
- **Strain Weaver** (strainweaver.com): leads only. Its terpene and effect figures are model estimates and it lists medical use cases; a cross found there is stored only after confirming it on a breeder or Weedmaps page.

# Biblia — Design Specification

Site: `robertmcatee/biblia`, published at https://robertmcatee.net/biblia/ (built output in `docs/`).
This file documents the design as found in the code on 2027-01-01 (`docs/assets/style.css`, `docs/assets/app.js`, page templates in `scripts/build_site.py`, and the generated pages in `docs/`). Biblia and Catechismus share this reader system; this is the full spec of that shared system.

## Register

Record — the estate's register of record. Ground, tile, and ink match the Style of Record exactly (`--bg`, `--paper`, `--ink`, `--muted`, `--line` below). The accent tokens do not: `--red` and `--gold` in this code are reader-local values, not the estate livery pair (gules `#86160E` / or `#BC8A4A`, which appear only inside the kit ribbon) and not the Record palette's named red/gold.

## Colour tokens

Defined in `docs/assets/style.css` as CSS custom properties. Light is `:root`; dark is `html[data-theme="dark"]`.

| Token | Light | Dark | Use in code |
|---|---|---|---|
| `--bg` | `#f7f1e1` | `#16120e` | Page ground (`body` background) |
| `--paper` | `#fdfaf1` | `#221b14` | Header, tiles, form fields |
| `--ink` | `#33241a` | `#ece0c8` | Body text |
| `--muted` | `#7a6a55` | `#a3906f` | Secondary text, footer, edition line |
| `--red` | `#6e1423` | `#d08790` | Links, brand cross, verse numbers, testament headings |
| `--gold` | `#a67c2e` | `#c9a24d` | Header/footer double rules, kicker, target highlight (at 22% via `color-mix`) |
| `--line` | `#c9ba98` | `#4d3f2b` | Borders, pager rules, tile outlines |
| `--soft` | `#f3ecd9` | `#2b2115` | Notes, current-mode pill, hover ground |
| `--focus` | `#1455a3` | `#8db8ec` | `:focus-visible` outline (3px, 2px offset) |
| `--size` | `1.16rem` (default) | same | Reading-text size; see Reading settings |

## Type

- Body stack: `'Tobacco Serif', Georgia, 'Times New Roman', serif`; `line-height: 1.55` on `body`.
- Reading text (`.text`): `font-size: var(--size)`, `line-height: 1.78`, paragraphs justified with `hyphens: auto` (left-aligned at ≤640px).
- Verse numbers (`sup.vno`): `system-ui, sans-serif`, 600, `0.62em`, in `--red`.
- Brand (`.brand`): small-caps, `letter-spacing: .22em`, `1.25rem`; its `✠` is `--red`. Hero `h1`: small-caps, weight 400, `clamp(2.4rem, 8vw, 4.5rem)`. Chapter `h1.chapter`: weight 400, `2.2rem`, centred. Kicker: uppercase, `.75rem`, `letter-spacing: .18em`, `--gold`.

## Layout — load-bearing rules in the code

- Reading column: `main { max-width: 46rem; padding: 2rem 1.15rem 4rem }`. Wide pages (`main.wide`, index/contents): `max-width: 72rem`.
- Header (`.site`): sticky (`top: 0`, `z-index: 5`), `--paper` ground, `border-bottom: 3px double var(--gold)`. Inside it `.bar` and `.tools` are capped at `72rem`. At ≤640px the header becomes `position: static`.
- Footer: the site's own one-line footer, `border-top: 3px double var(--gold)`, centred, `.88rem`, `--muted`. It is not the estate grouped footer; no `data-estate-footer` placeholder exists in this repo.
- Book index (`.books`): grid `repeat(auto-fill, minmax(min(10.5rem, 100%), 1fr))`, tiles `--paper` with a 1px `--line` border, hover border `--gold`. Chapter index (`.chapters`): flex wrap of `2.8rem × 2.8rem` numbered tiles.
- Pager (`.pager`): flex space-between, 1px `--line` rules top and bottom; prev/next also bound to the arrow keys in `app.js`.
- Parallel mode (`.prow`): two equal columns, `gap: 1.6rem`, collapsing to one column at ≤640px, where the Latin column is muted, indented, and left-ruled.
- Print (`@media print`): header, pager, and footer are hidden; body ground is `#fff`.
- Accessibility in code: skip link (`.skip`), visually hidden labels (`.sr`), `:focus-visible` outline from `--focus`.

## Page chrome and structure (Biblia)

- Modes in the header nav: English / Latin / Spanish / Parallel / Search, current mode marked `aria-current` (pill: `--gold` border, `--soft` ground). Modes are `data-mode` on `body` (`english` default) with texts Douay-Rheims 1899, Clementine Vulgate 1598, Torres Amat 1883–1884, and an English/Latin parallel.
- Tools row: book picker, chapter picker (on chapter pages), go-to-reference form, and the settings group (A−, A+, verse-numbers toggle, theme toggle).
- Content unit: one static page per book/chapter; verses are `#v<n>` anchors, verse paragraphs `.text p` (poetry/quotation paragraphs take `.q`, hanging indent). `:target` verses highlight with `--gold` at 22%.
- Index: hero, then book tiles grouped under Old Testament / New Testament headings (`.testament`: small-caps, `--red`, `--line` rule).

## Reading settings and dark mode

All in `docs/assets/app.js`; all persist in `localStorage`; nothing is sent to a server.

- Theme: `html[data-theme]` is set on load from `localStorage` key `bible-theme`, falling back to `prefers-color-scheme`. The `◐` button (`data-act="theme"`) toggles it and writes the key. Dark mode is therefore a full token swap (table above), not a filter or a separate stylesheet.
- Text size: `--size` is set inline from key `bible-size` (default `1.16`); A−/A+ step it by `0.07`, clamped `0.95–1.6`.
- Verse numbers: `html[data-verses]` from key `bible-verses` (default `on`); `off` hides `sup.vno`.

## Estate kit status — on the kit (repaired 2027-01-01)

On the kit for the ribbon and the typeface; the local copies and builder gaps flagged in the 2027-01-01 design pass were repaired the same day (see the repair notes below).

- Ribbon (kit, JS-injected): `docs/assets/app.js` ends with a kit loader (comment dated 2026-12-28). If no `assets/estate/estate.css` link is present it adds one for `https://robertmcatee.net/assets/estate/estate.css`, plants `<div data-estate-ribbon data-font="georgia">` as the first body child, and loads `https://robertmcatee.net/assets/estate/estate.js`, which injects the band. Chapter pages carry no kit tags of their own and get the ribbon only this way — verified live: a chapter page's static HTML has no estate link, while the index does.
- Static fallback (kit-classed, allowed): every published page carries a static estate.css `<link>` and a `<noscript>` ribbon in kit classes (`estate-ribbon estate-ribbon--georgia`, door `ROBERT MᶜATEE`, stops Projects / The Log), emitted by the builder template. Before the 2027-01-01 repair only `docs/index.html`, `docs/search.html`, and `docs/about.html` carried them.
- Local copy — REPAIRED 2027-01-01: `docs/assets/style.css` (and its `site/` twin) previously opened with four local `@font-face` rules for Tobacco Serif serving local `.otf` files. The rules are removed and the unreferenced font files deleted from both trees; the face now comes only from the kit's estate.css (WOFF2 first, then TTF), as STANDARDS-QC.md requires.
- No local `.mc` and no local ribbon CSS/markup (outside the allowed noscript fallback) were found; the name appears in set type only inside the kit ribbon.
- No grouped estate footer: readers stand outside the grouped footer's list in STANDARDS-QC.md, and this code carries only its own one-line footer (above).
- Builder gap — REPAIRED 2027-01-01: the page template in `scripts/build_site.py` now emits the estate.css `<link>` and the noscript ribbon on every page, and `site/assets/app.js` — which still carried the retired 2026-12-25 local ribbon injector (a `.house-ribbon` div with inline styles in the retired livery) — was synced to the published `docs/assets/app.js` with the kit loader. The builder still outputs to `site/`; `docs/` is synced from a verified build. A fresh build was verified to differ from the previously published pages only by the added kit chrome (5,632 of 5,635 pages; the other 3 already carried it).

## Design changes

Design changes are made in this file first, then in code.

# Biblia — static Bible reader prototype

An independent prototype, not a Vatican publication and not endorsed by the
Holy See. It contains **no** modern Vatican, New American Bible, or
*Nova Vulgata* text, and no Vatican logos.

## Preview

```sh
cd site && python3 -m http.server 8765
# open http://127.0.0.1:8765/
```

Reading pages also work from plain files; search fetches a static JSON index,
so use HTTP (any static host) for the full prototype.

## Texts and provenance

| Text | Source | Rights notice in archive | SHA-256 of archive |
|---|---|---|---|
| *The Holy Bible in English, Douay-Rheims American Edition of 1899, translated from the Latin Vulgate* (Challoner revision) | eBible.org `engDRA` USFX, https://ebible.org/Scriptures/engDRA_usfx.zip (source files dated 2026-12-07) | "Public Domain … courtesy of eBible.org" (`sources/engDRA/copr.htm`) | `4381661519aa3cd2c89cd6b4b792d65dfdfe109caf87c0e4c72f68bd0ec72b96` |
| *Clementine Vulgate of 1598 with Glossa Ordinaria Migne edition 1880* | eBible.org `latVUC` USFX, https://ebible.org/Scriptures/latVUC_usfx.zip (text dated 2014-08-23) | "Public Domain" (`sources/latVUC/copr.htm`) | `9c96c7e95aeb246bb930d9639b4ca304480bbf35b55357a306651684d83894dc` |

The Latin archive's Glossa Ordinaria commentary (`<f>` elements) is
deliberately excluded: scripture only, no commentary. The English source
carries no footnotes or section headings, so none are invented. Paragraph
and poetry blocks are preserved as the sources carry them (prose chapters
are often one long paragraph in these editions).

Both sources contain the complete 73-book Catholic canon, including Tobit,
Judith, Wisdom, Sirach, Baruch (6 ch.), 1–2 Maccabees, Esther in 16 chapters
and Daniel in 14 (the Greek additions in Vulgate placement). Not in either
source, and outside the canon: the Clementine appendix (3–4 Esdras, Prayer
of Manasses) and the unnumbered Sirach prologue. Books are presented in
Catholic canon order, not the archives' file order.

Numbering is Vulgate throughout, including the Psalms (*Dominus regit me* =
Psalm 22). In 14 chapters the two editions divide a final verse boundary
differently (e.g. Genesis 5, John 11); parallel pages state this and leave
the absent number empty.

## Architecture

Static only: no database, accounts, application server, AI, tracking, or
reader data. One HTML page per chapter per mode (English / Latin / parallel),
clean paths (`english/john/1.html#v14`), stable verse anchors, book/chapter
pickers, previous/next (also arrow keys), direct reference entry with common
and Douay-Rheims aliases (`John 1:14`, `Ps 22`, `Ecclesiasticus 3`,
`3 Kings 18`), all-words full-text search over a static JSON index per
language (4.9 MB / 4.3 MB, loaded only on the search page, first 200 hits),
light/dark, text size, optional verse numbers (preferences in localStorage),
skip link, labels, focus rings, `lang` attributes, print CSS.

```
sources/   downloaded USFX archives + extracted XML and rights notices
scripts/   books.py (canon, slugs, aliases) · import_usfx.py · build_site.py · validate.py
data/      structured JSON per text + validation.json
site/      the finished static site (4,227 HTML pages)
tests/     browser screenshots
```

Rebuild: `python3 scripts/import_usfx.py && python3 scripts/build_site.py &&
python3 scripts/validate.py`

## Validation (2026-12-10)

`validate.py` re-extracts every verse from the source XML by a second code
path, compares it verse-for-verse with the JSON and with the text parsed back
out of the generated HTML, and checks every local link. It exits non-zero on
any difference.

- English: 73 books, 1,334 chapters, 35,811 verses — XML = JSON = HTML
- Latin: 73 books, 1,334 chapters, 35,809 verses — XML = JSON = HTML
- Local links checked: 66,341; broken: 0

Browser-tested in headless Chromium over a local static server: home, John 1
(verse 14 anchor present and exact), parallel Psalm 22, Tobit 3 in dark mode
at phone width, live search, and a scripted reference-form submission
("1 Maccabees 2:27" landed on 1 Maccabees 2). Screenshots in `tests/`.

## How the Dicastery could use this

The importer is the offer, not the texts. Point `import_usfx.py` at a USFX/
USFM-derived export of any translation the Holy See is licensed to publish
(or add a small adapter for its existing HTML), keep the same structured
JSON contract, and the validator and builder run unchanged. Rights holders
keep control of their texts; the Dicastery runs the build on files it already
holds and hosts plain files anywhere. Licensed footnotes/cross-references,
where a source carries them, would be a defined extension of the JSON
contract — this prototype shows none because its public-domain sources
carry none that belong in a scripture-only reader.

Old addresses: generate a redirect table at build time from each legacy
archive path (e.g. the `ENG0839` book/chapter files) to the new chapter path,
emit it as server rules (nginx/Apache) plus static meta-refresh stubs for
hosts without rule access, and keep it under the same link validation. Verse
anchors make the new addresses citable permanently.

## Limitations

Search is all-words substring matching, capped at 200 hits, with no stemming
or phrase syntax. Parallel alignment is by verse number within these two
Vulgate-numbered editions; a modern translation would need an explicit
versification map before parallel display. Source typography is retained
(including Latin ligatures and bracketed psalm text as printed in latVUC).
No audio, lectionary, or offline package — deliberately out of scope.

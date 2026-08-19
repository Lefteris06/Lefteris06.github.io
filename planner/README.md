# Digital Planner Suite — build

Generates a complete, sellable undated digital planner product: hyperlinked PDF
planners for GoodNotes / Notability / Penly / Noteshelf / Xodo, plus stickers,
covers, a start-here guide and the marketplace listing package.

Everything is produced from code. No third-party artwork is traced, embedded or
approximated anywhere — covers, ornaments, icons and stickers are all drawn from
geometric primitives by this build.

## Quick start

```bash
python -m venv .venv && .venv/bin/pip install reportlab pillow pypdf fonttools brotli pypdfium2
.venv/bin/python planner/tools/fetch_fonts.py     # once — fetches and prepares the OFL fonts
.venv/bin/python planner/build.py --all           # everything, then verify
```

Selected targets:

```bash
python build.py --planners        # the 24 books
python build.py --theme slate     # one theme (both week starts, both page formats)
python build.py --stickers --covers --guide --mockups --listing --zip
python build.py --verify          # the full check suite
python build.py --verify --quick-chrome 60   # same, sampling tab geometry
```

## Layout

```
planner/
  build.py                CLI — the only entry point
  config/                 themes, typography, page geometry, shop branding
  core/                   canvas primitives, anchor registry, undated calendar
  pages/                  page renderers, the block engine, template + note specs
  make/                   stickers, covers, guide, mockups, listing, delivery PDF
  tools/fetch_fonts.py    reproducible font pipeline
  tests/                  the verification suite build.py --verify drives
  out/                    all generated output
```

## What `--all` produces

```
out/planners/                24 PDFs, 731 pages each, ~9 MB each
out/stickers/                1,290 sticker PNGs + 24 sheets
out/covers/                  54 covers, 1024 x 768
out/qa/                      144 sampled page renders for eyeballing
out/listing/                 title.txt, tags.txt, description.md, DELIVERY.md,
                             Start-Here-Guide.pdf, Etsy-Delivery.pdf, mockups/
out/listing/per-theme/       per-theme archives, every part under 20 MB
out/Digital-Planner-Suite.zip
```

The full ZIP is ~119 MB, which does not fit Etsy's 5-files-at-20-MB cap. The build
therefore also emits per-theme packs (1–2 files per theme, largest 19.4 MB) and a
one-page `Etsy-Delivery.pdf` for link delivery. `out/listing/DELIVERY.md` explains
both routes. Gumroad, Payhip and similar take the full ZIP as-is.

## Verification

`build.py --verify` asserts and prints a report covering page counts per block,
every internal link resolving to a real page (~23,500 per book, checked both from
the anchor registry and by walking the written PDF), no page unreachable from the
Index in more than two hops, fonts embedded and subset with no Type 3, both tab
strips present at their exact coordinates on every page, sticker count and alpha,
file size, and the marketplace pack limits.

## Design system

Cool-toned and geometric on purpose — deliberately away from the warm
beige-and-gold aesthetic that saturates this category.

| Role | Hex |
|---|---|
| Canvas | `#F4F5F6` |
| Surface | `#FFFFFF` |
| Ink | `#1C1F24` |
| Ink-muted | `#6B7280` |
| Hairline | `#DDE1E5` (0.4pt, every rule) |

Six themes vary accent / accent-tint / highlight only: Slate, Fern, Ink, Plum,
Harbour, Graphite. Highlight is capped at **one element per page** and the build
raises if a page uses it twice.

Type is Fraunces (headings) and Inter (everything else), both SIL OFL, instanced
to static weights and embedded subset into every PDF. Inter's `tnum` feature is
frozen onto the digits — and only the digits — so figures align in tables without
a tabular hyphen wrecking running text.

Navigation is the deliberate point of difference: **category tabs run down the
left edge, the month strip along the bottom**, on every page.

## Changing the shop name

`config/branding.py` — `SHOP_NAME` and `SUPPORT_EMAIL`. One place, propagates to
every cover, guide page, licence page, listing file and delivery PDF.

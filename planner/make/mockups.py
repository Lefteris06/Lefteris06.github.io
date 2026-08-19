"""Ten 2000x2000 listing images.

Device frames are drawn in code; planner pages are rasterised from the built
PDFs and composited inside them. Annotation type is Inter, matching the product.
"""
import os

import pypdfium2 as pdfium
from PIL import Image

from config.branding import PRODUCT_NAME, PRODUCT_TAGLINE, SHOP_NAME
from config.themes import THEMES, THEME_ORDER
from make.draw import HEAD, Sheet, UI, UI_MED, rgba, save
from pages.book import build_manifest

S = 2000
M = 110


class Pal:
    def __init__(self, t):
        self.accent, self.tint, self.high = rgba(t.accent), rgba(t.tint), rgba(t.highlight)
        self.ink, self.muted = rgba(t.ink), rgba(t.ink_muted)
        self.surface, self.canvas, self.hair = rgba(t.surface), rgba(t.canvas), rgba(t.hairline)


class Pages:
    """Lazy page rasteriser keyed by anchor id."""

    def __init__(self, planner_dir):
        self.dir = planner_dir
        self.idx = {it["anchor"]: i for i, it in enumerate(build_manifest())}
        self._docs = {}
        self._cache = {}

    def doc(self, name):
        if name not in self._docs:
            self._docs[name] = pdfium.PdfDocument(os.path.join(self.dir, name))
        return self._docs[name]

    def get(self, book, anchor, width=1400):
        key = (book, anchor, width)
        if key not in self._cache:
            page = self.doc(book)[self.idx[anchor]]
            scale = width / float(page.get_width())
            self._cache[key] = page.render(scale=scale).to_pil().convert("RGBA")
        return self._cache[key]


# ------------------------------------------------------------------- frames
def device(s, p, box, img, radius=26, bezel=18, label=None):
    """Tablet frame drawn from primitives with a page composited inside."""
    x0, y0, x1, y1 = box
    s.rrect((x0 - bezel, y0 - bezel, x1 + bezel, y1 + bezel), radius, fill=p.ink)
    s.rrect((x0 - bezel + 3, y0 - bezel + 3, x1 + bezel - 3, y1 + bezel - 3),
            radius - 3, outline=p.muted, width=1.5)
    cx = (x0 + x1) / 2
    s.ellipse((cx - 4, y0 - bezel / 2 - 4, cx + 4, y0 - bezel / 2 + 4), fill=p.muted)
    im = img.resize((int(x1 - x0), int(y1 - y0)), Image.LANCZOS)
    _paste(s, im, (x0, y0))
    s.rrect((x0, y0, x1, y1), 2, outline=p.hair, width=1)
    if label:
        s.text(((x0 + x1) / 2, y1 + bezel + 34), label, UI, 22, p.muted, anchor="mt")


def _paste(s, img, xy):
    from make.draw import SS
    big = img.resize((img.width * SS, img.height * SS), Image.LANCZOS)
    s.img.alpha_composite(big, (int(xy[0] * SS), int(xy[1] * SS)))


def fit_device(s, p, img, top, bottom, label=None, bezel=18):
    """Centre a device frame in the vertical band [top, bottom]."""
    lab = 46 if label else 0
    avail_h = bottom - top - lab - 2 * bezel
    avail_w = S - 2 * M - 2 * bezel
    aspect = img.width / float(img.height)
    fw = min(avail_w, avail_h * aspect)
    fh = fw / aspect
    x0 = (S - fw) / 2.0
    y0 = top + bezel + (avail_h - fh) / 2.0
    device(s, p, (x0, y0, x0 + fw, y0 + fh), img, bezel=bezel, label=label)


def _chrome(s, p, title, subtitle, footer=None, eyebrow=None):
    s.rect((0, 0, S, S), fill=p.canvas)
    if eyebrow:
        s.text((M, M - 6), eyebrow.upper(), UI, 24, p.accent, anchor="lt")
    s.text((M, M + 34), title, HEAD, 74, p.ink, anchor="lt")
    s.text((M, M + 132), subtitle, UI_MED, 30, p.muted, anchor="lt")
    s.line([(M, M + 186), (M + 150, M + 186)], p.high, 5)
    s.line([(M, S - M - 56), (S - M, S - M - 56)], p.hair, 2)
    s.text((M, S - M - 20), footer or PRODUCT_TAGLINE, UI, 24, p.muted, anchor="lt")
    s.text((S - M, S - M - 20), SHOP_NAME, UI, 24, p.muted, anchor="rt")


def _stat_row(s, p, y, stats):
    n = len(stats)
    cw = (S - 2 * M) / n
    for i, (big, small) in enumerate(stats):
        cx = M + cw * i + cw / 2
        s.text((cx, y), big, HEAD, 62, p.accent, anchor="mt")
        s.text((cx, y + 86), small.upper(), UI, 22, p.muted, anchor="mt")
        if i:
            s.line([(M + cw * i, y + 6), (M + cw * i, y + 116)], p.hair, 2)


def _tile_grid(s, p, box, imgs, cols, labels=None, gap=26):
    x0, y0, x1, y1 = box
    rows = -(-len(imgs) // cols)
    cw = (x1 - x0 - gap * (cols - 1)) / cols
    ch = (y1 - y0 - gap * (rows - 1)) / rows
    lab_h = 40 if labels else 0
    for i, im in enumerate(imgs):
        c, r = i % cols, i // cols
        bx, by = x0 + c * (cw + gap), y0 + r * (ch + gap)
        iw, ih = cw, ch - lab_h
        sc = min(iw / im.width, ih / im.height)
        w2, h2 = int(im.width * sc), int(im.height * sc)
        px, py = bx + (cw - w2) / 2, by + (ih - h2) / 2
        s.rrect((px, py, px + w2, py + h2), 4, fill=p.surface, outline=p.hair, width=1.5)
        _paste(s, im.resize((w2, h2), Image.LANCZOS), (px, py))
        if labels:
            s.text((bx + cw / 2, by + ih + 12), labels[i].upper(), UI, 21, p.muted, anchor="mt")


# ------------------------------------------------------------------ mockups
def build(planner_dir, sticker_dir, cover_dir, out_dir, counts, log=print):
    os.makedirs(out_dir, exist_ok=True)
    theme = THEMES["slate"]
    p = Pal(theme)
    P = Pages(planner_dir)
    book = "Slate-Monday.pdf"
    made = []

    def emit(n, name, sheet):
        path = os.path.join(out_dir, f"{n:02d}-{name}.png")
        save(sheet.finish(trim=False), path, dpi=(72, 72))
        made.append(path)
        log(f"  {os.path.basename(path)}")

    # 01 hero — the Index page
    s = Sheet(S, S)
    _chrome(s, p, PRODUCT_NAME, PRODUCT_TAGLINE, eyebrow="Undated · Hyperlinked")
    img = P.get(book, "index", 1500)
    stats_y = S - M - 56 - 136
    fit_device(s, p, img, 380, stats_y - 30, label="INDEX — EVERY PAGE, ONE TAP AWAY")
    _stat_row(s, p, stats_y,
              [(str(counts["pages"]), "pages per book"), (str(counts["pdfs"]), "planner PDFs"),
               ("84", "bonus templates"), (f"{counts['stickers']:,}", "stickers")])
    emit(1, "hero-index", s)

    # 02 navigation
    s = Sheet(S, S)
    _chrome(s, p, "Two taps to anywhere", "Left tabs and a bottom month strip on every page",
            eyebrow="Navigation")
    shots = [P.get(book, a, 900) for a in ("index", "month:1", "week:1", "day:1")]
    _tile_grid(s, p, (M, 400, S - M, S - M - 120), shots, 2,
               ["Index", "Month", "Week", "Day"])
    emit(2, "navigation", s)

    # 03 monthly
    s = Sheet(S, S)
    _chrome(s, p, "Monthly planning", "Undated grid, focus, priorities and a linked day strip",
            eyebrow="The month")
    img = P.get(book, "month:1", 1500)
    stats_y = S - M - 56 - 136
    fit_device(s, p, img, 380, stats_y - 30, label="JANUARY — UNDATED, WITH A LINKED DAY STRIP")
    _stat_row(s, p, stats_y,
              [("12", "monthly planners"), ("12", "budgets"), ("12", "reviews"),
               ("12", "habit trackers")])
    emit(3, "monthly", s)

    # 04 weekly + daily
    s = Sheet(S, S)
    _chrome(s, p, "Weeks and days", "53 weeks, each with a plan, an hourly schedule and a review",
            eyebrow="The week")
    _tile_grid(s, p, (M, 400, S - M, S - M - 250),
               [P.get(book, a, 1000) for a in ("week:1", "wsched:1", "wreflect:1", "day:1")], 2,
               ["Weekly planner", "Hourly schedule", "Weekly review", "Daily page"])
    _stat_row(s, p, S - M - 210, [("53", "weekly planners"), ("53", "hourly schedules"),
                                  ("53", "weekly reviews"), ("366", "daily pages")])
    emit(4, "weeks-and-days", s)

    # 05 templates
    s = Sheet(S, S)
    _chrome(s, p, "84 bonus templates", "Life · Body · Mind · Work · Money", eyebrow="Templates")
    picks = [("tpl:sinking-funds", "Sinking Funds"), ("tpl:meal-planner", "Meal Planner"),
             ("tpl:priority-matrix", "Priority Matrix"), ("tpl:sleep-log", "Sleep Log"),
             ("tpl:project-planner", "Project Planner"), ("tpl:trip-planner", "Trip Planner"),
             ("tpl:habit-grid", "Habit Grid"), ("tpl:brain-dump", "Brain Dump"),
             ("tpl:net-worth", "Net Worth")]
    _tile_grid(s, p, (M, 400, S - M, S - M - 90),
               [P.get(book, a, 700) for a, _ in picks], 3, [n for _, n in picks])
    emit(5, "templates", s)

    # 06 note layouts
    s = Sheet(S, S)
    _chrome(s, p, "30 note layouts", "Lined, dot, grid, graph, Cornell, boxed, columns and more",
            eyebrow="Notes")
    picks = [("note:wide-lined", "Wide Lined"), ("note:dot-medium", "Dot Medium"),
             ("note:grid-medium", "Grid Medium"), ("note:cornell-lined", "Cornell"),
             ("note:box-6", "6-Box"), ("note:two-column", "Two Column"),
             ("note:timeline", "Timeline"), ("note:storyboard", "Storyboard"),
             ("note:checklist", "Checklist")]
    _tile_grid(s, p, (M, 400, S - M, S - M - 90),
               [P.get(book, a, 700) for a, _ in picks], 3, [n for _, n in picks])
    emit(6, "note-layouts", s)

    # 07 themes
    s = Sheet(S, S)
    _chrome(s, p, "Six themes", "Every theme ships Monday-start and Sunday-start, landscape and A5",
            eyebrow="Themes")
    imgs, labels = [], []
    for tk in THEME_ORDER:
        name = f"{THEMES[tk].name}-Monday.pdf"
        if os.path.exists(os.path.join(planner_dir, name)):
            imgs.append(P.get(name, "month:1", 900))
            labels.append(THEMES[tk].name)
    _tile_grid(s, p, (M, 400, S - M, S - M - 90), imgs, 3, labels)
    emit(7, "themes", s)

    # 08 stickers
    s = Sheet(S, S)
    _chrome(s, p, f"{counts['stickers']:,} digital stickers",
            "Pre-cropped transparent PNGs at 300 DPI, in all six themes", eyebrow="Stickers")
    names = sorted(n for n in os.listdir(sticker_dir) if n.startswith("sheet_slate_"))
    imgs = [Image.open(os.path.join(sticker_dir, n)).convert("RGBA") for n in names[:2]]
    _tile_grid(s, p, (M, 400, S - M, S - M - 200), imgs, 2,
               ["Sticker sheet 01", "Sticker sheet 02"])
    _stat_row(s, p, S - M - 168, [("12", "sticker sets"), (f"{counts['sheets']}", "sheets"),
                                  ("300", "dpi"), ("6", "themes")])
    emit(8, "stickers", s)

    # 09 covers
    s = Sheet(S, S)
    _chrome(s, p, f"{counts['covers']} covers", "Swap the look of your notebook whenever you like",
            eyebrow="Covers")
    picks = ["cover_slate_signature.png", "cover_fern_halftone.png", "cover_ink_ribbon.png",
             "cover_plum_waves.png", "cover_harbour_columns.png", "cover_graphite_nested.png"]
    imgs = [Image.open(os.path.join(cover_dir, n)).convert("RGBA") for n in picks
            if os.path.exists(os.path.join(cover_dir, n))]
    _tile_grid(s, p, (M, 400, S - M, S - M - 90), imgs, 2)
    emit(9, "covers", s)

    # 10 what's included
    s = Sheet(S, S)
    _chrome(s, p, "What's in the download", "One ZIP, everything below", eyebrow="Included")
    rows = [
        (f"{counts['pdfs']} planner PDFs", "6 themes × Monday/Sunday start × landscape and A5"),
        (f"{counts['pages']} pages per book", "year · quarter · month · week · day"),
        ("84 bonus templates", "Life 16 · Body 18 · Mind 14 · Work 18 · Money 18"),
        ("30 note layouts", "lined · dot · grid · graph · Cornell · boxed · columns"),
        ("12 custom sections", "name them yourself, 20 note pages behind each"),
        (f"{counts['stickers']:,} sticker PNGs", f"12 sets · 300 DPI · transparent · {counts['sheets']} sheets"),
        (f"{counts['covers']} cover images", "1024 × 768, generated from code geometry"),
        ("8-page guide", "import, navigation, stickers, covers, troubleshooting"),
    ]
    y = 420
    rh = (S - M - 140 - y) / len(rows)
    for i, (big, small) in enumerate(rows):
        ry = y + i * rh
        s.rrect((M, ry, S - M, ry + rh - 12), 5, fill=p.surface, outline=p.hair, width=1.5)
        s.text((M + 34, ry + rh / 2 - 6), big, UI, 34, p.ink, anchor="lm")
        s.text((S - M - 34, ry + rh / 2 - 6), small, UI_MED, 24, p.muted, anchor="rm")
    emit(10, "whats-included", s)
    return made

"""A one-page branded PDF the seller can upload to a size-capped marketplace.

Etsy allows five files of 20 MB each. The finished suite is far larger than that,
so the practical route is a small PDF carrying the real download link. This is
that PDF, with a placeholder link to replace before listing.
"""
import os

from reportlab.pdfgen import canvas as rl_canvas

from config.branding import (LICENCE_SUMMARY, PRODUCT_NAME, PRODUCT_TAGLINE,
                             SHOP_NAME, SUPPORT_EMAIL)
from config.layout import LANDSCAPE
from config.themes import THEMES
from config.typography import PS_NAMES, register_fonts
from core.canvas_utils import Ctx
from core.navigation import AnchorRegistry

DOWNLOAD_URL = "[DOWNLOAD LINK]"


def build(out_path, counts, theme_key="slate"):
    register_fonts()
    th, ps = THEMES[theme_key], LANDSCAPE
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    c = rl_canvas.Canvas(out_path, pagesize=(ps.width, ps.height), pageCompression=1,
                         invariant=1, initialFontName=PS_NAMES["ui"], initialFontSize=9)
    c.setTitle(f"{PRODUCT_NAME} — your download")
    c.setAuthor(SHOP_NAME)
    ctx = Ctx(c, th, ps, AnchorRegistry())
    ctx.begin_page()
    c.setFillColorRGB(*th.c_canvas)
    c.rect(0, 0, ps.width, ps.height, stroke=0, fill=1)

    ctx.box(0, ps.height - 118, ps.width, 118, th.c_accent, None)
    ctx.label(44, ps.height - 40, "THANK YOU — HERE IS YOUR DOWNLOAD", th.c_tint)
    ctx.text(44, ps.height - 92, PRODUCT_NAME, ps.t("display") * 0.8, "head", th.c_canvas,
             tracking=-0.01)

    y = ps.height - 158
    ctx.card(44, y - 128, ps.width - 88, 128, r=5)
    ctx.label(70, y - 34, "YOUR DOWNLOAD LINK", th.c_accent)
    ctx.text(70, y - 76, DOWNLOAD_URL, ps.t("h1"), "ui-semi", th.c_ink)
    ctx.rule(70, y - 88, 70 + 150, y - 88, ctx.use_highlight(), 2)
    ctx.text(70, y - 112, "Open the link on any device. Everything below is inside that one file.",
             ps.t("small"), "ui", th.c_muted)

    y -= 156
    col = (ps.width - 88 - 34) / 2.0
    rows = [
        (f"{counts['pdfs']} planner PDFs", "six themes, Monday and Sunday start, landscape and A5"),
        (f"{counts['pages']} pages in every book", "year, quarter, month, week, day"),
        ("84 bonus templates · 30 note layouts", "plus 12 custom sections you name yourself"),
        (f"{counts['stickers']:,} sticker PNGs", f"transparent, 300 DPI, plus {counts['sheets']} sheets"),
        (f"{counts['covers']} cover images", "swap the look whenever you like"),
        ("8-page start-here guide", "import, navigation, stickers, troubleshooting"),
    ]
    rh = 40
    for i, (big, small) in enumerate(rows):
        ry = y - (i + 1) * rh
        ctx.text(70, ry + 12, big, ps.t("body"), "ui-med", th.c_ink)
        ctx.text(70 + col, ry + 12, small, ps.t("small"), "ui", th.c_muted)
        ctx.rule(70, ry + 2, ps.width - 70, ry + 2)

    by = 108
    ctx.label(44, by + 44, "TERMS", th.c_accent)
    ctx.para(44, by + 26, LICENCE_SUMMARY, ps.width - 88, ps.t("small"), "ui", th.c_muted,
             leading=ps.t("small") * 1.5)
    ctx.rule(44, 56, ps.width - 44, 56)
    ctx.label(44, 36, f"{SHOP_NAME} · {SUPPORT_EMAIL}", th.c_muted)
    ctx.label(ps.width - 44, 36, PRODUCT_TAGLINE, th.c_muted, align="r")

    c.showPage()
    c.save()
    return out_path

"""The 8-page start-here guide, built with the same design system as the books."""
import os

from reportlab.pdfgen import canvas as rl_canvas

from config.branding import (APPS, EDITION, LICENCE_CLAUSES, LICENCE_SUMMARY,
                             PRODUCT_NAME, PRODUCT_TAGLINE, SHOP_NAME, SUPPORT_EMAIL)
from config.layout import LANDSCAPE
from config.themes import THEMES
from config.typography import PS_NAMES, register_fonts
from core.canvas_utils import Ctx
from core.navigation import AnchorRegistry

PAGES = [
    ("01", "What you just downloaded", [
        ("The books", "Twenty-four PDF planners: six themes, each in a Monday-start and a "
                      "Sunday-start build, each of those in landscape 4:3 for tablets and A5 "
                      "portrait. Pick one and ignore the rest — or use a different one each "
                      "quarter, they are all yours."),
        ("Inside every book", "731 hyperlinked pages. Year, quarter and month planning; 53 weeks "
                              "with a planner, an hourly schedule and a review each; 366 daily "
                              "pages; 84 bonus templates; 30 note layouts; 12 custom sections."),
        ("The extras", "1,290 pre-cropped transparent sticker PNGs and 24 sticker sheets. "
                       "54 cover images. This guide."),
        ("Undated on purpose", "Nothing is tied to a year. Months show weekday columns with empty "
                               "date boxes. Start in March, skip August, start again in January."),
    ]),
    ("02", "Getting it into GoodNotes and Notability", [
        ("GoodNotes", "Open GoodNotes → Library → the + button → Import → pick the PDF from Files. "
                      "Wait for the whole document to finish importing before you start tapping; "
                      "on a 731-page file that takes a few seconds. Links work as soon as it is in "
                      "your library."),
        ("GoodNotes tip", "Turn off 'Scroll Direction: Horizontal' if you prefer paging vertically. "
                          "Neither setting affects the links."),
        ("Notability", "Open Notability → the + in the Library → Import → Files → pick the PDF. "
                       "Notability imports it as a new note. Tap a link once with your finger or "
                       "pencil; if nothing happens, check you are not in a locked or read-only note."),
        ("Both apps", "Do not open the PDF from a preview window (Files' Quick Look, Mail, or a "
                      "browser tab). Preview windows flatten links. Import properly and they work."),
    ]),
    ("03", "Penly, Noteshelf and Xodo", [
        ("Penly (Android)", "Penly → Notebooks → + → Import PDF. Choose 'Keep original size'. "
                            "Links are live immediately. Penly handles the landscape 4:3 build "
                            "particularly well on 11-13 inch tablets."),
        ("Noteshelf", "Noteshelf → + → Import → Files. Import as a notebook rather than as an "
                      "annotation-only document, otherwise page duplication is disabled."),
        ("Xodo (Windows / Android)", "Xodo → Open → browse to the file. Xodo treats it as a normal "
                                     "PDF and follows the internal links straight away. On Windows, "
                                     "use pen or touch — a mouse click works too."),
        ("Anything else", "Any PDF reader that supports internal GoTo links will navigate the book. "
                          "You only need a handwriting app if you want to write on it."),
    ]),
    ("04", "How the navigation works", [
        ("Left edge", "Seven tabs run down the left edge: HOME, PLAN, LIFE, BODY, MIND, WORK, "
                      "MONEY. They are on every single page. The tab you are inside is filled with "
                      "the accent colour."),
        ("Bottom edge", "Fourteen cells run along the bottom: the twelve months, NOTES, and INDEX. "
                        "Also on every page. The month you are inside is filled."),
        ("The corner", "The small house in the bottom-left corner always returns to the Index."),
        ("Going deeper", "A month page links to its own weeks and to all thirty-one of its days. "
                         "A week links to its seven days, its hourly schedule and its review. "
                         "A day links back to its week and month. Nothing is more than two taps "
                         "from the Index."),
    ]),
    ("05", "Duplicating, deleting and reordering", [
        ("Duplicating a page", "GoodNotes: thumbnail view → tap the page → Duplicate. Notability: "
                               "page thumbnails → the page's more menu → Duplicate. Penly: long-press "
                               "the page in the page list → Duplicate. This is how you get a "
                               "second Meal Planner, a tenth Meeting Notes, a whole section of "
                               "Cornell pages."),
        ("What happens to links", "A duplicated page keeps its outgoing links (the tabs still "
                                  "work). Links pointing at the original still point at the "
                                  "original. That is normal PDF behaviour in every app."),
        ("Deleting pages", "Delete anything you will not use — the 366 daily pages if you plan by "
                           "week, or the templates you have no interest in. The tabs keep working. "
                           "Deleting reduces the file size and makes thumbnail scrolling faster."),
        ("Reordering", "Drag pages in thumbnail view. Worth doing if you want your most-used "
                       "templates near the front."),
    ]),
    ("06", "Using the stickers", [
        ("What is in the folder", "1,290 PNG files, each already cropped to its artwork with a "
                                  "transparent background at 300 DPI. File names read "
                                  "sticker_{set}_{name}_{theme}.png, so sorting by name groups "
                                  "them by set."),
        ("Importing single stickers", "GoodNotes: Elements panel → + → create a collection → drag "
                                      "in the PNGs. Notability: Stickers → Import. Penly: the "
                                      "sticker drawer → Import images. Once imported they are "
                                      "reusable forever."),
        ("Using the sheets", "The 24 sheet PNGs put roughly fifty stickers on one 2400x3200 image. "
                             "Drop a sheet onto a page, then use the lasso tool to pull individual "
                             "stickers off it. Handy in apps without a sticker library."),
        ("Matching your theme", "Every sticker exists in all six themes. The theme name is the last "
                                "part of the filename, so you can import only the set that matches "
                                "the book you are using."),
    ]),
    ("07", "Covers, and when something looks wrong", [
        ("Swapping a cover", "The covers folder holds 54 images at 1024x768. To use one, import it "
                             "as an image onto page one, or set it as the notebook cover in your "
                             "app's cover picker. Nothing else in the book changes."),
        ("A link does nothing", "You are in a preview window, not the app. Import the file properly. "
                                "This is the cause about nine times out of ten."),
        ("The page looks blurry", "Your app is still rendering. Give it a moment. Every page in "
                                  "these books is vector, so it stays sharp at any zoom."),
        ("Writing feels offset", "Check your app's palm rejection and pencil calibration. Nothing "
                                 "in the PDF can cause this."),
        ("Something is genuinely broken", f"Email {SUPPORT_EMAIL} with the file name and a "
                                          "screenshot. A fixed file is faster than a refund for "
                                          "both of us."),
    ]),
    ("08", "Licence and credits", None),
]


def build(out_path, theme_key="slate"):
    register_fonts()
    th = THEMES[theme_key]
    ps = LANDSCAPE
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    c = rl_canvas.Canvas(out_path, pagesize=(ps.width, ps.height), pageCompression=1,
                     invariant=1, initialFontName=PS_NAMES["ui"], initialFontSize=9)
    c.setTitle(f"{PRODUCT_NAME} — Start here")
    c.setAuthor(SHOP_NAME)
    ctx = Ctx(c, th, ps, AnchorRegistry())

    for num, title, sections in PAGES:
        ctx.begin_page()
        c.setFillColorRGB(*th.c_canvas)
        c.rect(0, 0, ps.width, ps.height, stroke=0, fill=1)
        _page(ctx, num, title, sections)
        c.showPage()
    c.save()
    return len(PAGES)


def _page(ctx, num, title, sections):
    ps, th = ctx.ps, ctx.th
    ctx.box(0, ps.height - 92, ps.width, 92, th.c_accent, None)
    ctx.label(44, ps.height - 34, f"{PRODUCT_NAME} · START HERE", th.c_tint)
    ctx.text(44, ps.height - 72, title, ps.t("h1"), "head", th.c_canvas, tracking=-0.005)
    ctx.text(ps.width - 44, ps.height - 72, num, ps.t("h1"), "head", th.c_tint, align="r")

    y = ps.height - 92 - 34
    if sections is None:
        _licence_page(ctx, y)
        return
    col_w = (ps.width - 88 - 34) / 2.0
    pad = 18
    lead = ps.t("body") * 1.62
    cy = [y, y]
    for i, (head, body) in enumerate(sections):
        col = i % 2
        cx = 44 + col * (col_w + 34)
        lines = ctx.wrap(body, "ui", ps.t("body"), col_w - 2 * pad)
        card_h = pad + ps.t("label") + 16 + len(lines) * lead + pad - 6
        top = cy[col]
        ctx.card(cx, top - card_h, col_w, card_h, r=5)
        ctx.label(cx + pad, top - pad - ps.t("label"), head, th.c_accent)
        ty = top - pad - ps.t("label") - 16
        for ln in lines:
            ctx.text(cx + pad, ty - ps.t("body"), ln, ps.t("body"), "ui", th.c_ink)
            ty -= lead
        cy[col] = top - card_h - 20
    _ornament(ctx, min(cy) - 10)
    _footer(ctx)


def _ornament(ctx, top):
    """Fills the tail of the page with the same geometry the covers use."""
    ps, th = ctx.ps, ctx.th
    bottom = 70
    if top - bottom < 40:
        return
    h = top - bottom
    cy = bottom + h / 2.0
    with ctx.clip(0, bottom, ps.width, h):
        c = ctx.c
        c.saveState()
        c.setStrokeColorRGB(*th.c_tint)
        c.setLineWidth(0.8)
        for i in range(16):
            r = 10 + i * (h / 11.0)
            pth = c.beginPath()
            pth.arc(ps.width - 150 - r, cy - r, ps.width - 150 + r, cy + r, 0, 360)
            c.drawPath(pth, stroke=1, fill=0)
        c.restoreState()
        for i in range(9):
            x = 44 + i * 11
            ctx.rule(x, bottom, x, bottom + h, th.c_tint, 0.6)


def _licence_page(ctx, y):
    ps, th = ctx.ps, ctx.th
    col_w = (ps.width - 88 - 40) / 2.0
    cy = ctx.para(44, y - ps.t("body"), LICENCE_SUMMARY, col_w, ps.t("body"), "ui", th.c_ink,
                  leading=ps.t("body") * 1.6) - 18
    for head, body in LICENCE_CLAUSES:
        ctx.label(44, cy - ps.t("label"), head, th.c_accent)
        cy -= ps.t("label") + 10
        cy = ctx.para(44, cy - ps.t("small"), body, col_w, ps.t("small"), "ui", th.c_muted,
                      leading=ps.t("small") * 1.55) - 14

    rx = 44 + col_w + 40
    ry = y
    for head, lines in [
        ("TYPEFACES", ["Fraunces — SIL Open Font Licence 1.1",
                       "Inter — SIL Open Font Licence 1.1",
                       "Both embedded and subset into every book."]),
        ("ARTWORK", ["Every cover, ornament, icon and sticker is generated",
                     "from geometric primitives by the build itself.",
                     "No third-party artwork is included anywhere."]),
        ("BUILT FOR", APPS),
        ("SUPPORT", [SHOP_NAME, SUPPORT_EMAIL,
                     "Include the file name and a screenshot and you will",
                     "get a straight answer."]),
    ]:
        ctx.label(rx, ry - ps.t("label"), head, th.c_accent)
        ry -= ps.t("label") + 12
        for ln in lines:
            ctx.text(rx, ry - ps.t("small"), ln, ps.t("small"), "ui", th.c_muted)
            ry -= ps.t("small") * 1.75
        ry -= 16
    _ornament(ctx, min(cy, ry) - 10)
    _footer(ctx)


def _footer(ctx):
    ps, th = ctx.ps, ctx.th
    ctx.rule(44, 52, ps.width - 44, 52)
    ctx.label(44, 34, f"{SHOP_NAME} · {EDITION}", th.c_muted)
    ctx.label(ps.width - 44, 34, PRODUCT_TAGLINE, th.c_muted, align="r")

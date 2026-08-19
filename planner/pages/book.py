"""Manifest construction and the PDF build loop."""
import os

from reportlab.pdfgen import canvas as rl_canvas

from config.branding import EDITION, PRODUCT_NAME, SHOP_NAME
from config.layout import FORMATS
from config.themes import THEMES
from config.typography import PS_NAMES, register_fonts
from core.calendar_engine import Calendar, MONTHS, TOTAL_DAYS, TOTAL_WEEKS
from core.canvas_utils import Ctx
from core.navigation import AnchorRegistry, draw_chrome
from pages.note_specs import CUSTOM_SECTIONS, NOTES
from pages.renderers import RENDERERS
from pages.template_specs import TEMPLATES

CATEGORIES = ["life", "body", "mind", "work", "money"]
TAB_FOR_CAT = {"life": "LIFE", "body": "BODY", "mind": "MIND", "work": "WORK", "money": "MONEY"}


def build_manifest():
    """Ordered page list. Anchors are resolved from this, never hard-coded."""
    M = []

    def add(anchor, kind, tab=None, month=None, bottom=None, **kw):
        M.append(dict(anchor=anchor, kind=kind, tab=tab, month=month, bottom=bottom, **kw))

    add("cover", "cover", tab=None)
    add("index", "index", tab="HOME", bottom="INDEX")
    add("howto", "howto", tab="HOME")

    add("div:plan", "divider", tab="PLAN", cat="plan")
    for a, k in [("year:overview", "year_overview"), ("year:goals", "year_goals"),
                 ("year:glance", "year_glance"), ("year:reflection", "year_reflection"),
                 ("year:keydates", "year_keydates"), ("year:highlights", "year_highlights")]:
        add(a, k, tab="PLAN")
    for q in range(1, 5):
        add(f"q:{q}", "quarter", tab="PLAN", q=q)

    for m in range(1, 13):
        add(f"month:{m}", "month_planner", tab="PLAN", month=m, m=m)
        add(f"mglance:{m}", "month_glance", tab="PLAN", month=m, m=m)
        add(f"mbudget:{m}", "month_budget", tab="PLAN", month=m, m=m)
        add(f"mreview:{m}", "month_review", tab="PLAN", month=m, m=m)
        add(f"mhabit:{m}", "month_habit", tab="PLAN", month=m, m=m)

    for w in range(1, TOTAL_WEEKS + 1):
        mo = Calendar.week_to_month(w)
        add(f"week:{w}", "week_planner", tab="PLAN", month=mo, w=w)
        add(f"wsched:{w}", "week_schedule", tab="PLAN", month=mo, w=w)
        add(f"wreflect:{w}", "week_reflect", tab="PLAN", month=mo, w=w)

    for d in range(1, TOTAL_DAYS + 1):
        mo, _ = Calendar.day_to_month(d)
        add(f"day:{d}", "daily", tab="PLAN", month=mo, day=d)

    for cat in CATEGORIES:
        add(f"div:{cat}", "divider", tab=TAB_FOR_CAT[cat], cat=cat)
        for t in [x for x in TEMPLATES if x["cat"] == cat]:
            add(f"tpl:{t['slug']}", "template", tab=TAB_FOR_CAT[cat], tpl=t)

    for n in NOTES:
        add(f"note:{n[0]}", "note", tab="HOME", bottom="NOTES", note=n)

    for i in range(1, len(CUSTOM_SECTIONS) + 1):
        add(f"custom:{i}", "custom", tab="HOME", bottom="NOTES", i=i)

    add("credits", "credits", tab="HOME")
    return M


BLOCK_SPEC = {
    "cover": 1, "index": 1, "howto": 1, "divider": 6,
    "year": 6, "quarter": 4,
    "month_planner": 12, "month_glance": 12, "month_budget": 12,
    "month_review": 12, "month_habit": 12,
    "week_planner": 53, "week_schedule": 53, "week_reflect": 53,
    "daily": 366, "template": 84, "note": 30, "custom": 12, "credits": 1,
}


def manifest_block_counts(manifest):
    counts = {}
    for it in manifest:
        k = it["kind"]
        k = "year" if k.startswith("year_") else k
        counts[k] = counts.get(k, 0) + 1
    return counts


def build_book(theme_key, week_start, fmt, out_path, outline=True):
    register_fonts()
    theme = THEMES[theme_key]
    ps = FORMATS[fmt]
    cal = Calendar(week_start)
    manifest = build_manifest()

    reg = AnchorRegistry()
    for it in manifest:
        reg.declare(it["anchor"])

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    c = rl_canvas.Canvas(out_path, pagesize=(ps.width, ps.height), pageCompression=1,
                     invariant=1, initialFontName=PS_NAMES["ui"], initialFontSize=9)
    c.setTitle(f"{PRODUCT_NAME} — {theme.name} — {week_start.capitalize()} start"
               + (" — A5" if fmt == "a5" else ""))
    c.setAuthor(SHOP_NAME)
    c.setSubject("Undated hyperlinked digital planner for tablet handwriting apps")
    c.setKeywords("digital planner, undated, hyperlinked, GoodNotes, Notability, "
                  "Penly, Noteshelf, Xodo, tablet")
    c.setCreator(f"{PRODUCT_NAME} build ({EDITION})")

    ctx = Ctx(c, theme, ps, reg)
    ctx.cal = cal
    ctx.week_start = week_start
    ctx.page_total = len(manifest)

    outline_keys = set()
    if outline:
        outline_keys = {"index", "howto", "div:plan", "year:overview", "q:1",
                        "month:1", "week:1", "day:1", "div:life", "div:body",
                        "div:mind", "div:work", "div:money",
                        f"note:{NOTES[0][0]}", "custom:1", "credits"}

    for it in manifest:
        ctx.begin_page()
        reg.enter(it["anchor"])
        c.bookmarkPage(it["anchor"], fit="XYZ", top=ps.height, left=0, zoom=0)
        # canvas ground
        c.setFillColorRGB(*theme.c_canvas)
        c.rect(0, 0, ps.width, ps.height, stroke=0, fill=1)
        RENDERERS[it["kind"]](ctx, it)
        draw_chrome(ctx, active_tab=it.get("tab"), active_month=it.get("month"),
                    active_bottom=it.get("bottom"))
        if ctx.highlight_count > 1:
            raise AssertionError(f"{it['anchor']}: highlight used {ctx.highlight_count} times")
        if it["anchor"] in outline_keys:
            c.addOutlineEntry(_outline_title(it), it["anchor"], level=0)
        c.showPage()

    c.save()
    return reg, manifest


def _outline_title(it):
    a = it["anchor"]
    names = {"index": "Index", "howto": "How to use", "div:plan": "Plan",
             "year:overview": "The year", "q:1": "Quarters", "month:1": "Months",
             "week:1": "Weeks", "day:1": "Days", "div:life": "Life", "div:body": "Body",
             "div:mind": "Mind", "div:work": "Work", "div:money": "Money",
             "custom:1": "Custom sections", "credits": "Licence & credits"}
    if a.startswith("note:"):
        return "Note layouts"
    return names.get(a, a)

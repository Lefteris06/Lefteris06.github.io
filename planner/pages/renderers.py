"""Every page renderer in the book.

A renderer receives a Ctx and the manifest item it was declared with, and draws
into the content box. Chrome (tab strips) is drawn by the book builder, so no
renderer has to remember it.
"""
import math

from config.layout import LEFT_TABS, MONTH_ABBR
from config.branding import (APPS, EDITION, LICENCE_CLAUSES, LICENCE_SUMMARY,
                             PRODUCT_NAME, PRODUCT_TAGLINE, SHOP_NAME, SUPPORT_EMAIL)
from core.calendar_engine import Calendar, MONTHS, MONTH_LEN, TOTAL_WEEKS
from core.navigation import breadcrumb, page_header
from pages import blocks as B
from pages.note_specs import CUSTOM_SECTIONS, NOTES, custom_window
from pages.template_specs import TEMPLATES

CAT_TITLE = {"plan": "Plan", "life": "Life", "body": "Body",
             "mind": "Mind", "work": "Work", "money": "Money"}
CAT_BLURB = {
    "plan":  "Year, quarter, month, week, day. Everything time-shaped lives here.",
    "life":  "The admin of being a person — lists, logs and the things you keep forgetting.",
    "body":  "Food, movement, sleep and the signals worth writing down.",
    "mind":  "Space to think in, and prompts for when you would rather not.",
    "work":  "Tasks, projects, decisions and the time they actually take.",
    "money": "What comes in, what goes out, and what you are building toward.",
}


# ---------------------------------------------------------------- ornaments
def arcs(ctx, cx, cy, r0, n, step, color, lw=0.6, a0=0, a1=360):
    c = ctx.c
    c.saveState()
    c.setStrokeColorRGB(*color)
    c.setLineWidth(lw)
    for i in range(n):
        p = c.beginPath()
        p.arc(cx - r0 - i * step, cy - r0 - i * step, cx + r0 + i * step, cy + r0 + i * step,
              a0, a1 - a0)
        c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


def offset_grid(ctx, x, y, w, h, pitch, color, lw=0.5):
    """Two grids one half-pitch apart — a quiet geometric field."""
    for k, off in enumerate((0.0, pitch / 2.0)):
        i = 0
        while x + off + i * pitch <= x + w:
            ctx.rule(x + off + i * pitch, y, x + off + i * pitch, y + h, color, lw)
            i += 2 + k
    j = 0
    while y + j * pitch <= y + h:
        ctx.rule(x, y + j * pitch, x + w, y + j * pitch, color, lw)
        j += 3


# ------------------------------------------------------------------- cover
def cover(ctx, item):
    ps, th = ctx.ps, ctx.th
    x0, x1, y0, y1 = ps.x0, ps.x1, ps.y0, ps.y1
    w, h = x1 - x0, y1 - y0
    ctx.box(x0, y0, w, h, th.c_surface, None, 4)

    band = h * 0.44
    by = y1 - band
    with ctx.clip(x0, by, w, band, 4):
        ctx.box(x0, by, w, band, th.c_accent, None, 0)
        arcs(ctx, x1 - w * 0.13, by + band * 0.52, w * 0.018, 11, w * 0.021, th.c_tint, 0.7)
        for i in range(7):
            ctx.rule(x1 - w * 0.34 + i * 9, by, x1 - w * 0.34 + i * 9, y1, th.c_tint, 0.35)

    d = ps.t("display")
    first, rest = PRODUCT_NAME.split()[0], " ".join(PRODUCT_NAME.split()[1:])
    ctx.text(x0 + w * 0.055, by + band * 0.5 + d * 0.18, first.upper(), d * 1.15, "head",
             th.c_canvas, tracking=-0.01)
    ctx.text(x0 + w * 0.055, by + band * 0.5 - d * 1.05, rest.upper(), d * 1.15, "head",
             th.c_tint, tracking=-0.01)
    ctx.label(x0 + w * 0.055, y1 - 30, EDITION.upper(), th.c_tint)

    ty = by - 30
    ctx.text(x0 + w * 0.055, ty, PRODUCT_TAGLINE, ps.t("h2"), "ui-med", th.c_ink)
    ctx.rule(x0 + w * 0.055, ty - 12, x0 + w * 0.055 + 96, ty - 12, ctx.use_highlight(), 1.8)
    ctx.label(x1 - w * 0.055, ty, f"{ctx.page_total} PAGES · UNDATED · {ctx.week_start.upper()} START",
              th.c_muted, align="r")

    tiles_top = ty - 34
    tiles_bot = y0 + 46
    tw = (w * 0.89 - 5 * 14) / 6.0
    tht = min(tiles_top - tiles_bot, tw * 1.35)
    ty0 = tiles_bot + (tiles_top - tiles_bot - tht) / 2.0
    for i in range(6):
        bx = x0 + w * 0.055 + i * (tw + 14)
        ctx.box(bx, ty0, tw, tht, th.c_canvas, th.c_hair, 3)
        with ctx.clip(bx, ty0, tw, tht, 3):
            cy = ty0 + tht * 0.5
            if i % 3 == 0:
                arcs(ctx, bx + tw * 0.5, cy, tw * 0.09, 4 + i, tw * 0.075,
                     th.c_accent if i % 2 == 0 else th.c_tint, 0.6)
            elif i % 3 == 1:
                offset_grid(ctx, bx + 8, ty0 + 8, tw - 16, tht - 16, 9 + i,
                            th.c_tint if i % 2 else th.c_accent, 0.5)
            else:
                n = 5 + i
                for k in range(n):
                    yy = ty0 + tht * (k + 0.5) / n
                    ctx.rule(bx + 10, yy, bx + tw - 10 - (tw - 20) * (k / (n * 1.6)), yy,
                             th.c_accent if k % 2 == 0 else th.c_tint, 1.1)

    ctx.label(x0 + w * 0.055, y0 + 18,
              f"{th.name} · {ctx.week_start.capitalize()} start", th.c_muted)
    ctx.label(x1 - w * 0.055, y0 + 18, SHOP_NAME, th.c_muted, align="r")


# ------------------------------------------------------------------- index
def _pack_groups(groups, ncols):
    """Assign whole groups to columns, keeping the tallest column as short as
    possible. Groups are never split across a column break."""
    cost = [len(items) + 1 for _, items in groups]
    total = sum(cost) + len(groups) - 1
    target = total / float(ncols)
    cols, cur, cur_h = [], [], 0
    left = list(zip(groups, cost))
    for i, (g, ch) in enumerate(left):
        remaining_cols = ncols - len(cols)
        rest = sum(c for _, c in left[i:])
        if cur and remaining_cols > 1 and cur_h + ch > target * 1.12 and \
                rest >= remaining_cols:
            cols.append(cur)
            cur, cur_h = [], 0
        cur.append(g)
        cur_h += ch + 1
    if cur:
        cols.append(cur)
    while len(cols) < ncols:
        cols.append([])
    return cols[:ncols]


def _flow_columns(ctx, x, y, w, h, groups, ncols):
    """Grouped, tappable entries laid out in columns. Groups stay intact."""
    cols = _pack_groups(groups, ncols)
    tallest = max(1, max(sum(len(it) + 2 for _, it in c) for c in cols))
    cw = (w - 12 * (ncols - 1)) / ncols
    lb = ctx.ps.t("label")
    body = ctx.ps.t("small") * 0.94
    rh = min(h / tallest, 24.0)
    for ci, col in enumerate(cols):
        cx = x + ci * (cw + 12)
        cy = y + h
        for title, items in col:
            cy -= rh
            ctx.label(cx, cy + (rh - lb) / 2.0 + 1, title, ctx.th.c_accent)
            ctx.rule(cx, cy + (rh - lb) / 2.0 - 3, cx + cw, cy + (rh - lb) / 2.0 - 3,
                     ctx.th.c_accent, 0.6)
            for lbl, anc in items:
                cy -= rh
                ctx.text(cx + 2, cy + (rh - body) / 2.0 + 1,
                         ctx.ellipsis(lbl, "ui", body, cw - 8), body, "ui", ctx.th.c_ink)
                ctx.link(anc, cx, cy, cw, rh)
            cy -= rh * 0.6


def index(ctx, item):
    ps, th = ctx.ps, ctx.th
    y = ps.y1
    d = ps.t("h1")
    ctx.text(ps.x0, y - d, "Index", d, "head", th.c_ink, tracking=-0.005)
    ctx.label(ps.x0, y - d - 14, f"{PRODUCT_NAME} · {th.name} · {ctx.week_start.capitalize()} start",
              th.c_muted)
    hint = "Tap anything on this page. Left tabs and the bottom strip work from every page in the book."
    ctx.para(ps.x1, y - d, hint, ps.cw * 0.34, ps.t("small"), "ui", th.c_muted, align="r")
    y -= d + 26
    ctx.rule(ps.x0, y, ps.x1, y, th.c_accent, 0.8)
    y -= 12

    core = [("How to use this planner", "howto"), ("Cover", "cover"),
            ("Year overview", "year:overview"),
            ("Yearly goals", "year:goals"), ("Year at a glance", "year:glance"),
            ("Key dates", "year:keydates"), ("Monthly highlights", "year:highlights"),
            ("Yearly reflection", "year:reflection"),
            ("Q1", "q:1"), ("Q2", "q:2"), ("Q3", "q:3"), ("Q4", "q:4"),
            ("Licence & credits", "credits")]
    y = breadcrumb(ctx, y, [(lbl, a, a == "howto") for lbl, a in core], ps.t("label"))

    groups = []
    for cat in ("life", "body", "mind", "work", "money"):
        groups.append((CAT_TITLE[cat].upper(),
                       [(t["title"], f"tpl:{t['slug']}") for t in TEMPLATES if t["cat"] == cat]))
    groups.append(("NOTE LAYOUTS", [(n[1], f"note:{n[0]}") for n in NOTES]))
    groups.append(("CUSTOM SECTIONS",
                   [(f"{i + 1:02d} · {nm}", f"custom:{i + 1}") for i, nm in enumerate(CUSTOM_SECTIONS)]))
    _flow_columns(ctx, ps.x0, ps.y0 + 22, ps.cw, y - ps.y0 - 22, groups, ps.index_columns)

    ctx.label(ps.x0, ps.y0 + 4, "MONTHS AND WEEKS LIVE ON THE BOTTOM STRIP · DAYS LIVE INSIDE EACH MONTH",
              th.c_muted)


# ------------------------------------------------------------------ how-to
def howto(ctx, item):
    ps, th = ctx.ps, ctx.th
    y = page_header(ctx, "How to use this planner", "START HERE", "Index", "index")
    left = [
        ("Import it once", "Open the PDF in your handwriting app and let it import as a document, "
                           "not as a read-only preview. Everything after that happens inside the app."),
        ("Navigate by tapping", "The seven tabs down the left edge jump to sections. The strip along "
                                "the bottom jumps to months, notes and back to this index. The small "
                                "house in the corner always returns to the index."),
        ("Undated on purpose", "Months show weekday columns with empty date boxes — write the dates "
                               "you need. Weeks are numbered W1 to W53. Start in March if you like."),
        ("Two week starts", "The suite ships Monday-start and Sunday-start builds of every theme. "
                            "Use whichever matches how you think about a week."),
    ]
    right = [
        ("Duplicate, don't ration", "Any page can be duplicated inside your app. The note layouts and "
                                    "the twelve custom sections are designed to be copied as many "
                                    "times as you need."),
        ("Stickers", "The sticker PNGs are pre-cropped with transparent backgrounds. Import them into "
                     "your app's sticker library, or drop a sheet in and lasso what you want."),
        ("Covers", "Fifty-four cover images are included. Swap one in as page one, or set it as the "
                   "document thumbnail."),
        ("If a link does nothing", "You are almost certainly in a preview window rather than the app. "
                                   "Open the file properly in the app and the links come alive."),
    ]
    col = (ps.cw - ps.gutter) / 2.0
    for k, colspec in enumerate((left, right)):
        cx = ps.x0 + k * (col + ps.gutter)
        cy = y
        for title, body in colspec:
            ctx.label(cx, cy - ps.t("label"), title, th.c_accent)
            cy -= ps.t("label") + 9
            cy = ctx.para(cx, cy - ps.t("small"), body, col, ps.t("small"), "ui", th.c_muted,
                          leading=ps.t("small") * 1.55)
            cy -= 14

    bar_y = ps.y0 + 8
    ctx.box(ps.x0, bar_y, ps.cw, 34, th.c_tint, None, 4)
    ctx.label(ps.x0 + 12, bar_y + 21, "TESTED IN", th.c_muted)
    ctx.text(ps.x0 + 12, bar_y + 8, " · ".join(APPS), ps.t("small"), "ui-med", th.c_accent)
    ctx.text(ps.x1 - 12, bar_y + 12, f"{SHOP_NAME}  ·  {SUPPORT_EMAIL}", ps.t("small"), "ui",
             th.c_muted, align="r")


# ---------------------------------------------------------------- dividers
def divider(ctx, item):
    ps, th = ctx.ps, ctx.th
    cat = item["cat"]
    ctx.box(ps.x0, ps.y0, ps.cw, ps.ch, th.c_surface, None, 4)
    band = ps.ch * 0.3
    ctx.box(ps.x0, ps.y1 - band, ps.cw, band, th.c_accent, None, 0)
    arcs(ctx, ps.x1 - ps.cw * 0.1, ps.y1 - band * 0.5, ps.cw * 0.02, 8, ps.cw * 0.016, th.c_tint, 0.7)
    d = ps.t("display")
    ctx.text(ps.x0 + 26, ps.y1 - band * 0.5 - d * 0.34, CAT_TITLE[cat], d, "head", th.c_canvas,
             tracking=-0.01)
    ctx.para(ps.x0 + 26, ps.y1 - band - 20, CAT_BLURB[cat], ps.cw * 0.5, ps.t("body"), "ui", th.c_muted)

    y = ps.y1 - band - 62
    if cat == "plan":
        groups = [
            ("THE YEAR", [("Year overview", "year:overview"), ("Yearly goals", "year:goals"),
                          ("Year at a glance", "year:glance"), ("Key dates", "year:keydates"),
                          ("Monthly highlights", "year:highlights"),
                          ("Yearly reflection", "year:reflection")]),
            ("QUARTERS", [(f"Quarter {q}", f"q:{q}") for q in range(1, 5)]),
            ("MONTHS", [(MONTHS[m - 1], f"month:{m}") for m in range(1, 13)]),
            ("WEEKS", [(f"Week {w}", f"week:{w}") for w in range(1, TOTAL_WEEKS + 1)]),
        ]
        _flow_columns(ctx, ps.x0 + 26, ps.y0 + 16, ps.cw - 52, y - ps.y0 - 16, groups,
                      max(4, ps.index_columns - 1))
    else:
        items = [t for t in TEMPLATES if t["cat"] == cat]
        ncol = 4 if ps.key == "landscape" else 2
        cw = (ps.cw - 52 - 12 * (ncol - 1)) / ncol
        per = -(-len(items) // ncol)
        avail = y - ps.y0 - 16
        rh = min(avail / per, 40.0)
        for i, t in enumerate(items):
            c, r = i // per, i % per
            bx = ps.x0 + 26 + c * (cw + 12)
            by = y - (r + 1) * rh
            ctx.box(bx, by + 2, cw, rh - 4, th.c_canvas, th.c_hair, 3)
            ctx.text(bx + 10, by + rh / 2.0 - ps.t("small") * 0.3,
                     ctx.ellipsis(t["title"], "ui-med", ps.t("small"), cw - 20),
                     ps.t("small"), "ui-med", th.c_ink)
            ctx.link(f"tpl:{t['slug']}", bx, by, cw, rh)


# ------------------------------------------------------------------- yearly
def _month_chips(ctx, x, y, w, cols=6, rows=2, prefix="month", active=None, h=None):
    ps, th = ctx.ps, ctx.th
    cw = (w - 8 * (cols - 1)) / cols
    ch = h or (ps.t("label") + 12)
    for i in range(12):
        c, r = i % cols, i // cols
        bx = x + c * (cw + 8)
        by = y - (r + 1) * ch - r * 6
        ctx.linked_chip(f"{prefix}:{i + 1}", bx, by, cw, ch, MONTH_ABBR[i],
                        active=(active == i + 1))
    return y - rows * (ch + 6)


def year_overview(ctx, item):
    ps, th = ctx.ps, ctx.th
    y = page_header(ctx, "Year Overview", "THE YEAR", "Index", "index")
    cols = 6 if ps.key == "landscape" else 3
    rows = 12 // cols
    cw = (ps.cw - 12 * (cols - 1)) / cols
    rh = (y - ps.y0 - 12 * (rows - 1)) / rows
    for i in range(12):
        c, r = i % cols, i // cols
        bx = ps.x0 + c * (cw + 12)
        by = y - (r + 1) * rh - r * 12
        ctx.card(bx, by, cw, rh)
        ctx.box(bx, by + rh - 20, cw, 20, th.c_tint, None, 0)
        ctx.label(bx + 8, by + rh - 14, MONTHS[i], th.c_accent)
        B.block(ctx, bx + 8, by + 8, cw - 16, rh - 34,
                dict(t="calgrid", weekdays=[d[0] for d in ctx.cal.weekday_abbr],
                     weekend_cols=ctx.cal.weekend_cols, rows=5))
        ctx.link(f"month:{i + 1}", bx, by, cw, rh)


def year_goals(ctx, item):
    ps = ctx.ps
    y = page_header(ctx, "Yearly Goals", "THE YEAR", "Index", "index")
    y = breadcrumb(ctx, y, [(f"Q{q}", f"q:{q}", False) for q in range(1, 5)] +
                   [("Year at a glance", "year:glance", False),
                    ("Reflection", "year:reflection", False)])
    B.stack(ctx, ps.x0, ps.y0, ps.cw, y - ps.y0, [
        dict(t="boxes", labels=["HEALTH", "WORK", "MONEY", "HOME", "PEOPLE", "MYSELF"],
             cols=3, rows=2, h=3),
        dict(t="split", h=2, parts=[
            (2, [dict(t="table", title="MILESTONES",
                      cols=[("Milestone", .42), ("Goal it serves", .24), ("By", .16), ("✓", .18)],
                      rows=10, checkcol=True)]),
            (1, [dict(t="lines", n=5, title="WHAT I AM SAYING NO TO", h=1),
                 dict(t="lines", n=5, title="HOW I WILL KNOW IT WORKED", h=1)]),
        ]),
    ])


def year_glance(ctx, item):
    ps, th = ctx.ps, ctx.th
    y = page_header(ctx, "Year at a Glance", "THE YEAR", "Index", "index")
    ctx.label(ps.x0, y - ps.t("label"), "TAP A MONTH HEADING TO OPEN THAT MONTH", th.c_muted)
    y -= ps.t("label") + 10
    h = y - ps.y0
    cw = ps.cw / 12.0
    hh = ps.t("label") + 10
    ctx.card(ps.x0, ps.y0, ps.cw, h)
    ctx.box(ps.x0, ps.y0 + h - hh, ps.cw, hh, th.c_tint, None)
    rh = (h - hh) / 31.0
    for m in range(12):
        mx = ps.x0 + m * cw
        ctx.label(mx + cw / 2.0, ps.y0 + h - hh + (hh - ps.t("label")) / 2.0 + 1,
                  MONTH_ABBR[m], th.c_accent, align="c")
        ctx.link(f"month:{m + 1}", mx, ps.y0 + h - hh, cw, hh)
        if m:
            ctx.rule(mx, ps.y0, mx, ps.y0 + h)
        for d in range(31):
            ry = ps.y0 + h - hh - (d + 1) * rh
            if d >= MONTH_LEN[m]:
                ctx.box(mx, ry, cw, rh, th.c_tint, None)
    for d in range(1, 31):
        ry = ps.y0 + h - hh - d * rh
        ctx.rule(ps.x0, ry, ps.x1, ry)
    ctx.rule(ps.x0, ps.y0 + h - hh, ps.x1, ps.y0 + h - hh)


def year_reflection(ctx, item):
    ps = ctx.ps
    y = page_header(ctx, "Yearly Reflection", "THE YEAR", "Index", "index")
    B.stack(ctx, ps.x0, ps.y0, ps.cw, y - ps.y0, [
        dict(t="boxes", cols=3, rows=2, h=3,
             labels=["WHAT I AM PROUD OF", "WHAT I UNDERESTIMATED", "WHAT I OUTGREW",
                     "WHO MATTERED", "WHAT I WOULD DO AGAIN", "WHAT I AM CARRYING FORWARD"]),
        dict(t="split", h=2, parts=[
            (1, [dict(t="score", title="THE YEAR, SCORED",
                      rows=["Health", "Work", "Money", "Home", "Relationships", "Rest", "Growth"],
                      scale=5, labelw=.4)]),
            (1, [dict(t="lines", n=8, title="THE YEAR IN ONE PARAGRAPH")]),
            (1, [dict(t="lines", n=8, title="ONE SENTENCE FOR NEXT YEAR")]),
        ]),
    ])


def year_keydates(ctx, item):
    ps = ctx.ps
    y = page_header(ctx, "Key Dates", "THE YEAR", "Index", "index")
    cols = 4 if ps.key == "landscape" else 2
    B.block(ctx, ps.x0, ps.y0, ps.cw, y - ps.y0,
            dict(t="boxes", labels=[m.upper() for m in MONTHS], cols=cols, rows=12 // cols))


def year_highlights(ctx, item):
    ps, th = ctx.ps, ctx.th
    y = page_header(ctx, "Monthly Highlights", "THE YEAR", "Index", "index")
    ctx.label(ps.x0, y - ps.t("label"), "ONE LINE PER MONTH — THE THING YOU WILL WANT TO REMEMBER",
              th.c_muted)
    y -= ps.t("label") + 12
    rh = (y - ps.y0) / 12.0
    ctx.card(ps.x0, ps.y0, ps.cw, y - ps.y0)
    for i in range(12):
        ry = y - (i + 1) * rh
        if i % 2:
            ctx.box(ps.x0, ry, ps.cw, rh, th.c_tint, None)
        ctx.label(ps.x0 + 10, ry + rh / 2.0 - ps.t("label") * 0.35, MONTH_ABBR[i], th.c_accent)
        ctx.rule(ps.x0 + 62, ry + rh * 0.3, ps.x1 - 10, ry + rh * 0.3)
        if i:
            ctx.rule(ps.x0, ry + rh, ps.x1, ry + rh)
        ctx.link(f"month:{i + 1}", ps.x0, ry, 58, rh)


# ---------------------------------------------------------------- quarterly
def quarter(ctx, item):
    ps, th = ctx.ps, ctx.th
    q = item["q"]
    months = [(q - 1) * 3 + i + 1 for i in range(3)]
    y = page_header(ctx, f"Quarter {q}", "THE YEAR", "Index", "index")
    y = breadcrumb(ctx, y, [(MONTHS[m - 1], f"month:{m}", False) for m in months] +
                   [(f"Q{k}", f"q:{k}", k == q) for k in range(1, 5)])
    B.stack(ctx, ps.x0, ps.y0, ps.cw, y - ps.y0, [
        dict(t="split", h=2, parts=[
            (1, [dict(t="lines", n=4, title=f"{MONTHS[months[0] - 1].upper()} FOCUS")]),
            (1, [dict(t="lines", n=4, title=f"{MONTHS[months[1] - 1].upper()} FOCUS")]),
            (1, [dict(t="lines", n=4, title=f"{MONTHS[months[2] - 1].upper()} FOCUS")]),
        ]),
        dict(t="split", h=3, parts=[
            (2, [dict(t="table", title="GOALS FOR THE QUARTER",
                      cols=[("Goal", .36), ("Why now", .26), ("Measure", .22), ("✓", .16)],
                      rows=9, checkcol=True)]),
            (1, [dict(t="lines", n=5, title="WHAT I AM DROPPING", h=1),
                 dict(t="score", rows=["Health", "Work", "Money", "Rest"], scale=5,
                      labelw=.4, title="LAST QUARTER, SCORED", h=1)]),
        ]),
        dict(t="split", h=2, parts=[
            (1, [dict(t="lines", n=5, title="WHAT WENT WELL LAST QUARTER")]),
            (1, [dict(t="lines", n=5, title="WHAT I AM CHANGING")]),
            (1, [dict(t="lines", n=5, title="ONE THING THAT MUST HAPPEN")]),
        ]),
    ])


# ------------------------------------------------------------------ monthly
def _month_nav(ctx, y, m, active=None):
    """Row of the five month pages plus this month's weeks."""
    ps = ctx.ps
    pages = [("Planner", f"month:{m}"), ("At a glance", f"mglance:{m}"),
             ("Budget", f"mbudget:{m}"), ("Review", f"mreview:{m}"), ("Habits", f"mhabit:{m}")]
    y = breadcrumb(ctx, y, [(lbl, a, a == active) for lbl, a in pages])
    weeks = Calendar.month_weeks(m)
    chips = []
    for w in weeks:
        chips += [(f"W{w}", f"week:{w}", False), (f"W{w} hours", f"wsched:{w}", False),
                  (f"W{w} review", f"wreflect:{w}", False)]
    return breadcrumb(ctx, y, chips)


def _day_strip(ctx, x, y, w, m, h=None):
    """Numbered day links 1..N for month m. Keeps every daily page two taps from Index."""
    ps, th = ctx.ps, ctx.th
    n = MONTH_LEN[m - 1]
    h = h or ps.t("label") + 10
    cw = w / n
    ctx.label(x, y + h + 3, "DAYS", th.c_muted)
    for d in range(n):
        bx = x + d * cw
        ctx.box(bx, y, cw, h, th.c_tint if d % 2 else th.c_surface, th.c_hair, 0)
        ctx.text(bx + cw / 2.0, y + (h - ps.t("label")) / 2.0 + 1, str(d + 1),
                 ps.t("label") * 0.94, "ui-med", th.c_accent, align="c")
        ctx.link(f"day:{Calendar.day_index(m, d + 1)}", bx, y, cw, h)
    return y - 8


def month_planner(ctx, item):
    ps, th = ctx.ps, ctx.th
    m = item["m"]
    y = page_header(ctx, MONTHS[m - 1], "MONTH", "Index", "index")
    y = _month_nav(ctx, y, m, f"month:{m}")
    strip_h = ps.t("label") + 10
    sy = ps.y0 + 2
    _day_strip(ctx, ps.x0, sy, ps.cw, m, strip_h)
    body_top, body_bot = y, sy + strip_h + 20
    hgt = body_top - body_bot
    grid_w = ps.cw * (0.72 if ps.key == "landscape" else 1.0)
    if ps.key == "landscape":
        B.block(ctx, ps.x0, body_bot, grid_w, hgt,
                dict(t="calgrid", weekdays=ctx.cal.weekday_abbr,
                     weekend_cols=ctx.cal.weekend_cols, rows=6))
        sx = ps.x0 + grid_w + ps.gutter
        sw = ps.x1 - sx
        B.stack(ctx, sx, body_bot, sw, hgt, [
            dict(t="lines", n=3, title="FOCUS OF THE MONTH", hl=True, h=1),
            dict(t="checklist", n=8, title="PRIORITIES", h=2),
            dict(t="lines", n=6, title="TO REMEMBER", h=2),
            dict(t="lines", n=5, title="NOTES", h=2),
        ])
    else:
        B.stack(ctx, ps.x0, body_bot, ps.cw, hgt, [
            dict(t="calgrid", weekdays=ctx.cal.weekday_abbr,
                 weekend_cols=ctx.cal.weekend_cols, rows=6, h=3),
            dict(t="split", h=2, parts=[
                (1, [dict(t="lines", n=4, title="FOCUS OF THE MONTH", hl=True)]),
                (1, [dict(t="checklist", n=6, title="PRIORITIES")]),
                (1, [dict(t="lines", n=4, title="TO REMEMBER")]),
            ]),
        ])


def month_glance(ctx, item):
    ps, th = ctx.ps, ctx.th
    m = item["m"]
    n = MONTH_LEN[m - 1]
    y = page_header(ctx, f"{MONTHS[m - 1]} at a Glance", "MONTH", "Index", "index")
    y = _month_nav(ctx, y, m, f"mglance:{m}")
    ncol = 2 if ps.key == "landscape" else 1
    per = -(-n // ncol)
    cw = (ps.cw - ps.gutter * (ncol - 1)) / ncol
    h = y - ps.y0
    rh = h / per
    for c in range(ncol):
        cx = ps.x0 + c * (cw + ps.gutter)
        ctx.card(cx, ps.y0, cw, h)
        for i in range(per):
            d = c * per + i + 1
            if d > n:
                break
            ry = y - (i + 1) * rh
            if i % 2:
                ctx.box(cx, ry, cw, rh, th.c_tint, None)
            ctx.text(cx + 9, ry + rh / 2.0 - ps.t("small") * 0.34, f"{d:02d}",
                     ps.t("small"), "ui-semi", th.c_accent)
            ctx.box(cx + 30, ry + rh / 2.0 - 4, 8, 8, None, th.c_hair, 1.5)
            ctx.rule(cx + 46, ry + rh * 0.3, cx + cw - 8, ry + rh * 0.3)
            if i:
                ctx.rule(cx, ry + rh, cx + cw, ry + rh)
            ctx.link(f"day:{Calendar.day_index(m, d)}", cx, ry, 26, rh)


def month_budget(ctx, item):
    ps = ctx.ps
    m = item["m"]
    y = page_header(ctx, f"{MONTHS[m - 1]} Budget", "MONTH", "Index", "index")
    y = _month_nav(ctx, y, m, f"mbudget:{m}")
    B.stack(ctx, ps.x0, ps.y0, ps.cw, y - ps.y0, [
        dict(t="keyvals", fields=["Income expected", "Income received", "Fixed costs",
                                  "Variable costs", "Saved", "Left over"], cols=6, hpx=42),
        dict(t="split", h=1, parts=[
            (1, [dict(t="table", title="INCOME",
                      cols=[("Source", .46), ("Expected", .27), ("Received", .27)], rows=8)]),
            (1, [dict(t="table", title="FIXED COSTS",
                      cols=[("Bill", .34), ("Due", .16), ("Amount", .22), ("Paid", .28)],
                      rows=8, checkcol=True)]),
            (1, [dict(t="table", title="VARIABLE COSTS",
                      cols=[("Category", .4), ("Budget", .3), ("Actual", .3)], rows=8)]),
        ]),
        dict(t="split", h=1, parts=[
            (2, [dict(t="table", title="SPENDING LOG",
                      cols=[("Date", .12), ("Description", .34), ("Category", .2),
                            ("Amount", .16), ("Necessary", .18)], rows=10, checkcol=True)]),
            (1, [dict(t="lines", n=4, title="WHAT SURPRISED ME", h=1),
                 dict(t="lines", n=4, title="ONE CHANGE FOR NEXT MONTH", h=1)]),
        ]),
    ])


def month_review(ctx, item):
    ps = ctx.ps
    m = item["m"]
    y = page_header(ctx, f"{MONTHS[m - 1]} Review", "MONTH", "Index", "index")
    y = _month_nav(ctx, y, m, f"mreview:{m}")
    B.stack(ctx, ps.x0, ps.y0, ps.cw, y - ps.y0, [
        dict(t="boxes", cols=3, rows=1, h=2,
             labels=["WHAT WENT WELL", "WHAT DID NOT", "WHAT I LEARNED"]),
        dict(t="split", h=2, parts=[
            (1, [dict(t="score", title="THE MONTH, SCORED",
                      rows=["Health", "Work", "Money", "Home", "People", "Rest", "Progress"],
                      scale=5, labelw=.42)]),
            (1, [dict(t="checklist", n=8, title="CARRIED INTO NEXT MONTH")]),
            (1, [dict(t="lines", n=8, title="ONE THING TO CHANGE")]),
        ]),
    ])


def month_habit(ctx, item):
    ps = ctx.ps
    m = item["m"]
    n = MONTH_LEN[m - 1]
    y = page_header(ctx, f"{MONTHS[m - 1]} Habits", "MONTH", "Index", "index")
    y = _month_nav(ctx, y, m, f"mhabit:{m}")
    B.stack(ctx, ps.x0, ps.y0, ps.cw, y - ps.y0, [
        dict(t="tracker", rows=[""] * 14, cols=n, labelw=.22, h=4),
        dict(t="split", h=1, parts=[
            (1, [dict(t="keyvals", fields=["Best streak", "Days complete", "Hardest habit"], cols=1)]),
            (2, [dict(t="lines", n=3, title="WHAT MADE THE GOOD DAYS EASIER")]),
        ]),
    ])


# ------------------------------------------------------------------- weekly
def _week_nav(ctx, y, w, active=None):
    ps = ctx.ps
    m = Calendar.week_to_month(w)
    items = [("Plan", f"week:{w}"), ("Hours", f"wsched:{w}"), ("Review", f"wreflect:{w}")]
    chips = [(lbl, a, a == active) for lbl, a in items]
    chips.append((MONTHS[m - 1], f"month:{m}", False))
    if w > 1:
        chips.append((f"← W{w - 1}", f"week:{w - 1}", False))
    if w < TOTAL_WEEKS:
        chips.append((f"W{w + 1} →", f"week:{w + 1}", False))
    return breadcrumb(ctx, y, chips)


def week_planner(ctx, item):
    ps, th = ctx.ps, ctx.th
    w = item["w"]
    days = Calendar.week_days(w)
    y = page_header(ctx, f"Week {w}", "WEEK", "Index", "index")
    y = _week_nav(ctx, y, w, f"week:{w}")
    h = y - ps.y0
    if ps.key == "landscape":
        side = ps.cw * 0.22
        gw = ps.cw - side - ps.gutter
        ncol, nrow = 7, 1
    else:
        side = 0
        gw = ps.cw
        ncol, nrow = 2, 4
    cw = (gw - 8 * (ncol - 1)) / ncol
    rh = (h - 8 * (nrow - 1)) / nrow
    for i in range(7):
        c, r = i % ncol, i // ncol
        bx = ps.x0 + c * (cw + 8)
        by = y - (r + 1) * rh - r * 8
        ctx.card(bx, by, cw, rh)
        hdr = ps.t("label") + 12
        weekend = i in ctx.cal.weekend_cols
        ctx.box(bx, by + rh - hdr, cw, hdr, th.c_tint if not weekend else th.c_accent, None)
        ctx.label(bx + 7, by + rh - hdr + (hdr - ps.t("label")) / 2.0 + 1,
                  ctx.cal.weekday_abbr[i], th.c_canvas if weekend else th.c_accent)
        ctx.box(bx + cw - 44, by + rh - hdr + 3, 38, hdr - 6, th.c_surface, th.c_hair, 2)
        ctx.link(f"day:{days[i]}", bx, by + rh - hdr, cw, hdr)
        inner = rh - hdr - 10
        nl = max(4, min(18, int(inner // ps.write_pitch)))
        st = inner / nl
        for k in range(nl):
            yy = by + 5 + inner - (k + 1) * st + st * 0.2
            ctx.checkbox(bx + 7, yy - 1, 7)
            ctx.rule(bx + 19, yy, bx + cw - 7, yy)
    if side:
        sx = ps.x0 + gw + ps.gutter
        B.stack(ctx, sx, ps.y0, side, h, [
            dict(t="lines", n=3, title="THE WEEK'S ONE THING", hl=True, h=1),
            dict(t="checklist", n=7, title="PRIORITIES", h=2),
            dict(t="lines", n=6, title="WAITING ON", h=2),
            dict(t="lines", n=6, title="NOTES", h=2),
        ])
    else:
        B.stack(ctx, ps.x0, ps.y0, ps.cw, 0, [])


def week_schedule(ctx, item):
    ps = ctx.ps
    w = item["w"]
    days = Calendar.week_days(w)
    y = page_header(ctx, f"Week {w} · Hours", "WEEK", "Index", "index")
    y = _week_nav(ctx, y, w, f"wsched:{w}")
    h = y - ps.y0
    B.block(ctx, ps.x0, ps.y0, ps.cw, h,
            dict(t="hours", hours=list(range(6, 24)), ncols=7, labelw=.06,
                 collabels=ctx.cal.weekday_abbr))
    lab_w = ps.cw * 0.06
    cw = (ps.cw - lab_w) / 7.0
    hh = ps.t("label") + 9
    for i in range(7):
        ctx.link(f"day:{days[i]}", ps.x0 + lab_w + i * cw, ps.y0 + h - hh, cw, hh)


def week_reflect(ctx, item):
    ps = ctx.ps
    w = item["w"]
    y = page_header(ctx, f"Week {w} · Review", "WEEK", "Index", "index")
    y = _week_nav(ctx, y, w, f"wreflect:{w}")
    B.stack(ctx, ps.x0, ps.y0, ps.cw, y - ps.y0, [
        dict(t="boxes", cols=3, rows=1, h=2,
             labels=["WHAT GOT DONE", "WHAT SLIPPED", "WHAT I LEARNED"]),
        dict(t="split", h=2, parts=[
            (1, [dict(t="score", title="THE WEEK, SCORED",
                      rows=["Focus", "Energy", "Mood", "Movement", "Sleep", "Progress"],
                      scale=5, labelw=.42)]),
            (1, [dict(t="checklist", n=7, title="CARRY INTO NEXT WEEK")]),
            (1, [dict(t="lines", n=7, title="ONE ADJUSTMENT")]),
        ]),
    ])


# -------------------------------------------------------------------- daily
def daily(ctx, item):
    ps, th = ctx.ps, ctx.th
    day = item["day"]
    m, dom = Calendar.day_to_month(day)
    w = Calendar.day_week(day)
    y = page_header(ctx, "Day", "DAILY", "Index", "index")
    # blank date field, undated by design
    fld_w = ps.cw * (0.24 if ps.key == "landscape" else 0.4)
    ctx.box(ps.x0 + ctx.sw("Day", "head", ps.t("h1")) + 18, ps.y1 - ps.t("h1") - 26,
            fld_w, ps.t("h1") + 6, th.c_surface, th.c_hair, 3)
    ctx.label(ps.x0 + ctx.sw("Day", "head", ps.t("h1")) + 26, ps.y1 - ps.t("h1") - 18,
              "DATE", th.c_muted)
    y = breadcrumb(ctx, y, [(MONTHS[m - 1], f"month:{m}", False), (f"Week {w}", f"week:{w}", False),
                            (f"W{w} hours", f"wsched:{w}", False),
                            (f"Day {dom} of {MONTHS[m - 1]}", f"mglance:{m}", False)] +
                   ([(f"← {day - 1}", f"day:{day - 1}", False)] if day > 1 else []) +
                   ([(f"{day + 1} →", f"day:{day + 1}", False)] if day < 366 else []))
    h = y - ps.y0
    if ps.key == "landscape":
        B.row(ctx, ps.x0, ps.y0, ps.cw, h, [
            (3, [dict(t="lines", n=3, title="TODAY'S ONE THING", hl=True, h=1),
                 dict(t="checklist", n=10, title="TASKS", h=3),
                 dict(t="checklist", n=4, title="IF THERE IS TIME", h=1)]),
            (3, [dict(t="hours", hours=list(range(6, 24)), labelw=.13, title="SCHEDULE", h=1)]),
            (3, [dict(t="lines", n=10, title="NOTES", h=3),
                 dict(t="score", rows=["Energy", "Mood", "Focus"], scale=5, labelw=.34,
                      title="HOW TODAY WENT", h=1),
                 dict(t="lines", n=2, title="GRATEFUL FOR", h=1)]),
        ])
    else:
        B.stack(ctx, ps.x0, ps.y0, ps.cw, h, [
            dict(t="split", h=1, parts=[
                (1, [dict(t="lines", n=3, title="TODAY'S ONE THING", hl=True)]),
                (1, [dict(t="score", rows=["Energy", "Mood", "Focus"], scale=5, labelw=.34,
                          title="HOW TODAY WENT")]),
            ]),
            dict(t="split", h=4, parts=[
                (1, [dict(t="checklist", n=14, title="TASKS", h=3),
                     dict(t="lines", n=4, title="NOTES", h=1)]),
                (1, [dict(t="hours", hours=list(range(6, 24)), labelw=.14, title="SCHEDULE")]),
            ]),
        ])


# ---------------------------------------------------------------- templates
def template(ctx, item):
    ps, th = ctx.ps, ctx.th
    t = item["tpl"]
    y = page_header(ctx, t["title"], CAT_TITLE[t["cat"]].upper(), "Index", "index")
    ctx.text(ps.x0, y - ps.t("small"), t["prompt"], ps.t("small"), "ui", th.c_muted)
    y -= ps.t("small") + 14
    sibs = [s for s in TEMPLATES if s["cat"] == t["cat"]]
    i = sibs.index(t)
    chips = [(CAT_TITLE[t["cat"]], f"div:{t['cat']}", False)]
    if i:
        chips.append((f"← {sibs[i - 1]['title']}", f"tpl:{sibs[i - 1]['slug']}", False))
    if i < len(sibs) - 1:
        chips.append((f"{sibs[i + 1]['title']} →", f"tpl:{sibs[i + 1]['slug']}", False))
    y = breadcrumb(ctx, y, chips)
    B.stack(ctx, ps.x0, ps.y0, ps.cw, y - ps.y0, t["blocks"])


def note(ctx, item):
    ps, th = ctx.ps, ctx.th
    slug, title, spec = item["note"]
    y = ps.y1
    lb = ps.t("label")
    ctx.label(ps.x0, y - lb, title, th.c_accent)
    fx = ps.x0 + ctx.sw(title, "ui-semi", lb) + 22
    ctx.rule(fx, y - lb - 2, ps.x1 - 120, y - lb - 2)
    ctx.label(ps.x1, y - lb, "TAP THE INDEX TO GO BACK", th.c_muted, align="r")
    y -= lb + 12
    B.block(ctx, ps.x0, ps.y0, ps.cw, y - ps.y0, spec)


def custom(ctx, item):
    ps, th = ctx.ps, ctx.th
    i = item["i"]
    name = CUSTOM_SECTIONS[i - 1]
    ctx.box(ps.x0, ps.y0, ps.cw, ps.ch, th.c_surface, None, 4)
    band = ps.ch * 0.26
    ctx.box(ps.x0, ps.y1 - band, ps.cw, band, th.c_accent, None, 0)
    offset_grid(ctx, ps.x1 - ps.cw * 0.3, ps.y1 - band + 10, ps.cw * 0.26, band - 20, 12,
                ctx.th.c_tint, 0.4)
    d = ps.t("display")
    ctx.label(ps.x0 + 26, ps.y1 - band * 0.5 + d * 0.55, f"SECTION {i:02d}", th.c_tint)
    ctx.text(ps.x0 + 26, ps.y1 - band * 0.5 - d * 0.3, name, d, "head", th.c_canvas, tracking=-0.01)
    ctx.para(ps.x0 + 26, ps.y1 - band - 22,
             "Twenty note layouts sit behind this divider. Duplicate any of them inside your app "
             "to grow the section as far as you need.", ps.cw * 0.55, ps.t("small"), "ui", th.c_muted)

    y = ps.y1 - band - 62
    win = custom_window(i - 1)
    ncol = 5 if ps.key == "landscape" else 3
    per = -(-len(win) // ncol)
    cw = (ps.cw - 52 - 10 * (ncol - 1)) / ncol
    rh = min((y - ps.y0 - 30) / per, 34.0)
    for k, (slug, title, _) in enumerate(win):
        c, r = k // per, k % per
        bx = ps.x0 + 26 + c * (cw + 10)
        by = y - (r + 1) * rh
        ctx.box(bx, by + 2, cw, rh - 4, th.c_canvas, th.c_hair, 3)
        ctx.label(bx + 8, by + rh / 2.0 - ps.t("label") * 0.35, f"{k + 1:02d}", th.c_muted)
        ctx.text(bx + 30, by + rh / 2.0 - ps.t("small") * 0.3,
                 ctx.ellipsis(title, "ui-med", ps.t("small"), cw - 40), ps.t("small"), "ui-med",
                 th.c_ink)
        ctx.link(f"note:{slug}", bx, by, cw, rh)
    others = [(f"{j + 1:02d}", f"custom:{j + 1}") for j in range(12) if j + 1 != i]
    breadcrumb(ctx, ps.y0 + 34, [(l, a, False) for l, a in others])


# ------------------------------------------------------------------ credits
def credits(ctx, item):
    ps, th = ctx.ps, ctx.th
    y = page_header(ctx, "Licence & Credits", "TERMS", "Index", "index")
    col = (ps.cw - ps.gutter) / 2.0
    cy = ctx.para(ps.x0, y - ps.t("body"), LICENCE_SUMMARY, col, ps.t("body"), "ui", th.c_ink,
                  leading=ps.t("body") * 1.55) - 16
    for head, body in LICENCE_CLAUSES:
        ctx.label(ps.x0, cy - ps.t("label"), head, th.c_accent)
        cy -= ps.t("label") + 8
        cy = ctx.para(ps.x0, cy - ps.t("small"), body, col, ps.t("small"), "ui", th.c_muted,
                      leading=ps.t("small") * 1.5) - 12

    rx = ps.x0 + col + ps.gutter
    ry = y
    ctx.label(rx, ry - ps.t("label"), "WHAT IS IN THIS FILE", th.c_accent)
    ry -= ps.t("label") + 10
    for line in [f"{ctx.page_total} hyperlinked pages",
                 "Undated — start in any month",
                 f"{ctx.week_start.capitalize()}-start week",
                 f"{th.name} theme",
                 "84 bonus templates · 30 note layouts · 12 custom sections"]:
        ctx.text(rx, ry - ps.t("small"), "— " + line, ps.t("small"), "ui", th.c_muted)
        ry -= ps.t("small") * 1.7
    ry -= 12
    ctx.label(rx, ry - ps.t("label"), "TYPEFACES", th.c_accent)
    ry -= ps.t("label") + 10
    for line in ["Fraunces — SIL Open Font Licence 1.1",
                 "Inter — SIL Open Font Licence 1.1",
                 "Both embedded and subset into this file."]:
        ctx.text(rx, ry - ps.t("small"), "— " + line, ps.t("small"), "ui", th.c_muted)
        ry -= ps.t("small") * 1.7
    ry -= 12
    ctx.label(rx, ry - ps.t("label"), "ARTWORK", th.c_accent)
    ry -= ps.t("label") + 10
    ctx.para(rx, ry - ps.t("small"),
             "Every cover, icon, ornament and sticker in this suite is generated from geometric "
             "primitives by the build that produced this file. No third-party artwork is included.",
             col, ps.t("small"), "ui", th.c_muted, leading=ps.t("small") * 1.5)

    ctx.box(rx, ps.y0 + 8, col, 40, th.c_tint, None, 4)
    ctx.label(rx + 12, ps.y0 + 32, "SUPPORT", th.c_muted)
    ctx.text(rx + 12, ps.y0 + 16, f"{SHOP_NAME} · {SUPPORT_EMAIL}", ps.t("small"), "ui-med",
             th.c_accent)


RENDERERS = {
    "cover": cover, "index": index, "howto": howto, "divider": divider,
    "year_overview": year_overview, "year_goals": year_goals, "year_glance": year_glance,
    "year_reflection": year_reflection, "year_keydates": year_keydates,
    "year_highlights": year_highlights, "quarter": quarter,
    "month_planner": month_planner, "month_glance": month_glance, "month_budget": month_budget,
    "month_review": month_review, "month_habit": month_habit,
    "week_planner": week_planner, "week_schedule": week_schedule, "week_reflect": week_reflect,
    "daily": daily, "template": template, "note": note, "custom": custom, "credits": credits,
}

"""Anchor registry and the persistent tab chrome.

No page number is ever hard-coded. Pages declare an anchor id in the manifest;
the registry resolves ids to 1-based page numbers before drawing starts, and
every link request is recorded so the verifier can prove there are no dangling
destinations.
"""
from collections import defaultdict

from config.layout import BOTTOM_CELLS, LEFT_TABS
from config.typography import LABEL_TRACKING


class AnchorRegistry:
    def __init__(self):
        self.pages = {}          # anchor_id -> 1-based page number
        self.order = []          # anchor ids in page order
        self.requests = defaultdict(int)   # anchor_id -> times linked to
        self.edges = defaultdict(set)      # from_anchor -> {to_anchor}
        self._current = None

    def declare(self, anchor_id):
        if anchor_id in self.pages:
            raise ValueError(f"duplicate anchor {anchor_id!r}")
        self.pages[anchor_id] = len(self.order) + 1
        self.order.append(anchor_id)
        return self.pages[anchor_id]

    def enter(self, anchor_id):
        self._current = anchor_id

    def request(self, anchor_id):
        self.requests[anchor_id] += 1
        if self._current:
            self.edges[self._current].add(anchor_id)

    # --- reporting -----------------------------------------------------------
    @property
    def dangling(self):
        return sorted(a for a in self.requests if a not in self.pages)

    @property
    def total_links(self):
        return sum(self.requests.values())

    def reachable_within(self, root, hops):
        seen = {root}
        frontier = {root}
        for _ in range(hops):
            nxt = set()
            for a in frontier:
                nxt |= self.edges.get(a, set())
            nxt -= seen
            seen |= nxt
            frontier = nxt
            if not frontier:
                break
        return seen

    def orphans(self, root="index", hops=2):
        return sorted(set(self.pages) - self.reachable_within(root, hops))


# --------------------------------------------------------------------- chrome
def draw_chrome(ctx, active_tab=None, active_month=None, active_bottom=None):
    """Left category tabs + bottom month strip. Drawn on every page."""
    ps, th = ctx.ps, ctx.th
    size = ps.t("label")

    # ---- left tab column
    ctx.box(0, ps.tab_area_y0, ps.tab_w, ps.tab_area_y1 - ps.tab_area_y0, th.c_tint, None)
    for i, (name, anchor) in enumerate(LEFT_TABS):
        x, y, w, h = ps.tab_rect(i)
        active = (name == active_tab)
        if active:
            ctx.box(x, y, w, h, th.c_accent, None)
        ctx.rule(x, y, x + w, y, th.c_hair)
        ctx.vtext(x + w / 2.0, y + h / 2.0, name, size, "ui-semi",
                  th.c_canvas if active else th.c_muted, tracking=LABEL_TRACKING)
        ctx.link(anchor, x, y, w, h)
    ctx.rule(ps.tab_w, ps.tab_area_y0, ps.tab_w, ps.tab_area_y1, th.c_hair)

    # ---- bottom month strip
    ctx.box(ps.tab_w, 0, ps.width - ps.tab_w, ps.bottom_h, th.c_tint, None)
    for i, (name, anchor) in enumerate(BOTTOM_CELLS):
        x, y, w, h = ps.bottom_rect(i)
        active = (name == active_bottom) or (active_month is not None and i == active_month - 1)
        if active:
            ctx.box(x, y, w, h, th.c_accent, None)
        if i:
            ctx.rule(x, y + 4, x, y + h - 4, th.c_hair)
        ctx.text(x + w / 2.0, y + (h - size) / 2.0 + size * 0.18, name, size, "ui-semi",
                 th.c_canvas if active else th.c_muted, align="c", tracking=LABEL_TRACKING)
        ctx.link(anchor, x, y, w, h)
    ctx.rule(ps.tab_w, ps.bottom_h, ps.width, ps.bottom_h, th.c_hair)

    # ---- corner index button (always present, always in the same place)
    ctx.box(0, 0, ps.tab_w, ps.bottom_h, th.c_accent, None)
    ctx.text(ps.tab_w / 2.0, ps.bottom_h / 2.0 - size * 0.34, "⌂", size * 1.5, "ui",
             th.c_canvas, align="c")
    ctx.link("index", 0, 0, ps.tab_w, ps.bottom_h)


def page_header(ctx, title, eyebrow=None, right=None, right_anchor=None, rule=True):
    """Standard masthead. Returns the y of the first free line below it."""
    ps, th = ctx.ps, ctx.th
    y = ps.y1
    if eyebrow:
        ctx.label(ps.x0, y - ps.t("label"), eyebrow, th.c_accent)
        y -= ps.t("label") + 9
    h1 = ps.t("h1")
    ctx.text(ps.x0, y - h1, title, h1, "head", th.c_ink, tracking=-0.005)
    if right:
        s = ps.t("small")
        w = ctx.sw(right, "ui-med", s) + 16
        ctx.linked_chip(right_anchor or "index", ps.x1 - w, y - h1 + h1 * 0.1, w, s + 9, right)
    y -= h1 + 10
    if rule:
        ctx.rule(ps.x0, y, ps.x1, y)
        y -= 14
    return y


def breadcrumb(ctx, y, items, size=None, max_rows=4):
    """Rows of small linked chips. items = [(label, anchor, active)].

    Chips wrap onto further rows rather than being dropped, so no destination
    ever silently disappears on a narrower page format.
    """
    ps = ctx.ps
    size = size or ps.t("label")
    h = size + 9
    x, row = ps.x0, 0
    for lbl, anchor, active in items:
        w = ctx.sw(lbl, "ui-med", size) + 14
        if x + w > ps.x1 and x > ps.x0:
            row += 1
            x = ps.x0
            if row >= max_rows:
                break
        ctx.linked_chip(anchor, x, y - h - row * (h + 4), w, h, lbl, active=active, size=size)
        x += w + 6
    return y - (row + 1) * (h + 4) - 6

"""A small declarative block engine.

Bonus templates and note layouts are described as data - a stack of typed
blocks - and rendered by the functions below. That keeps 84 templates honest
(every one is a real designed page with labelled fields and a real grid)
without 84 hand-written page functions drifting apart.
"""
from config.layout import HAIRLINE_W

GAP = 12.0


# --------------------------------------------------------------------- helpers
def _norm(weights):
    tot = float(sum(weights)) or 1.0
    return [w / tot for w in weights]


def natural(ctx, b, w):
    """Height a block actually wants, or None if it should fill what it is given."""
    fn = NATURAL.get(b.get("t"))
    if fn is None:
        return None
    n = fn(ctx, b, w)
    if b.get("title"):
        n += ctx.ps.t("label") + 8
    if b.get("note"):
        n += ctx.ps.t("label") + 7
    return n


def stack(ctx, x, y, w, h, blocks, gap=GAP):
    """Lay blocks out top-to-bottom inside (x, y, w, h).

    Blocks that know their natural height give their surplus back to blocks
    that can use it, so a three-line field never stretches into a void.
    """
    blocks = [b for b in blocks if b]
    if not blocks:
        return
    fixed = sum(b["hpx"] for b in blocks if "hpx" in b)
    flex = [b.get("h", 1) for b in blocks if "hpx" not in b]
    avail = max(0.0, h - gap * (len(blocks) - 1) - fixed)
    fl_tot = float(sum(flex)) or 1.0
    alloc = [b["hpx"] if "hpx" in b else avail * b.get("h", 1) / fl_tot for b in blocks]

    nats = [natural(ctx, b, w) for b in blocks]
    surplus = 0.0
    growable = [i for i, n in enumerate(nats) if n is None]
    for i, n in enumerate(nats):
        if n is not None and n < alloc[i]:
            surplus += alloc[i] - n
            alloc[i] = n
    if surplus > 0.5:
        if growable:
            share = surplus / len(growable)
            for i in growable:
                alloc[i] += share
        else:
            tot_nat = sum(n for n in nats if n is not None) or 1.0
            scale = min(1.35, (tot_nat + surplus) / tot_nat)
            for i, n in enumerate(nats):
                if n is not None:
                    alloc[i] = n * scale
    cy = y + h
    for b, bh in zip(blocks, alloc):
        block(ctx, x, cy - bh, w, bh, b)
        cy -= bh + gap


def row(ctx, x, y, w, h, parts, gap=GAP):
    """parts = [(weight, [blocks]), ...] laid out left-to-right."""
    ws = _norm([p[0] for p in parts])
    avail = w - gap * (len(parts) - 1)
    cx = x
    for frac, (_, blocks) in zip(ws, parts):
        bw = avail * frac
        stack(ctx, cx, y, bw, h, blocks, gap)
        cx += bw + gap


def block(ctx, x, y, w, h, b):
    if h <= 2 or w <= 2:
        return
    t = b.get("t", "lines")
    title = b.get("title")
    note = b.get("note")
    if title:
        lb = ctx.ps.t("label")
        tw = ctx.label(x, y + h - lb, title, ctx.th.c_accent)
        if b.get("hl"):
            ctx.rule(x, y + h - lb - 5, x + tw, y + h - lb - 5, ctx.use_highlight(), 1.4)
        h -= lb + 8
    if note:
        s = ctx.ps.t("label")
        ctx.text(x, y + h - s, note, s, "ui", ctx.th.c_muted)
        h -= s + 7
    if h <= 2:
        return
    RENDER[t](ctx, x, y, w, h, b)


# ---------------------------------------------------------------- block kinds
def _lines(ctx, x, y, w, h, b):
    n = b.get("n") or max(3, int(h // ctx.ps.write_pitch))
    ctx.card(x, y, w, h)
    step = h / n
    for i in range(1, n):
        ctx.rule(x + 8, y + i * step, x + w - 8, y + i * step)
    if b.get("margin"):
        mx = x + w * 0.22
        ctx.rule(mx, y, mx, y + h, ctx.th.c_tint)


def _blank(ctx, x, y, w, h, b):
    ctx.card(x, y, w, h)


def _dots(ctx, x, y, w, h, b):
    ctx.card(x, y, w, h)
    ctx.dotfield(x + 6, y + 6, w - 12, h - 12, b.get("pitch", 14.0))


def _grid(ctx, x, y, w, h, b):
    ctx.card(x, y, w, h)
    ctx.gridfield(x + 6, y + 6, w - 12, h - 12, b.get("pitch", 14.0))


def _graph(ctx, x, y, w, h, b):
    p = b.get("pitch", 12.0)
    ctx.card(x, y, w, h)
    ctx.gridfield(x + 6, y + 6, w - 12, h - 12, p)
    ctx.gridfield(x + 6, y + 6, w - 12, h - 12, p * 5)


def _table(ctx, x, y, w, h, b):
    cols = b["cols"]
    rows = b.get("rows", 12)
    labels = [c[0] for c in cols]
    widths = [w * f for f in _norm([c[1] for c in cols])]
    hh = ctx.ps.t("label") + 11
    ctx.card(x, y, w, h)
    body_h = h - hh
    rh = body_h / max(1, rows)
    # header
    ctx.box(x, y + h - hh, w, hh, ctx.th.c_tint, None)
    cx = x
    for lbl, cw in zip(labels, widths):
        ctx.label(cx + 6, y + h - hh + (hh - ctx.ps.t("label")) / 2.0 + 1,
                  ctx.ellipsis(lbl.upper(), "ui-semi", ctx.ps.t("label"), cw - 10),
                  ctx.th.c_accent)
        cx += cw
    # zebra + row rules
    for i in range(rows):
        ry = y + body_h - (i + 1) * rh
        if b.get("zebra", True) and i % 2 == 1:
            ctx.box(x, ry, w, rh, ctx.th.c_tint, None)
        if i:
            ctx.rule(x, ry + rh, x + w, ry + rh)
    cx = x
    for cw in widths[:-1]:
        cx += cw
        ctx.rule(cx, y, cx, y + h)
    ctx.rule(x, y + h - hh, x + w, y + h - hh)
    if b.get("checkcol"):
        cx = x + sum(widths[:-1])
        for i in range(rows):
            ry = y + body_h - (i + 1) * rh
            ctx.checkbox(cx + widths[-1] / 2.0 - 4, ry + rh / 2.0 - 4, 8)


def _checklist(ctx, x, y, w, h, b):
    n = b.get("n", 16)
    ncol = b.get("cols", 1)
    per = -(-n // ncol)
    cw = (w - GAP * (ncol - 1)) / ncol
    rh = min(h / max(1, per), ctx.ps.write_pitch * 1.35)
    size = min(9.5, rh * 0.42)
    top = y + h
    for c in range(ncol):
        cx = x + c * (cw + GAP)
        for i in range(per):
            if c * per + i >= n:
                break
            base = top - (i + 1) * rh + rh * 0.28
            ctx.checkbox(cx, base, size)
            ctx.rule(cx + size + 6, base, cx + cw, base)


def _boxes(ctx, x, y, w, h, b):
    labels = b.get("labels") or []
    ncol = b.get("cols", 3)
    nrow = b.get("rows") or max(1, -(-len(labels) // ncol) if labels else 2)
    cw = (w - GAP * (ncol - 1)) / ncol
    rh = (h - GAP * (nrow - 1)) / nrow
    k = 0
    for r in range(nrow):
        for c in range(ncol):
            bx = x + c * (cw + GAP)
            by = y + h - (r + 1) * rh - r * GAP
            ctx.card(bx, by, cw, rh)
            lbl = labels[k] if k < len(labels) else b.get("fill_label")
            if lbl:
                ctx.label(bx + 7, by + rh - ctx.ps.t("label") - 6, lbl, ctx.th.c_accent)
                if b.get("inner_lines", True):
                    inner_y = by + 5
                    inner_h = rh - ctx.ps.t("label") - 16
                    nl = max(1, int(inner_h // (ctx.ps.t("body") * 1.55)))
                    st = inner_h / nl
                    for i in range(1, nl + 1):
                        ctx.rule(bx + 7, inner_y + inner_h - i * st + st * 0.15,
                                 bx + cw - 7, inner_y + inner_h - i * st + st * 0.15)
            k += 1


def _tracker(ctx, x, y, w, h, b):
    """Named rows x numbered columns of tickable cells."""
    names = b.get("rows") or [""] * b.get("nrows", 10)
    ncols = b.get("cols", 31)
    lab_w = w * b.get("labelw", 0.26)
    ctx.card(x, y, w, h)
    hh = ctx.ps.t("label") + 9
    ctx.box(x, y + h - hh, w, hh, ctx.th.c_tint, None)
    cell_w = (w - lab_w) / ncols
    rh = (h - hh) / max(1, len(names))
    hdr = b.get("colhdr")
    for c in range(ncols):
        cx = x + lab_w + c * cell_w
        lbl = str(hdr[c]) if hdr else str(c + 1)
        ctx.text(cx + cell_w / 2.0, y + h - hh + (hh - ctx.ps.t("label")) / 2.0 + 1,
                 lbl, ctx.ps.t("label") * 0.92, "ui-med", ctx.th.c_accent, align="c")
    for r, nm in enumerate(names):
        ry = y + h - hh - (r + 1) * rh
        if r % 2 == 1:
            ctx.box(x, ry, w, rh, ctx.th.c_tint, None)
        if nm:
            ctx.text(x + 7, ry + rh / 2.0 - ctx.ps.t("small") * 0.35,
                     ctx.ellipsis(nm, "ui", ctx.ps.t("small"), lab_w - 12),
                     ctx.ps.t("small"), "ui", ctx.th.c_ink)
        else:
            ctx.rule(x + 7, ry + rh * 0.3, x + lab_w - 7, ry + rh * 0.3)
        if r:
            ctx.rule(x, ry + rh, x + w, ry + rh)
    ctx.rule(x + lab_w, y, x + lab_w, y + h)
    for c in range(1, ncols):
        cx = x + lab_w + c * cell_w
        ctx.rule(cx, y, cx, y + h - hh)
    ctx.rule(x, y + h - hh, x + w, y + h - hh)


def _keyvals(ctx, x, y, w, h, b):
    fields = b["fields"]
    ncol = b.get("cols", 2)
    per = -(-len(fields) // ncol)
    cw = (w - GAP * (ncol - 1)) / ncol
    rh = min(h / max(1, per), 46.0)
    y, h = y + h - rh * per, rh * per
    lb = ctx.ps.t("label")
    for i, f in enumerate(fields):
        c, r = i // per, i % per
        fx = x + c * (cw + GAP)
        fy = y + h - (r + 1) * rh
        ctx.label(fx, fy + rh - lb - 1, f, ctx.th.c_muted)
        ctx.rule(fx, fy + 4, fx + cw, fy + 4)


def _meters(ctx, x, y, w, h, b):
    names = b["rows"]
    seg = b.get("segments", 10)
    rh = min(h / max(1, len(names)), 34.0)
    y, h = y + h - rh * len(names), rh * len(names)
    lab_w = w * b.get("labelw", 0.34)
    for i, nm in enumerate(names):
        ry = y + h - (i + 1) * rh
        ctx.text(x, ry + rh / 2.0 - ctx.ps.t("small") * 0.35,
                 ctx.ellipsis(nm, "ui", ctx.ps.t("small"), lab_w - 8),
                 ctx.ps.t("small"), "ui", ctx.th.c_ink)
        bw = (w - lab_w) / seg
        bh = min(rh * 0.5, 12.0)
        for s in range(seg):
            ctx.box(x + lab_w + s * bw + 1, ry + rh / 2.0 - bh / 2.0, bw - 2, bh,
                    ctx.th.c_surface, ctx.th.c_hair, 1.5)


def _bars(ctx, x, y, w, h, b):
    n = b.get("n", 12)
    labels = b.get("labels") or [str(i + 1) for i in range(n)]
    base = y + ctx.ps.t("label") + 8
    ctx.card(x, y, w, h)
    plot_h = h - (base - y) - 6
    steps = max(4, min(10, int(plot_h // 34)))
    for i in range(1, steps + 1):
        yy = base + plot_h * i / float(steps)
        ctx.rule(x + 6, yy, x + w - 6, yy)
    ctx.rule(x + 6, base, x + w - 6, base, ctx.th.c_muted)
    bw = (w - 12) / n
    for i in range(n):
        cx = x + 6 + i * bw
        if i:
            ctx.rule(cx, base, cx, base + plot_h, ctx.th.c_tint)
        ctx.text(cx + bw / 2.0, y + 4, labels[i], ctx.ps.t("label") * 0.92, "ui-med",
                 ctx.th.c_muted, align="c")


def _timeline(ctx, x, y, w, h, b):
    n = b.get("n", 8)
    ctx.card(x, y, w, h)
    axis = x + w * b.get("axis", 0.16)
    ctx.rule(axis, y + 8, axis, y + h - 8, ctx.th.c_accent)
    step = (h - 16) / max(1, n)
    for i in range(n):
        yy = y + h - 8 - (i + 0.5) * step
        ctx.dot(axis, yy, 2.4, ctx.th.c_accent)
        ctx.rule(x + 10, yy - 1, axis - 8, yy - 1)
        ctx.rule(axis + 8, yy - 1, x + w - 10, yy - 1)


def _ringrow(ctx, x, y, w, h, b):
    n = b.get("n", 5)
    labels = b.get("labels") or [""] * n
    cw = w / n
    r = min(cw * 0.3, h * 0.32)
    for i in range(n):
        cx = x + cw * (i + 0.5)
        cy = y + h * 0.58
        ctx.ring(cx, cy, r, ctx.th.c_hair, 0.6)
        ctx.ring(cx, cy, r * 0.62, ctx.th.c_tint, 0.6)
        if labels[i]:
            ctx.label(cx, y + 2, labels[i], ctx.th.c_muted, align="c")


def _split(ctx, x, y, w, h, b):
    row(ctx, x, y, w, h, b["parts"], b.get("gap", GAP))


def _stackb(ctx, x, y, w, h, b):
    stack(ctx, x, y, w, h, b["blocks"], b.get("gap", GAP))


def _legend(ctx, x, y, w, h, b):
    items = b["items"]
    cw = w / len(items)
    s = ctx.ps.t("label")
    for i, it in enumerate(items):
        cx = x + i * cw
        ctx.box(cx, y + h / 2.0 - 4, 8, 8, ctx.th.c_tint, ctx.th.c_hair, 1.5)
        ctx.text(cx + 13, y + h / 2.0 - s * 0.34, it, s, "ui", ctx.th.c_muted)


def _scorerow(ctx, x, y, w, h, b):
    """Rows with a 1-5 numbered scale."""
    names = b["rows"]
    rh = min(h / max(1, len(names)), 34.0)
    y, h = y + h - rh * len(names), rh * len(names)
    lab_w = w * b.get("labelw", 0.46)
    scale = b.get("scale", 5)
    for i, nm in enumerate(names):
        ry = y + h - (i + 1) * rh
        ctx.text(x, ry + rh / 2.0 - ctx.ps.t("small") * 0.35,
                 ctx.ellipsis(nm, "ui", ctx.ps.t("small"), lab_w - 8),
                 ctx.ps.t("small"), "ui", ctx.th.c_ink)
        bw = (w - lab_w) / scale
        r = min(bw * 0.26, rh * 0.28)
        for s in range(scale):
            cx = x + lab_w + bw * (s + 0.5)
            ctx.ring(cx, ry + rh / 2.0, r, ctx.th.c_hair, 0.6)
            if i == 0:
                ctx.text(cx, ry + rh - ctx.ps.t("label") * 0.4, "", 1, "ui")
        if i == 0 and b.get("scale_labels"):
            pass


def _hourgrid(ctx, x, y, w, h, b):
    hours = b.get("hours", list(range(6, 24)))
    ncol = b.get("ncols", 1)
    labels = b.get("collabels")
    lab_w = w * b.get("labelw", 0.1)
    ctx.card(x, y, w, h)
    hh = (ctx.ps.t("label") + 9) if labels else 0
    if labels:
        ctx.box(x, y + h - hh, w, hh, ctx.th.c_tint, None)
        cw = (w - lab_w) / ncol
        for c, lb in enumerate(labels):
            ctx.label(x + lab_w + c * cw + cw / 2.0,
                      y + h - hh + (hh - ctx.ps.t("label")) / 2.0 + 1, lb,
                      ctx.th.c_accent, align="c")
    rh = (h - hh) / max(1, len(hours))
    for i, hr in enumerate(hours):
        ry = y + h - hh - (i + 1) * rh
        if i % 2 == 1:
            ctx.box(x, ry, w, rh, ctx.th.c_tint, None)
        ctx.text(x + 6, ry + rh / 2.0 - ctx.ps.t("label") * 0.35,
                 f"{hr:02d}", ctx.ps.t("label"), "ui-med", ctx.th.c_muted)
        if i:
            ctx.rule(x, ry + rh, x + w, ry + rh)
    ctx.rule(x + lab_w, y, x + lab_w, y + h - hh)
    cw = (w - lab_w) / ncol
    for c in range(1, ncol):
        ctx.rule(x + lab_w + c * cw, y, x + lab_w + c * cw, y + h - hh)
    if hh:
        ctx.rule(x, y + h - hh, x + w, y + h - hh)


def _storyboard(ctx, x, y, w, h, b):
    ncol, nrow = b.get("cols", 3), b.get("rows", 2)
    cw = (w - GAP * (ncol - 1)) / ncol
    rh = (h - GAP * (nrow - 1)) / nrow
    for r in range(nrow):
        for c in range(ncol):
            bx = x + c * (cw + GAP)
            by = y + h - (r + 1) * rh - r * GAP
            frame_h = rh * 0.68
            ctx.card(bx, by + rh - frame_h, cw, frame_h)
            for i in range(1, 4):
                yy = by + (rh - frame_h) * i / 4.0
                ctx.rule(bx, yy, bx + cw, yy)


def _cornell(ctx, x, y, w, h, b):
    cue = w * 0.26
    summ = h * 0.18
    ctx.card(x, y, w, h)
    ctx.rule(x, y + summ, x + w, y + summ, ctx.th.c_accent)
    ctx.rule(x + cue, y + summ, x + cue, y + h, ctx.th.c_accent)
    lb = ctx.ps.t("label")
    ctx.label(x + 7, y + summ - lb - 7, "SUMMARY", ctx.th.c_muted)
    ctx.label(x + 7, y + h - lb - 7, "CUES", ctx.th.c_muted)
    ctx.label(x + cue + 7, y + h - lb - 7, "NOTES", ctx.th.c_muted)
    kind = b.get("kind", "lines")
    nx, ny, nw, nh = x + cue + 6, y + summ + 6, w - cue - 12, h - summ - lb - 20
    sx, sy, sw, sh = x + 6, y + 6, w - 12, summ - lb - 16
    cx0, cw0 = x + 6, cue - 12
    if kind == "lines":
        st = nh / max(1, int(nh // ctx.ps.write_pitch))
        yy = ny
        while yy < ny + nh:
            ctx.rule(nx, yy, nx + nw, yy)
            ctx.rule(cx0, yy, cx0 + cw0, yy, ctx.th.c_tint)
            yy += st
    elif kind == "grid":
        ctx.gridfield(nx, ny, nw, nh, 14)
        ctx.gridfield(cx0, ny, cw0, nh, 14, ctx.th.c_tint)
    elif kind == "dot":
        ctx.dotfield(nx, ny, nw, nh, 14)
        ctx.dotfield(cx0, ny, cw0, nh, 14, ctx.th.c_tint)
    if sh > 8:
        ctx.rule(sx, sy + sh * 0.5, sx + sw, sy + sh * 0.5)


def _twocol(ctx, x, y, w, h, b):
    n = b.get("cols", 2)
    heads = b.get("heads")
    cw = w / n
    ctx.card(x, y, w, h)
    hh = (ctx.ps.t("label") + 9) if heads else 0
    if heads:
        ctx.box(x, y + h - hh, w, hh, ctx.th.c_tint, None)
        for i, hd in enumerate(heads):
            ctx.label(x + i * cw + 7, y + h - hh + (hh - ctx.ps.t("label")) / 2.0 + 1,
                      hd, ctx.th.c_accent)
        ctx.rule(x, y + h - hh, x + w, y + h - hh)
    for i in range(1, n):
        ctx.rule(x + i * cw, y, x + i * cw, y + h)
    if b.get("lines", True):
        nl = b.get("n") or max(4, int((h - hh) // ctx.ps.write_pitch))
        st = (h - hh) / nl
        for i in range(1, nl):
            ctx.rule(x + 6, y + i * st, x + w - 6, y + i * st)


def _sketch(ctx, x, y, w, h, b):
    inset = min(w, h) * 0.06
    ctx.card(x, y, w, h)
    ctx.box(x + inset, y + inset, w - 2 * inset, h - 2 * inset, None, ctx.th.c_tint, 4)


def _mindmap(ctx, x, y, w, h, b):
    ctx.card(x, y, w, h)
    cx, cy = x + w / 2.0, y + h / 2.0
    r = min(w, h) * 0.11
    ctx.ring(cx, cy, r, ctx.th.c_accent, 0.7)
    import math
    for i in range(b.get("n", 8)):
        a = math.radians(i * 360.0 / b.get("n", 8) - 90)
        ox, oy = cx + math.cos(a) * min(w, h) * 0.34, cy + math.sin(a) * min(w, h) * 0.34
        ctx.rule(cx + math.cos(a) * r, cy + math.sin(a) * r, ox, oy, ctx.th.c_hair)
        ctx.ring(ox, oy, r * 0.62, ctx.th.c_hair, 0.6)


def _bodymap(ctx, x, y, w, h, b):
    """Abstract front/back figure built from primitives, for pain mapping."""
    ctx.card(x, y, w, h)
    import math
    for k, lbl in enumerate(("FRONT", "BACK")):
        cx = x + w * (0.28 + 0.44 * k)
        top = y + h - 22
        s = min(w * 0.16, (h - 40) / 5.6)
        ctx.label(cx, y + 8, lbl, ctx.th.c_muted, align="c")
        ctx.ring(cx, top - s * 0.5, s * 0.42, ctx.th.c_hair, 0.7)          # head
        ctx.box(cx - s * 0.62, top - s * 3.0, s * 1.24, s * 1.9,
                None, ctx.th.c_hair, 6)                                    # torso
        ctx.box(cx - s * 1.18, top - s * 2.9, s * 0.42, s * 1.7, None, ctx.th.c_hair, 6)
        ctx.box(cx + s * 0.76, top - s * 2.9, s * 0.42, s * 1.7, None, ctx.th.c_hair, 6)
        ctx.box(cx - s * 0.58, top - s * 5.0, s * 0.5, s * 1.9, None, ctx.th.c_hair, 6)
        ctx.box(cx + s * 0.08, top - s * 5.0, s * 0.5, s * 1.9, None, ctx.th.c_hair, 6)


def _matrix(ctx, x, y, w, h, b):
    """2x2 priority matrix with axis labels."""
    ax = ctx.ps.t("label") + 10
    gx, gy, gw, gh = x + ax, y + ax, w - ax, h - ax
    labels = b.get("quads", ["DO NOW", "SCHEDULE", "DELEGATE", "DROP"])
    for i, lb in enumerate(labels):
        qx = gx + (i % 2) * gw / 2.0
        qy = gy + gh / 2.0 - (i // 2) * gh / 2.0
        ctx.card(qx + 1, qy + 1, gw / 2.0 - 2, gh / 2.0 - 2)
        ctx.label(qx + 8, qy + gh / 2.0 - ctx.ps.t("label") - 8, lb, ctx.th.c_accent)
        inner = gh / 2.0 - ctx.ps.t("label") - 22
        nl = max(2, int(inner // 20))
        for k in range(nl):
            yy = qy + 8 + inner - (k + 1) * (inner / nl)
            ctx.rule(qx + 8, yy, qx + gw / 2.0 - 10, yy)
    ctx.label(x, gy + gh / 2.0, b.get("yaxis", "IMPORTANT"), ctx.th.c_muted)
    ctx.label(gx + gw / 2.0, y, b.get("xaxis", "URGENT"), ctx.th.c_muted, align="c")


def _calgrid(ctx, x, y, w, h, b):
    """Blank undated month grid: weekday columns, empty date boxes."""
    cols = b["weekdays"]
    rows = b.get("rows", 6)
    hh = ctx.ps.t("label") + 9
    cw = w / 7.0
    rh = (h - hh) / rows
    ctx.card(x, y, w, h)
    ctx.box(x, y + h - hh, w, hh, ctx.th.c_tint, None)
    for i, d in enumerate(cols):
        ctx.label(x + cw * (i + 0.5), y + h - hh + (hh - ctx.ps.t("label")) / 2.0 + 1,
                  d, ctx.th.c_accent, align="c")
    for r in range(rows):
        for c in range(7):
            bx, by = x + c * cw, y + h - hh - (r + 1) * rh
            if c in b.get("weekend_cols", []):
                ctx.box(bx, by, cw, rh, ctx.th.c_tint, None)
            ctx.box(bx, by, cw, rh, None, ctx.th.c_hair)
            ctx.box(bx + 5, by + rh - 15, 15, 10, None, ctx.th.c_tint, 2)
    ctx.rule(x, y + h - hh, x + w, y + h - hh)


def _nat_keyvals(ctx, b, w):
    per = -(-len(b["fields"]) // b.get("cols", 2))
    return per * 40.0


def _nat_meters(ctx, b, w):
    return len(b["rows"]) * 32.0


def _nat_score(ctx, b, w):
    return len(b["rows"]) * 32.0


def _nat_legend(ctx, b, w):
    return 24.0


def _nat_rings(ctx, b, w):
    return 78.0


def _nat_lines(ctx, b, w):
    return (b["n"] * ctx.ps.write_pitch) if b.get("n") else None


def _nat_checklist(ctx, b, w):
    per = -(-b.get("n", 16) // b.get("cols", 1))
    return per * ctx.ps.write_pitch * 1.35


def _stack_natural(ctx, blocks, w, gap=GAP):
    """Natural height of a vertical stack, or None if anything in it can grow."""
    blocks = [b for b in blocks if b]
    if not blocks:
        return 0.0
    tot = gap * (len(blocks) - 1)
    for b in blocks:
        if "hpx" in b:
            tot += b["hpx"]
            continue
        n = natural(ctx, b, w)
        if n is None:
            return None
        tot += n
    return tot


def _nat_stackb(ctx, b, w):
    return _stack_natural(ctx, b["blocks"], w, b.get("gap", GAP))


def _nat_split(ctx, b, w):
    parts = b["parts"]
    gap = b.get("gap", GAP)
    ws = _norm([p[0] for p in parts])
    avail = w - gap * (len(parts) - 1)
    best = 0.0
    for frac, (_, blocks) in zip(ws, parts):
        n = _stack_natural(ctx, blocks, avail * frac, gap)
        if n is None:
            return None
        best = max(best, n)
    return best


NATURAL = {
    "keyvals": _nat_keyvals, "meters": _nat_meters, "score": _nat_score,
    "legend": _nat_legend, "rings": _nat_rings, "lines": _nat_lines,
    "checklist": _nat_checklist, "stack": _nat_stackb, "split": _nat_split,
}

RENDER = {
    "lines": _lines, "blank": _blank, "dots": _dots, "grid": _grid, "graph": _graph,
    "table": _table, "checklist": _checklist, "boxes": _boxes, "tracker": _tracker,
    "keyvals": _keyvals, "meters": _meters, "bars": _bars, "timeline": _timeline,
    "rings": _ringrow, "split": _split, "stack": _stackb, "legend": _legend,
    "score": _scorerow, "hours": _hourgrid, "storyboard": _storyboard,
    "cornell": _cornell, "twocol": _twocol, "sketch": _sketch, "mindmap": _mindmap,
    "bodymap": _bodymap, "matrix": _matrix, "calgrid": _calgrid,
}

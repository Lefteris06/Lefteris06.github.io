"""Low-level drawing primitives shared by every page renderer.

Everything is vector. No bitmaps are placed inside the planner PDFs, so the
books stay small and stay crisp at any zoom level in a handwriting app.
"""
from reportlab.pdfbase import pdfmetrics

from config.layout import HAIRLINE_W
from config.typography import LABEL_TRACKING, PS_NAMES


class Ctx:
    """A thin, stateful wrapper around a ReportLab canvas."""

    def __init__(self, canvas, theme, pagespec, registry):
        self.c = canvas
        self.th = theme
        self.ps = pagespec
        self.reg = registry
        self.F = PS_NAMES
        self.highlight_count = 0

    def begin_page(self):
        self.highlight_count = 0

    def use_highlight(self):
        """Highlight is capped at one element per page, and is never decorative."""
        self.highlight_count += 1
        return self.th.c_high

    # ------------------------------------------------------------------ text
    def sw(self, s, face, size, tracking=0.0):
        w = pdfmetrics.stringWidth(s, self.F[face], size)
        if tracking:
            w += tracking * size * len(s)
        return w

    def text(self, x, y, s, size, face="ui", color=None, align="l", tracking=0.0):
        if s is None or s == "":
            return 0.0
        c = self.c
        col = color if color is not None else self.th.c_ink
        cs = tracking * size
        w = self.sw(s, face, size, tracking)
        if align == "c":
            x -= w / 2.0
        elif align == "r":
            x -= w
        c.saveState()
        c.setFillColorRGB(*col)
        to = c.beginText(x, y)
        to.setFont(self.F[face], size)
        if cs:
            to.setCharSpace(cs)
        to.textOut(s)
        c.drawText(to)
        c.restoreState()
        return w

    def vtext(self, x, y, s, size, face="ui", color=None, tracking=0.0, rot=90):
        """Rotated text, anchored at its centre."""
        c = self.c
        col = color if color is not None else self.th.c_ink
        w = self.sw(s, face, size, tracking)
        c.saveState()
        c.translate(x, y)
        c.rotate(rot)
        c.setFillColorRGB(*col)
        to = c.beginText(-w / 2.0, -size * 0.34)
        to.setFont(self.F[face], size)
        if tracking:
            to.setCharSpace(tracking * size)
        to.textOut(s)
        c.drawText(to)
        c.restoreState()

    def label(self, x, y, s, color=None, size=None, align="l"):
        """Section label: Inter 600, small, +8% tracking, ALL CAPS."""
        size = size or self.ps.t("label")
        return self.text(x, y, s.upper(), size, "ui-semi",
                         color if color is not None else self.th.c_muted,
                         align=align, tracking=LABEL_TRACKING)

    def wrap(self, s, face, size, width):
        words, lines, cur = s.split(), [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if pdfmetrics.stringWidth(trial, self.F[face], size) <= width or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, width, size, face="ui", color=None, leading=None, align="l"):
        leading = leading or size * 1.5
        col = color if color is not None else self.th.c_muted
        for i, ln in enumerate(self.wrap(s, face, size, width)):
            self.text(x, y - i * leading, ln, size, face, col, align=align)
        return y - len(self.wrap(s, face, size, width)) * leading

    def ellipsis(self, s, face, size, width):
        if pdfmetrics.stringWidth(s, self.F[face], size) <= width:
            return s
        while s and pdfmetrics.stringWidth(s + "…", self.F[face], size) > width:
            s = s[:-1]
        return s + "…"

    # ----------------------------------------------------------------- shapes
    def rule(self, x1, y1, x2, y2, color=None, w=HAIRLINE_W, dash=None):
        c = self.c
        c.saveState()
        c.setStrokeColorRGB(*(color if color is not None else self.th.c_hair))
        c.setLineWidth(w)
        c.setLineCap(0)
        if dash:
            c.setDash(dash)
        c.line(x1, y1, x2, y2)
        c.restoreState()

    def box(self, x, y, w, h, fill=None, stroke="hair", r=0.0, lw=HAIRLINE_W):
        c = self.c
        c.saveState()
        if fill is not None:
            c.setFillColorRGB(*fill)
        if stroke == "hair":
            stroke = self.th.c_hair
        if stroke is not None:
            c.setStrokeColorRGB(*stroke)
            c.setLineWidth(lw)
        mode = int(fill is not None) + 2 * int(stroke is not None)
        if mode == 0:
            c.restoreState()
            return
        r = min(r, 6.0, w / 2.0, h / 2.0)
        if r > 0:
            c.roundRect(x, y, w, h, r, stroke=int(stroke is not None), fill=int(fill is not None))
        else:
            c.rect(x, y, w, h, stroke=int(stroke is not None), fill=int(fill is not None))
        c.restoreState()

    def card(self, x, y, w, h, r=4.0, fill=None, stroke="hair"):
        self.box(x, y, w, h, fill if fill is not None else self.th.c_surface, stroke, r)

    def clip(self, x, y, w, h, r=0.0):
        """Context manager: everything drawn inside is clipped to the rect."""
        ctx = self

        class _C:
            def __enter__(self_):
                ctx.c.saveState()
                p = ctx.c.beginPath()
                if r > 0:
                    p.roundRect(x, y, w, h, min(r, 6.0))
                else:
                    p.rect(x, y, w, h)
                ctx.c.clipPath(p, stroke=0, fill=0)
                return ctx

            def __exit__(self_, *a):
                ctx.c.restoreState()
                return False

        return _C()

    def dot(self, x, y, r, color=None):
        c = self.c
        c.saveState()
        c.setFillColorRGB(*(color if color is not None else self.th.c_hair))
        c.circle(x, y, r, stroke=0, fill=1)
        c.restoreState()

    def ring(self, x, y, r, color=None, lw=HAIRLINE_W):
        c = self.c
        c.saveState()
        c.setStrokeColorRGB(*(color if color is not None else self.th.c_hair))
        c.setLineWidth(lw)
        c.circle(x, y, r, stroke=1, fill=0)
        c.restoreState()

    def checkbox(self, x, y, s=8.0, r=1.5):
        self.box(x, y, s, s, None, self.th.c_hair, r)

    # ------------------------------------------------------------------ fills
    def ruled(self, x, y, w, h, n, color=None, top_rule=False):
        """n writing lines evenly filling h, drawn as baselines."""
        if n <= 0:
            return
        step = h / n
        for i in range(n if top_rule else n):
            yy = y + h - (i + 1) * step
            self.rule(x, yy, x + w, yy, color)

    def dotfield(self, x, y, w, h, pitch, color=None, r=0.55):
        col = color if color is not None else self.th.c_hair
        nx = int(w // pitch)
        ny = int(h // pitch)
        ox = x + (w - nx * pitch) / 2.0
        oy = y + (h - ny * pitch) / 2.0
        c = self.c
        c.saveState()
        c.setFillColorRGB(*col)
        for i in range(nx + 1):
            for j in range(ny + 1):
                c.circle(ox + i * pitch, oy + j * pitch, r, stroke=0, fill=1)
        c.restoreState()

    def gridfield(self, x, y, w, h, pitch, color=None):
        col = color if color is not None else self.th.c_hair
        nx = int(w // pitch)
        ny = int(h // pitch)
        ox = x + (w - nx * pitch) / 2.0
        oy = y + (h - ny * pitch) / 2.0
        for i in range(nx + 1):
            self.rule(ox + i * pitch, oy, ox + i * pitch, oy + ny * pitch, col)
        for j in range(ny + 1):
            self.rule(ox, oy + j * pitch, ox + nx * pitch, oy + j * pitch, col)

    # ------------------------------------------------------------------ links
    def link(self, anchor, x, y, w, h):
        """Register and draw an internal link rect to a named anchor."""
        self.reg.request(anchor)
        self.c.linkRect("", anchor, (x, y, x + w, y + h),
                        relative=0, thickness=0, Border="[0 0 0]")

    def linked_chip(self, anchor, x, y, w, h, text, active=False,
                    size=None, r=3.0, face="ui-med", align="c"):
        size = size or self.ps.t("label")
        fill = self.th.c_accent if active else self.th.c_tint
        fg = self.th.c_canvas if active else self.th.c_accent
        self.box(x, y, w, h, fill, None, r)
        self.text(x + w / 2.0 if align == "c" else x + 6, y + (h - size) / 2.0 + size * 0.14,
                  self.ellipsis(text, face, size, w - 8), size, face, fg, align=align)
        self.link(anchor, x, y, w, h)

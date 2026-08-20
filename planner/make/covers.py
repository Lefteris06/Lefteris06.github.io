"""54 cover PNGs, 1024x768, drawn entirely from code geometry.

Six primary theme covers plus eight patterned variants per theme. No photos,
no textures loaded from disk, no gradients — just arcs, grids, halftone fields,
ribbon bands and type.
"""
import math
import os

from PIL import Image, ImageDraw

from config.branding import PRODUCT_NAME, PRODUCT_TAGLINE, SHOP_NAME
from config.themes import THEMES, THEME_ORDER
from make.draw import HEAD, SS, Sheet, UI, UI_MED, rgba, save

W, H = 1024, 768
M = 56


class Pal:
    def __init__(self, t):
        self.accent, self.tint, self.high = rgba(t.accent), rgba(t.tint), rgba(t.highlight)
        self.ink, self.muted = rgba(t.ink), rgba(t.ink_muted)
        self.surface, self.canvas, self.hair = rgba(t.surface), rgba(t.canvas), rgba(t.hairline)


# ---------------------------------------------------------------- patterns
def pat_arcs(s, p, box):
    x0, y0, x1, y1 = box
    cx, cy = x1 - (x1 - x0) * 0.28, (y0 + y1) / 2
    for i in range(16):
        r = 20 + i * 26
        s.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, p.tint if i % 3 else p.high, 2)


def pat_offset_grid(s, p, box):
    x0, y0, x1, y1 = box
    for i in range(0, int(x1 - x0), 26):
        s.line([(x0 + i, y0), (x0 + i, y1)], p.tint, 2)
    for j in range(0, int(y1 - y0), 52):
        s.line([(x0, y0 + j), (x1, y0 + j)], p.tint, 2)
    for i in range(13, int(x1 - x0), 78):
        s.line([(x0 + i, y0), (x0 + i, y1)], p.high, 2)


def pat_halftone(s, p, box):
    x0, y0, x1, y1 = box
    cols, rows = 26, 16
    cw, ch = (x1 - x0) / cols, (y1 - y0) / rows
    for r in range(rows):
        for c in range(cols):
            t = c / float(cols - 1)
            rad = 1.5 + t * (min(cw, ch) * 0.42)
            cx, cy = x0 + cw * (c + 0.5), y0 + ch * (r + 0.5)
            s.ellipse((cx - rad, cy - rad, cx + rad, cy + rad),
                      fill=p.tint if c % 7 else p.high)


def pat_ribbon(s, p, box):
    x0, y0, x1, y1 = box
    n = 9
    bh = (y1 - y0) / n
    for i in range(n):
        yy = y0 + i * bh
        inset = abs(i - (n - 1) / 2.0) * 26
        col = p.high if i == n // 2 else p.tint
        s.rect((x0 + inset, yy + 4, x1 - inset, yy + bh - 4), fill=col)


def pat_columns(s, p, box):
    x0, y0, x1, y1 = box
    n = 14
    cw = (x1 - x0) / n
    for i in range(n):
        t = abs(math.sin(i * 0.7))
        hgt = (y1 - y0) * (0.22 + 0.72 * t)
        s.rect((x0 + i * cw + 4, y1 - hgt, x0 + (i + 1) * cw - 4, y1),
               fill=p.high if i % 5 == 2 else p.tint)


def pat_radial(s, p, box):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, y1
    for i in range(31):
        a = math.radians(180 + i * 6)
        r = max(x1 - x0, y1 - y0) * 1.4
        s.line([(cx, cy), (cx + r * math.cos(a), cy + r * math.sin(a))],
               p.high if i % 6 == 0 else p.tint, 2)


def pat_nested(s, p, box):
    x0, y0, x1, y1 = box
    n = 12
    for i in range(n):
        dx = (x1 - x0) * 0.5 * i / n
        dy = (y1 - y0) * 0.5 * i / n
        s.rect((x0 + dx, y0 + dy, x1 - dx, y1 - dy), outline=p.high if i == 3 else p.tint, width=2)


def pat_waves(s, p, box):
    x0, y0, x1, y1 = box
    rows = 10
    step = (y1 - y0) / rows
    for r in range(rows + 1):
        yy = y0 + r * step
        pts = [(x0 + k, yy + math.sin((k / 60.0) + r * 0.6) * step * 0.34)
               for k in range(0, int(x1 - x0) + 12, 12)]
        s.line(pts, p.high if r == rows // 2 else p.tint, 2, joint="curve")


PATTERNS = [("arcs", pat_arcs), ("grid", pat_offset_grid), ("halftone", pat_halftone),
            ("ribbon", pat_ribbon), ("columns", pat_columns), ("radial", pat_radial),
            ("nested", pat_nested), ("waves", pat_waves)]


def theme_cover(theme):
    p = Pal(theme)
    s = Sheet(W, H)
    s.rect((0, 0, W, H), fill=p.canvas)
    s.rrect((M * 0.5, M * 0.5, W - M * 0.5, H - M * 0.5), 6, fill=p.surface)

    band_top, band_bot = M * 0.5, H * 0.52
    band = Sheet(W, H)
    band.rrect((M * 0.5, band_top, W - M * 0.5, band_bot), 6, fill=p.accent)
    cx, cy = W * 0.79, (band_top + band_bot) / 2
    for i in range(11):
        r = 16 + i * 21
        band.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, p.tint, 2)
    for i in range(7):
        x = W * 0.60 + i * 9
        band.line([(x, band_top), (x, band_bot)], p.tint, 1.5)
    _paste_clipped(s, band, (M * 0.5, band_top, W - M * 0.5, band_bot), 6)

    first, rest = PRODUCT_NAME.split()[0], " ".join(PRODUCT_NAME.split()[1:])
    s.text((M, H * 0.20), first.upper(), HEAD, 62, p.canvas, anchor="lm")
    s.text((M, H * 0.34), rest.upper(), HEAD, 62, p.tint, anchor="lm")
    s.text((M, H * 0.61), PRODUCT_TAGLINE, UI_MED, 19, p.ink, anchor="lm")
    s.line([(M, H * 0.645), (M + 110, H * 0.645)], p.high, 3)

    tiles = 6
    tw = (W - 2 * M - 5 * 14) / tiles
    ty, th = H * 0.69, H * 0.16
    for i in range(tiles):
        bx = M + i * (tw + 14)
        s.rrect((bx, ty, bx + tw, ty + th), 4, fill=p.canvas, outline=p.hair, width=1.5)
        ccx, ccy = bx + tw / 2, ty + th / 2
        for k in range(3 + i):
            r = 6 + k * 7
            s.arc((ccx - r, ccy - r, ccx + r, ccy + r), 0, 360,
                  p.accent if i % 2 == 0 else p.tint, 1.5)
    s.text((M, H - M + 6), f"{theme.name} · Undated · Hyperlinked", UI, 14, p.muted, anchor="ls")
    s.text((W - M, H - M + 6), SHOP_NAME, UI, 14, p.muted, anchor="rs")
    return s


def _paste_clipped(base, overlay, box, radius):
    mask = Image.new("L", overlay.img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [box[0] * SS, box[1] * SS, box[2] * SS, box[3] * SS], radius=radius * SS, fill=255)
    alpha = overlay.img.split()[3]
    mask = Image.composite(alpha, Image.new("L", mask.size, 0), mask)
    base.img.paste(overlay.img, (0, 0), mask)


def variant_cover(theme, pat_name, pat_fn):
    p = Pal(theme)
    s = Sheet(W, H)
    s.rect((0, 0, W, H), fill=p.canvas)
    s.rrect((M * 0.5, M * 0.5, W - M * 0.5, H - M * 0.5), 6, fill=p.surface)

    art = (M, H * 0.31, W - M, H - M - 34)
    s.rrect(art, 4, fill=p.canvas)
    sub = Sheet(W, H)
    pat_fn(sub, p, art)
    _paste_clipped(s, sub, art, 4)
    s.rrect(art, 4, outline=p.hair, width=1.5)

    s.text((M, M + 4), PRODUCT_NAME.upper(), HEAD, 44, p.ink, anchor="lt")
    s.text((M, M + 68), PRODUCT_TAGLINE, UI_MED, 16, p.muted, anchor="lt")
    s.line([(M, M + 100), (M + 108, M + 100)], p.high, 3)
    s.text((W - M, M + 8), f"{theme.name.upper()} · {pat_name.upper()}", UI, 14, p.accent,
           anchor="rt")
    s.text((M, H - M + 6), "Undated · Hyperlinked · Tablet-ready", UI, 14, p.muted, anchor="ls")
    s.text((W - M, H - M + 6), SHOP_NAME, UI, 14, p.muted, anchor="rs")
    return s


def build(out_dir, log=print):
    os.makedirs(out_dir, exist_ok=True)
    n = 0
    for tkey in THEME_ORDER:
        theme = THEMES[tkey]
        save(theme_cover(theme).finish(trim=False),
             os.path.join(out_dir, f"cover_{tkey}_signature.png"))
        n += 1
        for pname, pfn in PATTERNS:
            save(variant_cover(theme, pname, pfn).finish(trim=False),
                 os.path.join(out_dir, f"cover_{tkey}_{pname}.png"))
            n += 1
        log(f"  {theme.name:9s} {1 + len(PATTERNS)} covers")
    return n

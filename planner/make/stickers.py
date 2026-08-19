"""Sticker generation.

Everything is drawn from primitives — circles, arcs, polygons, rules and type.
No traced or imported artwork. Each sticker is exported as a pre-cropped
transparent PNG at 300 DPI with a 512px long edge, plus grouped sheet PNGs for
apps that prefer to import a sheet and lasso from it.
"""
import math
import os

from PIL import Image

from config.themes import THEMES, THEME_ORDER
from make.draw import HEAD, SS, Sheet, UI, UI_MED, rgba, save

U = 160.0          # nominal drawing units per sticker
LONG_EDGE = 512
SHEET_W, SHEET_H = 2400, 3200
SHEET_COLS, SHEET_ROWS = 6, 9


class Pal:
    def __init__(self, theme):
        self.accent = rgba(theme.accent)
        self.tint = rgba(theme.tint)
        self.high = rgba(theme.highlight)
        self.ink = rgba(theme.ink)
        self.muted = rgba(theme.ink_muted)
        self.surface = rgba(theme.surface)
        self.canvas = rgba(theme.canvas)
        self.hair = rgba(theme.hairline)


# ------------------------------------------------------------------ set 01
def numerals(p):
    out = []
    for n in range(1, 32):
        s = Sheet(U, U)
        s.ellipse((14, 14, U - 14, U - 14), fill=p.accent)
        s.text((U / 2, U / 2 + 2), str(n), UI, 62, p.canvas)
        out.append((f"circle-{n:02d}", s))

        s = Sheet(U, U)
        s.rrect((16, 16, U - 16, U - 16), 6, fill=p.tint, outline=p.accent, width=2)
        s.text((U / 2, U / 2 + 2), str(n), UI, 58, p.accent)
        out.append((f"square-{n:02d}", s))

        s = Sheet(U, U)
        s.text((U / 2, U / 2), str(n), HEAD, 92, p.accent)
        s.line([(U * 0.28, U * 0.78), (U * 0.72, U * 0.78)], p.high, 3)
        out.append((f"serif-{n:02d}", s))
    return out


# ------------------------------------------------------------------ set 02
DAYS = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]


def weekdays(p):
    out = []
    for d in DAYS:
        s = Sheet(U * 1.5, U * 0.62)
        s.rrect((2, 2, U * 1.5 - 2, U * 0.62 - 2), 6, fill=p.accent)
        s.text((U * 0.75, U * 0.31), d, UI, 34, p.canvas)
        out.append((f"chip-{d.lower()}", s))

        s = Sheet(U * 1.5, U * 0.62)
        s.rrect((2, 2, U * 1.5 - 2, U * 0.62 - 2), 6, fill=p.tint, outline=p.accent, width=2)
        s.text((U * 0.75, U * 0.31), d, UI, 34, p.accent)
        out.append((f"outline-{d.lower()}", s))
    return out


# ------------------------------------------------------------------ set 03
MONTHS_U = ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE",
            "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"]


def banners(p):
    out = []
    for i, m in enumerate(MONTHS_U):
        w, h = U * 3.2, U * 0.8
        s = Sheet(w, h)
        s.polygon([(0, 0), (w, 0), (w - 26, h / 2), (w, h), (0, h), (26, h / 2)], fill=p.accent)
        s.text((w / 2, h / 2), m, UI, 36, p.canvas)
        s.line([(w * 0.5 - 40, h - 12), (w * 0.5 + 40, h - 12)], p.tint, 3)
        out.append((f"ribbon-{i + 1:02d}", s))
    return out


# ------------------------------------------------------------------ set 04
def priority_flags(p):
    labels = [("high", p.high), ("medium", p.accent), ("low", p.muted),
              ("urgent", p.high), ("waiting", p.muted), ("done", p.accent)]
    out = []
    for name, col in labels:
        w, h = U * 1.9, U * 0.6
        s = Sheet(w, h)
        s.polygon([(0, 0), (w - 22, 0), (w, h / 2), (w - 22, h), (0, h)], fill=col)
        s.text(((w - 22) / 2, h / 2), name.upper(), UI, 26, p.canvas)
        out.append((f"flag-{name}", s))
    return out


# ------------------------------------------------------------------ set 05
def moods(p):
    """Geometric faces: a ring, square eyes, a polyline mouth."""
    specs = [
        ("steady", [(50, 100), (110, 100)], "sq"),
        ("bright", [(46, 96), (80, 116), (114, 96)], "sq"),
        ("low", [(46, 112), (80, 94), (114, 112)], "sq"),
        ("flat", [(46, 104), (114, 104)], "ln"),
        ("anxious", [(46, 104), (63, 112), (80, 100), (97, 112), (114, 104)], "sq"),
        ("wired", [(46, 100), (114, 100)], "dot"),
        ("tired", [(46, 106), (80, 100), (114, 106)], "ln"),
        ("calm", [(50, 102), (110, 102)], "arc"),
        ("angry", [(46, 108), (114, 108)], "brow"),
        ("proud", [(44, 98), (80, 118), (116, 98)], "star"),
    ]
    out = []
    for name, mouth, eyes in specs:
        s = Sheet(U, U)
        s.ellipse((10, 10, U - 10, U - 10), outline=p.accent, width=4)
        ey = 66
        if eyes == "sq":
            s.rect((54, ey - 6, 64, ey + 4), fill=p.accent)
            s.rect((96, ey - 6, 106, ey + 4), fill=p.accent)
        elif eyes == "ln":
            s.line([(52, ey), (66, ey)], p.accent, 4)
            s.line([(94, ey), (108, ey)], p.accent, 4)
        elif eyes == "dot":
            s.ellipse((54, ey - 5, 64, ey + 5), fill=p.accent)
            s.ellipse((96, ey - 5, 106, ey + 5), fill=p.accent)
        elif eyes == "arc":
            s.arc((50, ey - 12, 68, ey + 8), 200, 340, p.accent, 4)
            s.arc((92, ey - 12, 110, ey + 8), 200, 340, p.accent, 4)
        elif eyes == "brow":
            s.line([(50, ey - 8), (68, ey)], p.accent, 4)
            s.line([(110, ey - 8), (92, ey)], p.accent, 4)
        else:
            for cx in (59, 101):
                for a in range(4):
                    t = math.radians(a * 45)
                    s.line([(cx - 8 * math.cos(t), ey - 8 * math.sin(t)),
                            (cx + 8 * math.cos(t), ey + 8 * math.sin(t))], p.accent, 3)
        s.line(mouth, p.high if name in ("bright", "proud") else p.accent, 4, joint="curve")
        out.append((f"face-{name}", s))
    return out


# ------------------------------------------------------------------ set 06
def habits(p):
    out = []

    def new():
        s = Sheet(U, U)
        s.rrect((6, 6, U - 6, U - 6), 6, fill=p.tint)
        return s

    c = p.accent
    s = new(); s.polygon([(80, 32), (116, 88), (44, 88)], fill=c); s.ellipse((44, 62, 116, 128), fill=c); out.append(("water", s))
    s = new(); s.ellipse((40, 34, 116, 110), fill=c); s.ellipse((62, 22, 138, 98), fill=p.tint); out.append(("sleep", s))
    s = new()
    for k in range(3):
        s.line([(48 + k * 16, 52), (72 + k * 16, 80), (48 + k * 16, 108)], c, 6, joint="curve")
    out.append(("run", s))
    s = new(); s.polygon([(34, 52), (78, 44), (78, 116), (34, 108)], outline=c, fill=c)
    s.polygon([(126, 52), (82, 44), (82, 116), (126, 108)], outline=c, fill=c); out.append(("read", s))
    s = new(); s.ellipse((62, 34, 98, 70), fill=c); s.arc((36, 66, 124, 132), 200, 340, c, 7); out.append(("meditate", s))
    s = new(); s.arc((34, 44, 126, 136), 180, 360, c, 7); s.line([(80, 88), (80, 42)], c, 7); out.append(("stretch", s))
    s = new(); s.rrect((52, 34, 108, 126), 26, fill=c); s.line([(52, 80), (108, 80)], p.tint, 5); out.append(("vitamin", s))
    s = new()
    for k in range(3):
        s.rrect((44 + k * 8, 100 - k * 26, 76 + k * 8, 118 - k * 26), 4, fill=c)
    out.append(("steps", s))
    s = new(); s.rect((60, 74, 100, 86), fill=c); s.rrect((42, 62, 58, 98), 4, fill=c); s.rrect((102, 62, 118, 98), 4, fill=c); out.append(("gym", s))
    s = new(); s.ellipse((30, 74, 78, 122), outline=c, width=6); s.ellipse((82, 74, 130, 122), outline=c, width=6); s.line([(54, 98), (76, 52), (104, 98)], c, 5, joint="curve"); out.append(("cycle", s))
    s = new(); s.line([(56, 44), (92, 80), (56, 116)], c, 7, joint="curve"); out.append(("walk", s))
    s = new(); s.rrect((44, 34, 116, 126), 5, outline=c, width=5)
    for k in range(4):
        s.line([(58, 56 + k * 18), (102, 56 + k * 18)], c, 4)
    out.append(("journal", s))
    s = new(); s.polygon([(80, 40), (128, 66), (80, 92), (32, 66)], fill=c); s.line([(104, 78), (104, 112)], c, 5); out.append(("study", s))
    s = new(); s.polygon([(46, 52), (114, 52), (104, 126), (56, 126)], fill=c); s.rect((40, 40, 120, 52), fill=c); out.append(("clean", s))
    s = new(); s.ellipse((36, 56, 112, 124), outline=c, width=6); s.rrect((110, 82, 134, 92), 4, fill=c); out.append(("cook", s))
    s = new()
    for k in range(3):
        s.ellipse((44, 96 - k * 24, 116, 122 - k * 24), outline=c, width=5)
    out.append(("save", s))
    return out


# ------------------------------------------------------------------ set 07
def weather(p):
    c, t = p.accent, p.tint
    out = []

    def new():
        return Sheet(U, U)

    def cloud(s, dy=0, col=None):
        col = col or c
        s.ellipse((34, 58 + dy, 84, 106 + dy), fill=col)
        s.ellipse((62, 44 + dy, 122, 104 + dy), fill=col)
        s.rrect((36, 82 + dy, 122, 106 + dy), 12, fill=col)

    s = new(); s.ellipse((54, 54, 106, 106), fill=c)
    for k in range(8):
        a = math.radians(k * 45)
        s.line([(80 + 36 * math.cos(a), 80 + 36 * math.sin(a)),
                (80 + 52 * math.cos(a), 80 + 52 * math.sin(a))], c, 5)
    out.append(("sun", s))
    s = new(); cloud(s); out.append(("cloud", s))
    s = new(); s.ellipse((78, 32, 122, 76), fill=t); cloud(s, 10); out.append(("part-cloud", s))
    s = new(); cloud(s, -14)
    for k in range(3):
        s.line([(56 + k * 24, 104), (48 + k * 24, 130)], t, 5)
    out.append(("rain", s))
    s = new(); cloud(s, -18)
    for k in range(4):
        s.line([(48 + k * 22, 100), (40 + k * 22, 136)], c, 5)
    out.append(("heavy-rain", s))
    s = new(); cloud(s, -18); s.polygon([(84, 100), (66, 130), (80, 130), (68, 150),
                                         (98, 118), (84, 118)], fill=p.high)
    out.append(("storm", s))
    s = new()
    for k in range(3):
        a = math.radians(k * 60)
        s.line([(80 - 46 * math.cos(a), 80 - 46 * math.sin(a)),
                (80 + 46 * math.cos(a), 80 + 46 * math.sin(a))], c, 5)
    out.append(("snow", s))
    s = new()
    for k in range(4):
        s.line([(30 + (k % 2) * 12, 50 + k * 20), (126 - (k % 2) * 14, 50 + k * 20)], c, 6)
    out.append(("fog", s))
    s = new()
    s.line([(30, 62), (108, 62)], c, 6); s.arc((92, 44, 130, 82), 90, 300, c, 6)
    s.line([(30, 100), (94, 100)], c, 6); s.arc((80, 84, 112, 118), 90, 300, c, 6)
    out.append(("wind", s))
    s = new(); s.ellipse((38, 30, 118, 110), fill=c); s.ellipse((62, 16, 142, 96), fill=(0, 0, 0, 0))
    s.ellipse((30, 116, 44, 130), fill=t); out.append(("night", s))
    s = new(); s.rrect((70, 26, 90, 108), 10, outline=c, width=5); s.ellipse((60, 98, 100, 138), fill=p.high)
    s.rect((76, 56, 84, 106), fill=p.high); out.append(("hot", s))
    s = new(); s.rrect((70, 26, 90, 108), 10, outline=c, width=5); s.ellipse((60, 98, 100, 138), fill=c)
    s.rect((76, 84, 84, 106), fill=c); out.append(("cold", s))
    return out


# ------------------------------------------------------------------ set 08
def checkboxes(p):
    out = []

    def box(fill=None):
        s = Sheet(U, U)
        s.rrect((16, 16, U - 16, U - 16), 6, fill=fill, outline=p.accent, width=5)
        return s

    s = box(); out.append(("empty", s))
    s = box(p.accent); s.line([(48, 82), (70, 104), (114, 56)], p.canvas, 9, joint="curve"); out.append(("ticked", s))
    s = box(); s.line([(52, 52), (108, 108)], p.accent, 8); s.line([(108, 52), (52, 108)], p.accent, 8); out.append(("crossed", s))
    s = box(); s.rrect((32, 32, 128, 128), 3, fill=p.tint); s.rect((32, 80, 128, 128), fill=p.accent); out.append(("half", s))
    s = box(); s.ellipse((58, 58, 102, 102), fill=p.accent); out.append(("dot", s))
    s = box(); s.line([(46, 80), (114, 80)], p.muted, 8); out.append(("skipped", s))
    s = box()
    pts = []
    for k in range(10):
        a = math.radians(-90 + k * 36)
        r = 42 if k % 2 == 0 else 18
        pts.append((80 + r * math.cos(a), 80 + r * math.sin(a)))
    s.polygon(pts, fill=p.high); out.append(("starred", s))
    s = box(); s.line([(46, 80), (108, 80)], p.accent, 8); s.polygon([(96, 62), (122, 80), (96, 98)], fill=p.accent)
    out.append(("moved", s))
    return out


# ------------------------------------------------------------------ set 09
def washi(p):
    out = []
    W, H = U * 4.4, U * 0.5
    variants = [
        ("solid", lambda s: s.rect((0, 0, W, H), fill=p.accent)),
        ("tint", lambda s: s.rect((0, 0, W, H), fill=p.tint)),
        ("rule", lambda s: [s.rect((0, 0, W, H), fill=p.tint),
                            s.line([(0, H / 2), (W, H / 2)], p.accent, 3)]),
        ("stripe", lambda s: [s.rect((0, 0, W, H), fill=p.tint)] +
                             [s.line([(k * 22 - 20, H), (k * 22, 0)], p.accent, 4)
                              for k in range(int(W / 22) + 2)]),
        ("dots", lambda s: [s.rect((0, 0, W, H), fill=p.tint)] +
                           [s.ellipse((k * 26 + 8, H / 2 - 5, k * 26 + 18, H / 2 + 5),
                                      fill=p.accent) for k in range(int(W / 26))]),
        ("grid", lambda s: [s.rect((0, 0, W, H), fill=p.tint)] +
                           [s.line([(k * 18, 0), (k * 18, H)], p.accent, 2)
                            for k in range(int(W / 18) + 1)] +
                           [s.line([(0, H / 2), (W, H / 2)], p.accent, 2)]),
        ("double", lambda s: [s.rect((0, 0, W, H), fill=p.canvas),
                              s.line([(0, 8), (W, 8)], p.accent, 5),
                              s.line([(0, H - 8), (W, H - 8)], p.accent, 5)]),
        ("highlight", lambda s: s.rect((0, 0, W, H), fill=p.high)),
        ("dash", lambda s: [s.rect((0, 0, W, H), fill=p.tint)] +
                           [s.rect((k * 34, H / 2 - 3, k * 34 + 20, H / 2 + 3), fill=p.accent)
                            for k in range(int(W / 34))]),
        ("chevron", lambda s: [s.rect((0, 0, W, H), fill=p.tint)] +
                              [s.line([(k * 26, H - 6), (k * 26 + 13, 6), (k * 26 + 26, H - 6)],
                                      p.accent, 3) for k in range(int(W / 26))]),
    ]
    for name, fn in variants:
        inner = Sheet(W, H)
        fn(inner)
        out.append((f"tape-{name}", _round_ends(inner, W, H, 5)))
    return out


def _round_ends(sheet, w, h, r):
    """Soften the corners so a tape strip is never a fully opaque rectangle."""
    from PIL import Image, ImageDraw
    from make.draw import SS
    mask = Image.new("L", sheet.img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w * SS - 1, h * SS - 1],
                                           radius=r * SS, fill=255)
    out = Sheet(w, h)
    out.img.paste(sheet.img, (0, 0), Image.composite(sheet.img.split()[3],
                                                     Image.new("L", mask.size, 0), mask))
    return out


# ------------------------------------------------------------------ set 10
def arrows(p):
    out = []
    c = p.accent

    def new(w=U, h=U):
        return Sheet(w, h)

    s = new(); s.line([(20, 80), (128, 80)], c, 7); s.polygon([(112, 58), (146, 80), (112, 102)], fill=c); out.append(("right", s))
    s = new(); s.line([(140, 80), (32, 80)], c, 7); s.polygon([(48, 58), (14, 80), (48, 102)], fill=c); out.append(("left", s))
    s = new(); s.line([(80, 140), (80, 32)], c, 7); s.polygon([(58, 48), (80, 14), (102, 48)], fill=c); out.append(("up", s))
    s = new(); s.line([(80, 20), (80, 128)], c, 7); s.polygon([(58, 112), (80, 146), (102, 112)], fill=c); out.append(("down", s))
    s = new(); s.line([(24, 124), (124, 36)], c, 7); s.polygon([(96, 24), (140, 22), (136, 66)], fill=c); out.append(("up-right", s))
    s = new(); s.arc((20, 20, 140, 140), 120, 330, c, 7); s.polygon([(120, 20), (150, 46), (112, 58)], fill=c); out.append(("curve", s))
    s = new(); s.line([(24, 60), (110, 60)], c, 6); s.polygon([(98, 42), (132, 60), (98, 78)], fill=c)
    s.line([(136, 108), (50, 108)], c, 6); s.polygon([(62, 90), (28, 108), (62, 126)], fill=c); out.append(("both", s))
    W = U * 3.6
    s = new(W, U * 0.36); s.line([(0, 28), (W, 28)], c, 4); out.append(("divider-rule", s))
    s = new(W, U * 0.5)
    s.line([(0, 40), (W / 2 - 26, 40)], c, 3); s.line([(W / 2 + 26, 40), (W, 40)], c, 3)
    s.ellipse((W / 2 - 12, 28, W / 2 + 12, 52), fill=c); out.append(("divider-dot", s))
    s = new(W, U * 0.5)
    for k in range(int(W / 30)):
        s.line([(k * 30, 40), (k * 30 + 16, 40)], c, 4)
    out.append(("divider-dash", s))
    s = new(W, U * 0.6)
    s.line([(0, 20), (W, 20)], c, 3); s.line([(0, 40), (W, 40)], p.tint, 3); out.append(("divider-double", s))
    s = new(W, U * 0.7)
    for k in range(int(W / 24)):
        s.line([(k * 24, 46), (k * 24 + 12, 18), (k * 24 + 24, 46)], c, 3)
    out.append(("divider-zigzag", s))
    s = new(W, U * 0.7)
    for k in range(int(W / 40)):
        s.arc((k * 40, 12, k * 40 + 40, 60), 180, 360, c, 3)
    out.append(("divider-arc", s))
    s = new(); s.polygon([(30, 80), (72, 38), (72, 62), (130, 62), (130, 98), (72, 98), (72, 122)], fill=c)
    out.append(("block-left", s))
    return out


# ------------------------------------------------------------------ set 11
def labels(p):
    out = []
    W, H = U * 2.6, U * 0.86
    variants = [
        ("plain", p.surface, p.hair, 6),
        ("tint", p.tint, None, 6),
        ("outline", None, p.accent, 6),
        ("solid", p.accent, None, 6),
        ("square", p.surface, p.accent, 0),
        ("rounded", p.tint, p.accent, 6),
    ]
    for name, fill, outline, r in variants:
        s = Sheet(W, H)
        if r:
            s.rrect((3, 3, W - 3, H - 3), r, fill=fill, outline=outline, width=3)
        else:
            s.rect((3, 3, W - 3, H - 3), fill=fill, outline=outline, width=3)
        line_col = p.canvas if name == "solid" else p.hair
        for k in range(3):
            s.line([(20, 34 + k * 24), (W - 20, 34 + k * 24)], line_col, 2)
        out.append((f"box-{name}", s))

    s = Sheet(W, H); s.polygon([(0, H / 2), (30, 4), (W - 4, 4), (W - 4, H - 4), (30, H - 4)],
                               fill=p.tint, outline=p.accent, width=3)
    s.ellipse((18, H / 2 - 6, 30, H / 2 + 6), fill=p.accent); out.append(("box-tag", s))
    s = Sheet(W, H); s.rrect((3, 3, W - 3, H - 3), 6, fill=p.surface, outline=p.hair, width=3)
    s.rect((3, 3, 16, H - 3), fill=p.accent); out.append(("box-spine", s))
    s = Sheet(W, H); s.rrect((3, 3, W - 3, H - 3), 6, fill=p.surface, outline=p.hair, width=3)
    s.rect((3, 3, W - 3, 18), fill=p.accent); out.append(("box-header", s))
    s = Sheet(W, H); s.rrect((3, 3, W - 3, H - 3), 6, fill=p.surface, outline=p.hair, width=3)
    s.rect((3, H - 12, W - 3, H - 3), fill=p.high); out.append(("box-underline", s))
    return out


# ------------------------------------------------------------------ set 12
def badges(p):
    out = []
    words = ["DONE", "WIN", "STREAK", "GOAL", "PAID", "SENT", "BOOKED", "READ", "SAVED", "START"]
    for i, wd in enumerate(words):
        s = Sheet(U * 1.7, U * 1.7)
        cx = cy = U * 0.85
        if i % 3 == 0:
            n = 12
            pts = []
            for k in range(n * 2):
                a = math.radians(k * 180.0 / n - 90)
                r = 62 if k % 2 == 0 else 52
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            s.polygon(pts, fill=p.accent)
        elif i % 3 == 1:
            s.ellipse((cx - 62, cy - 62, cx + 62, cy + 62), fill=p.accent)
            s.ellipse((cx - 50, cy - 50, cx + 50, cy + 50), outline=p.tint, width=3)
        else:
            pts = [(cx + 62 * math.cos(math.radians(k * 60)),
                    cy + 62 * math.sin(math.radians(k * 60))) for k in range(6)]
            s.polygon(pts, fill=p.accent)
        s.text((cx, cy), wd, UI, 24, p.canvas)
        out.append((f"badge-{wd.lower()}", s))
    return out


SETS = [
    ("numeral", numerals), ("weekday", weekdays), ("banner", banners),
    ("priority", priority_flags), ("mood", moods), ("habit", habits),
    ("weather", weather), ("checkbox", checkboxes), ("washi", washi),
    ("arrow", arrows), ("label", labels), ("badge", badges),
]


def build(out_dir, themes=None, sheets=True, log=print):
    themes = themes or THEME_ORDER
    os.makedirs(out_dir, exist_ok=True)
    total = 0
    made = {}
    for tkey in themes:
        theme = THEMES[tkey]
        p = Pal(theme)
        per_theme = []
        for set_name, fn in SETS:
            for name, sheet in fn(p):
                img = sheet.finish(long_edge=LONG_EDGE, pad=4)
                if img is None:
                    continue
                path = os.path.join(out_dir, f"sticker_{set_name}_{name}_{tkey}.png")
                save(img, path)
                per_theme.append((set_name, name, img))
                total += 1
        made[tkey] = per_theme
        log(f"  {theme.name:9s} {len(per_theme):4d} stickers")

    n_sheets = 0
    if sheets:
        for tkey, items in made.items():
            theme = THEMES[tkey]
            per = SHEET_COLS * SHEET_ROWS
            chunks = [items[i:i + per] for i in range(0, len(items), per)]
            while len(chunks) < 4:
                chunks.append([])
            chunks = chunks[:4]
            for si, chunk in enumerate(chunks, start=1):
                _sheet_png(chunk, theme, os.path.join(
                    out_dir, f"sheet_{tkey}_{si:02d}.png"), si)
                n_sheets += 1
    return total, n_sheets


def _sheet_png(items, theme, path, n):
    from make.draw import font as _f
    from PIL import ImageDraw
    bg = Image.new("RGBA", (SHEET_W, SHEET_H), rgba(theme.canvas))
    d = ImageDraw.Draw(bg)
    pad = 90
    head = 150
    cw = (SHEET_W - pad * 2) / SHEET_COLS
    ch = (SHEET_H - pad - head - pad) / SHEET_ROWS
    d.text((pad, 72), f"{theme.name.upper()} · STICKER SHEET {n:02d}",
           font=_f(UI, 40), fill=rgba(theme.accent))
    d.line([(pad, head - 22), (SHEET_W - pad, head - 22)], fill=rgba(theme.hairline), width=3)
    for i, (_, _, img) in enumerate(items):
        c, r = i % SHEET_COLS, i // SHEET_COLS
        box_w, box_h = cw * 0.84, ch * 0.72
        sc = min(box_w / img.width, box_h / img.height)
        im = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.LANCZOS)
        x = int(pad + c * cw + (cw - im.width) / 2)
        y = int(head + r * ch + (ch - im.height) / 2)
        bg.alpha_composite(im, (x, y))
    d.text((pad, SHEET_H - 58), "Generated artwork — geometric primitives only.",
           font=_f(UI_MED, 30), fill=rgba(theme.ink_muted))
    save(bg, path)

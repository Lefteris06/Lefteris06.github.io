"""Shared Pillow helpers: supersampled drawing, trimming, colour handling."""
import os

from PIL import Image, ImageDraw, ImageFont

from config.typography import FONT_DIR

SS = 4  # supersample factor


def rgba(hex_or_tuple, alpha=255):
    if isinstance(hex_or_tuple, str):
        s = hex_or_tuple.lstrip("#")
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), alpha)
    r, g, b = hex_or_tuple[:3]
    return (int(r), int(g), int(b), alpha)


_FONTS = {}


def font(name, size):
    key = (name, int(size))
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), int(size))
    return _FONTS[key]


UI = "Inter-SemiBold.ttf"
UI_MED = "Inter-Medium.ttf"
HEAD = "Fraunces-Light.ttf"


class Sheet:
    """A transparent supersampled canvas you draw on in final-size units."""

    def __init__(self, w, h, bg=None):
        self.w, self.h = int(w), int(h)
        self.img = Image.new("RGBA", (self.w * SS, self.h * SS),
                             rgba(bg) if bg else (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def _s(self, v):
        return v * SS

    def rrect(self, box, r, fill=None, outline=None, width=1.0):
        x0, y0, x1, y1 = [v * SS for v in box]
        self.d.rounded_rectangle([x0, y0, x1, y1], radius=r * SS, fill=fill,
                                 outline=outline, width=max(1, int(width * SS)))

    def rect(self, box, fill=None, outline=None, width=1.0):
        x0, y0, x1, y1 = [v * SS for v in box]
        self.d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline,
                         width=max(1, int(width * SS)))

    def ellipse(self, box, fill=None, outline=None, width=1.0):
        x0, y0, x1, y1 = [v * SS for v in box]
        self.d.ellipse([x0, y0, x1, y1], fill=fill, outline=outline,
                       width=max(1, int(width * SS)))

    def arc(self, box, a0, a1, fill, width=1.0):
        x0, y0, x1, y1 = [v * SS for v in box]
        self.d.arc([x0, y0, x1, y1], a0, a1, fill=fill, width=max(1, int(width * SS)))

    def line(self, pts, fill, width=1.0, joint=None):
        self.d.line([(p[0] * SS, p[1] * SS) for p in pts], fill=fill,
                    width=max(1, int(width * SS)), joint=joint)

    def polygon(self, pts, fill=None, outline=None, width=1.0):
        p = [(x * SS, y * SS) for x, y in pts]
        self.d.polygon(p, fill=fill, outline=outline)
        if outline and width > 1:
            self.d.line(p + [p[0]], fill=outline, width=max(1, int(width * SS)), joint="curve")

    def text(self, xy, s, fname, size, fill, anchor="mm"):
        self.d.text((xy[0] * SS, xy[1] * SS), s, font=font(fname, size * SS),
                    fill=fill, anchor=anchor)

    def measure(self, s, fname, size):
        bb = self.d.textbbox((0, 0), s, font=font(fname, size * SS))
        return (bb[2] - bb[0]) / SS, (bb[3] - bb[1]) / SS

    # --------------------------------------------------------------- output
    def finish(self, long_edge=None, pad=4, trim=True):
        img = self.img
        if trim:
            bb = img.getbbox()
            if bb is None:
                return None
            p = pad * SS
            bb = (max(0, bb[0] - p), max(0, bb[1] - p),
                  min(img.width, bb[2] + p), min(img.height, bb[3] + p))
            img = img.crop(bb)
        if long_edge:
            scale = long_edge / float(max(img.width, img.height))
        else:
            scale = 1.0 / SS
        nw, nh = max(1, round(img.width * scale)), max(1, round(img.height * scale))
        return img.resize((nw, nh), Image.LANCZOS)


def save(img, path, dpi=(300, 300)):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, "PNG", dpi=dpi, optimize=True)

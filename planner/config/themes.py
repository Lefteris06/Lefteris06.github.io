"""Six shipped palettes. Only Accent / Accent-tint / Highlight vary."""
from dataclasses import dataclass


def hx(s: str):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def hx255(s: str):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


CANVAS = "#F4F5F6"
SURFACE = "#FFFFFF"
INK = "#1C1F24"
INK_MUTED = "#6B7280"
HAIRLINE = "#DDE1E5"


@dataclass(frozen=True)
class Theme:
    key: str
    name: str
    accent: str
    tint: str
    highlight: str

    canvas: str = CANVAS
    surface: str = SURFACE
    ink: str = INK
    ink_muted: str = INK_MUTED
    hairline: str = HAIRLINE

    # convenience: reportlab wants 0..1 floats
    @property
    def c_canvas(self): return hx(self.canvas)
    @property
    def c_surface(self): return hx(self.surface)
    @property
    def c_ink(self): return hx(self.ink)
    @property
    def c_muted(self): return hx(self.ink_muted)
    @property
    def c_hair(self): return hx(self.hairline)
    @property
    def c_accent(self): return hx(self.accent)
    @property
    def c_tint(self): return hx(self.tint)
    @property
    def c_high(self): return hx(self.highlight)


THEMES = {
    "slate":    Theme("slate",    "Slate",    "#2F4858", "#E3E9ED", "#C97B5A"),
    "fern":     Theme("fern",     "Fern",     "#3E5641", "#E4EAE3", "#B08968"),
    "ink":      Theme("ink",      "Ink",      "#1F3A5F", "#E2E8F0", "#C08552"),
    "plum":     Theme("plum",     "Plum",     "#4A3A52", "#EAE4EC", "#A97B8C"),
    "harbour":  Theme("harbour",  "Harbour",  "#1E5F6B", "#DEEAEC", "#D08C60"),
    "graphite": Theme("graphite", "Graphite", "#2B2B2B", "#E8E8E8", "#7A7A7A"),
}

THEME_ORDER = ["slate", "fern", "ink", "plum", "harbour", "graphite"]

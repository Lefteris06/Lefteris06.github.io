"""Parametric page geometry.

Two shipped page formats:
  * landscape  1024 x 768 pt  (4:3, the tablet-native format)
  * a5         839.06 x 1190.55 pt  (true A5 proportion 1:sqrt(2), 2x point scale
               so on-screen type stays legible; prints to A5 paper scale-to-fit)

Tab geometry is a deliberate point of difference:
  primary category tabs run down the LEFT edge, the month strip along the BOTTOM.
"""
from dataclasses import dataclass, field
from typing import List

from .typography import SCALE

LEFT_TABS = [
    ("HOME",  "index"),
    ("PLAN",  "div:plan"),
    ("LIFE",  "div:life"),
    ("BODY",  "div:body"),
    ("MIND",  "div:mind"),
    ("WORK",  "div:work"),
    ("MONEY", "div:money"),
]

MONTH_ABBR = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
              "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

BOTTOM_CELLS = [(m, f"month:{i + 1}") for i, m in enumerate(MONTH_ABBR)] + \
               [("NOTES", "note:wide-lined"), ("INDEX", "index")]

HAIRLINE_W = 0.4
MAX_RADIUS = 6.0


@dataclass
class PageSpec:
    key: str
    width: float
    height: float
    tab_w: float
    bottom_h: float
    margin: float
    gutter: float
    type_factor: float
    write_pitch: float = 28.0
    cols: int = 8
    gap: float = 14.0
    index_columns: int = 7

    # --- derived content box -------------------------------------------------
    @property
    def x0(self): return self.tab_w + self.margin

    @property
    def x1(self): return self.width - self.margin

    @property
    def y0(self): return self.bottom_h + self.margin * 0.6

    @property
    def y1(self): return self.height - self.margin

    @property
    def cw(self): return self.x1 - self.x0

    @property
    def ch(self): return self.y1 - self.y0

    @property
    def col_w(self):
        return (self.cw - (self.cols - 1) * self.gap) / self.cols

    def col_x(self, i):
        return self.x0 + i * (self.col_w + self.gap)

    def span(self, i, n):
        """(x, width) of an n-column span starting at column i."""
        return self.col_x(i), n * self.col_w + (n - 1) * self.gap

    def t(self, name):
        """Type size for this page format."""
        return SCALE[name] * self.type_factor

    # --- chrome geometry -----------------------------------------------------
    @property
    def tab_area_y0(self): return self.bottom_h

    @property
    def tab_area_y1(self): return self.height

    @property
    def tab_h(self):
        return (self.tab_area_y1 - self.tab_area_y0) / len(LEFT_TABS)

    def tab_rect(self, i):
        """Left tab i, counted from the top."""
        h = self.tab_h
        y1 = self.tab_area_y1 - i * h
        return (0.0, y1 - h, self.tab_w, h)

    @property
    def bottom_cell_w(self):
        return (self.width - self.tab_w) / len(BOTTOM_CELLS)

    def bottom_rect(self, i):
        w = self.bottom_cell_w
        return (self.tab_w + i * w, 0.0, w, self.bottom_h)


LANDSCAPE = PageSpec(
    key="landscape", width=1024.0, height=768.0,
    tab_w=30.0, bottom_h=26.0, margin=34.0, gutter=22.0,
    type_factor=1.0, write_pitch=28.0, index_columns=7,
)

# A5 proportion (1 : 1.41421), rendered at 2x point scale.
A5 = PageSpec(
    key="a5", width=839.06, height=1190.55,
    tab_w=27.0, bottom_h=24.0, margin=30.0, gutter=20.0,
    type_factor=0.92, write_pitch=26.0, index_columns=4,
)

FORMATS = {"landscape": LANDSCAPE, "a5": A5}

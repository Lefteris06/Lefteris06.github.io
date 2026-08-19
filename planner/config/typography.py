"""Font registration and the type scale.

Fonts are OFL statics instanced from the upstream variable fonts:
  Inter    (SIL OFL 1.1) - UI, labels, body, tabular figures frozen on
  Fraunces (SIL OFL 1.1) - headings and covers
ReportLab subsets embedded TrueType fonts automatically.
"""
import os
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")

FACES = {
    "ui":      "Inter-Regular.ttf",
    "ui-med":  "Inter-Medium.ttf",
    "ui-semi": "Inter-SemiBold.ttf",
    "head":    "Fraunces-Light.ttf",
    "head-rg": "Fraunces-Regular.ttf",
}
PS_NAMES = {
    "ui": "PS-Inter-Regular",
    "ui-med": "PS-Inter-Medium",
    "ui-semi": "PS-Inter-SemiBold",
    "head": "PS-Fraunces-Light",
    "head-rg": "PS-Fraunces-Regular",
}

_registered = False


def register_fonts():
    global _registered
    if _registered:
        return PS_NAMES
    for key, fn in FACES.items():
        path = os.path.join(FONT_DIR, fn)
        if not os.path.exists(path):
            raise FileNotFoundError(f"missing font {path} - run tools/fetch_fonts.py")
        pdfmetrics.registerFont(TTFont(PS_NAMES[key], path))
    _registered = True
    return PS_NAMES


# Base scale in points, at 1024pt page width.
SCALE = {"display": 34, "h1": 22, "h2": 15, "body": 11, "small": 9, "label": 7.5}

# ALL CAPS is used for section labels only.
LABEL_TRACKING = 0.08   # +8%
DISPLAY_TRACKING = -0.01  # -1%

"""The 30 note-taking layouts.

Each is a full-bleed writing surface with a single title field. Custom sections
link into contiguous windows of this block (see pages/sections.py), which is why
the block is ordered from the most general layouts to the most specialised.
"""

NOTES = [
    ("wide-lined",      "Wide Lined",       dict(t="lines", n=22)),
    ("narrow-lined",    "Narrow Lined",     dict(t="lines", n=34)),
    ("margin-lined",    "Margin Lined",     dict(t="lines", n=28, margin=True)),
    ("margin-wide",     "Margin Wide",      dict(t="lines", n=18, margin=True)),
    ("titled-lined",    "Titled Lined",     dict(t="lines", n=24)),
    ("dot-small",       "Dot Small",        dict(t="dots", pitch=9)),
    ("dot-medium",      "Dot Medium",       dict(t="dots", pitch=14)),
    ("dot-large",       "Dot Large",        dict(t="dots", pitch=20)),
    ("grid-small",      "Grid Small",       dict(t="grid", pitch=9)),
    ("grid-medium",     "Grid Medium",      dict(t="grid", pitch=14)),
    ("grid-large",      "Grid Large",       dict(t="grid", pitch=20)),
    ("graph-small",     "Graph Small",      dict(t="graph", pitch=8)),
    ("graph-large",     "Graph Large",      dict(t="graph", pitch=13)),
    ("blank",           "Blank",            dict(t="blank")),
    ("cornell-lined",   "Cornell Lined",    dict(t="cornell", kind="lines")),
    ("cornell-grid",    "Cornell Grid",     dict(t="cornell", kind="grid")),
    ("cornell-dot",     "Cornell Dot",      dict(t="cornell", kind="dot")),
    ("cornell-blank",   "Cornell Blank",    dict(t="cornell", kind="blank")),
    ("box-4",           "4-Box",            dict(t="boxes", cols=2, rows=2, fill_label="", inner_lines=True)),
    ("box-6",           "6-Box",            dict(t="boxes", cols=3, rows=2, fill_label="", inner_lines=True)),
    ("box-8",           "8-Box",            dict(t="boxes", cols=4, rows=2, fill_label="", inner_lines=True)),
    ("box-12",          "12-Box",           dict(t="boxes", cols=4, rows=3, fill_label="", inner_lines=True)),
    ("checklist",       "Checklist",        dict(t="checklist", n=48, cols=2)),
    ("half-lined-dot",  "Half Lined / Half Dot",
     dict(t="split", parts=[(1, [dict(t="lines", n=22)]), (1, [dict(t="dots", pitch=14)])])),
    ("two-column",      "Two Column",       dict(t="twocol", cols=2, heads=["COLUMN ONE", "COLUMN TWO"], n=24)),
    ("table-3col",      "Three Column Table",
     dict(t="table", cols=[("Column one", .34), ("Column two", .33), ("Column three", .33)], rows=24)),
    ("table-5col",      "Five Column Table",
     dict(t="table", cols=[("One", .2), ("Two", .2), ("Three", .2), ("Four", .2), ("Five", .2)], rows=24)),
    ("timeline",        "Timeline",         dict(t="timeline", n=12, axis=.22)),
    ("storyboard",      "Storyboard",       dict(t="storyboard", cols=4, rows=3)),
    ("sketch-frame",    "Sketch Frame",     dict(t="sketch")),
]

assert len(NOTES) == 30
assert len({n[0] for n in NOTES}) == 30

# 12 custom sections, each opening onto a 20-page window of the note block.
CUSTOM_SECTIONS = [
    "Projects", "Study", "Recipes", "Clients", "Fitness", "Travel",
    "Ideas", "Meetings", "Reading", "Household", "Admin", "Free Space",
]
assert len(CUSTOM_SECTIONS) == 12
CUSTOM_WINDOW = 20


def custom_window(i):
    """The 20 note layouts a custom section opens onto (i is 0-based)."""
    start = (i * 3) % len(NOTES)
    return [NOTES[(start + k) % len(NOTES)] for k in range(CUSTOM_WINDOW)]

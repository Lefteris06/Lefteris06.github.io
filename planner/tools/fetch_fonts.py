#!/usr/bin/env python3
"""Fetch and prepare the OFL fonts this product embeds.

Both families ship upstream as variable fonts. We pin static instances so the
PDFs are byte-stable across machines, and we freeze the `tnum` feature onto the
digits (only the digits — a tabular hyphen would ruin running text) so numbers
line up in every table without any OpenType shaping at render time.

    python tools/fetch_fonts.py
"""
import os
import sys
import urllib.request

from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(HERE, "assets", "fonts")

LICENCES = {
    "OFL-inter.txt": "https://raw.githubusercontent.com/google/fonts/main/ofl/inter/OFL.txt",
    "OFL-fraunces.txt": "https://raw.githubusercontent.com/google/fonts/main/ofl/fraunces/OFL.txt",
}

SOURCES = {
    "Inter-VF.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/inter/"
                    "Inter%5Bopsz%2Cwght%5D.ttf",
    "Fraunces-VF.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/fraunces/"
                       "Fraunces%5BSOFT%2CWONK%2Copsz%2Cwght%5D.ttf",
}

INSTANCES = [
    ("Inter-VF.ttf", "Inter-Regular.ttf", {"wght": 400, "opsz": 14}, "Inter Regular", True),
    ("Inter-VF.ttf", "Inter-Medium.ttf", {"wght": 500, "opsz": 14}, "Inter Medium", True),
    ("Inter-VF.ttf", "Inter-SemiBold.ttf", {"wght": 600, "opsz": 14}, "Inter SemiBold", True),
    ("Fraunces-VF.ttf", "Fraunces-Light.ttf",
     {"wght": 300, "opsz": 72, "SOFT": 0, "WONK": 0}, "Fraunces Light", False),
    ("Fraunces-VF.ttf", "Fraunces-Regular.ttf",
     {"wght": 400, "opsz": 30, "SOFT": 0, "WONK": 0}, "Fraunces Regular", False),
]

# The glyphs whose tabular variants we actually want in the cmap. Dashes and
# maths signs are deliberately excluded: a tabular hyphen looks broken inside
# words like "Self-Care".
FREEZE = set("0123456789.,:$€£¥%")


def fetch():
    os.makedirs(FONT_DIR, exist_ok=True)
    for name, url in LICENCES.items():
        dst = os.path.join(FONT_DIR, name)
        if not os.path.exists(dst):
            print(f"  fetching {name}")
            urllib.request.urlretrieve(url, dst)
    for name, url in SOURCES.items():
        dst = os.path.join(FONT_DIR, name)
        if os.path.exists(dst):
            continue
        print(f"  fetching {name}")
        urllib.request.urlretrieve(url, dst)


def freeze_tnum(font):
    """Point the cmap at the tabular variants of FREEZE characters."""
    if "GSUB" not in font:
        return 0
    gsub = font["GSUB"].table
    lookups = set()
    for fr in gsub.FeatureList.FeatureRecord:
        if fr.FeatureTag == "tnum":
            lookups.update(fr.Feature.LookupListIndex)
    mapping = {}
    for i in sorted(lookups):
        lk = gsub.LookupList.Lookup[i]
        if lk.LookupType != 1:
            continue
        for st in lk.SubTable:
            mapping.update(st.mapping)
    if not mapping:
        return 0
    wanted = {ord(ch) for ch in FREEZE}
    n = 0
    for tbl in font["cmap"].tables:
        for cp, g in list(tbl.cmap.items()):
            if cp in wanted and g in mapping:
                tbl.cmap[cp] = mapping[g]
                n += 1
    return n


def rename(font, full):
    family, _, style = full.rpartition(" ")
    ps = full.replace(" ", "-")
    for nid, val in ((1, family), (2, style), (4, full), (6, ps), (16, family), (17, style)):
        font["name"].setName(val, nid, 3, 1, 0x409)
        font["name"].setName(val, nid, 1, 0, 0)


def main():
    fetch()
    for src, dst, loc, full, tnum in INSTANCES:
        f = TTFont(os.path.join(FONT_DIR, src))
        instancer.instantiateVariableFont(f, loc, inplace=True, updateFontNames=False,
                                          optimize=True)
        rename(f, full)
        frozen = freeze_tnum(f) if tnum else 0
        out = os.path.join(FONT_DIR, dst)
        f.save(out)
        chk = TTFont(out)
        cmap, hmtx = chk.getBestCmap(), chk["hmtx"]
        widths = sorted({hmtx[cmap[ord(str(d))]][0] for d in range(10)})
        print(f"  {dst:22s} tnum-frozen={frozen:2d} digit-widths={widths}")
        if tnum and len(widths) != 1:
            print("    WARNING: digits are not tabular", file=sys.stderr)
    for tmp in SOURCES:
        os.remove(os.path.join(FONT_DIR, tmp))
    print("fonts ready in", FONT_DIR)


if __name__ == "__main__":
    main()

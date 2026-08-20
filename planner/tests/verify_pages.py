"""Structural checks: page counts, chrome geometry, fonts."""
import os

from pypdf import PdfReader

from config.layout import BOTTOM_CELLS, FORMATS, LEFT_TABS
from pages.book import BLOCK_SPEC, manifest_block_counts


def check_page_count(path, manifest):
    r = PdfReader(path)
    n = len(r.pages)
    expected = len(manifest)
    return n == expected, f"{n} pages (expected {expected})"


def check_block_counts(manifest):
    got = manifest_block_counts(manifest)
    bad = [f"{k}: {got.get(k, 0)}!={v}" for k, v in BLOCK_SPEC.items() if got.get(k, 0) != v]
    return not bad, ("all blocks match spec" if not bad else "; ".join(bad))


def check_media_box(path, fmt):
    ps = FORMATS[fmt]
    r = PdfReader(path)
    bad = 0
    for pg in r.pages:
        b = pg.mediabox
        if abs(float(b.width) - ps.width) > 0.6 or abs(float(b.height) - ps.height) > 0.6:
            bad += 1
    return bad == 0, f"{len(r.pages) - bad}/{len(r.pages)} pages at {ps.width:.0f}x{ps.height:.0f}"


def check_fonts(path):
    """Every font embedded, subset, and no Type 3."""
    r = PdfReader(path)
    seen, problems = set(), []
    for pg in r.pages:
        res = pg.get("/Resources")
        if res is None:
            continue
        res = res.get_object()
        fonts = res.get("/Font")
        if not fonts:
            continue
        for f in fonts.get_object().values():
            f = f.get_object()
            name = str(f.get("/BaseFont", "?"))
            if name in seen:
                continue
            seen.add(name)
            if f.get("/Subtype") == "/Type3":
                problems.append(f"{name}: Type3")
                continue
            desc = f.get("/FontDescriptor")
            if desc is None and f.get("/Subtype") == "/Type0":
                df = f.get("/DescendantFonts")
                if df:
                    desc = df.get_object()[0].get_object().get("/FontDescriptor")
            if desc is None:
                problems.append(f"{name}: no descriptor")
                continue
            desc = desc.get_object()
            if not any(k in desc for k in ("/FontFile", "/FontFile2", "/FontFile3")):
                problems.append(f"{name}: not embedded")
            base = name.lstrip("/")
            if not (len(base) > 7 and base[6] == "+" and base[:6].isupper()):
                problems.append(f"{name}: not subset-tagged")
    return not problems, (f"{len(seen)} fonts embedded + subset"
                          if not problems else "; ".join(problems))


def _rects_from_links(page):
    out = []
    for a in page.get("/Annots") or []:
        a = a.get_object()
        if a.get("/Subtype") == "/Link":
            out.append([float(v) for v in a["/Rect"]])
    return out


def check_chrome(path, fmt, sample=None):
    """Every page must carry all 7 left tabs and all 14 bottom cells."""
    ps = FORMATS[fmt]
    r = PdfReader(path)
    pages = range(len(r.pages)) if sample is None else sample
    bad = []
    for i in pages:
        rects = _rects_from_links(r.pages[i])
        tabs = 0
        for t in range(len(LEFT_TABS)):
            x, y, w, h = ps.tab_rect(t)
            if any(abs(rr[0] - x) < 1 and abs(rr[1] - y) < 1 and
                   abs(rr[2] - (x + w)) < 1 and abs(rr[3] - (y + h)) < 1 for rr in rects):
                tabs += 1
        cells = 0
        for cix in range(len(BOTTOM_CELLS)):
            x, y, w, h = ps.bottom_rect(cix)
            if any(abs(rr[0] - x) < 1 and abs(rr[1] - y) < 1 and
                   abs(rr[2] - (x + w)) < 1 and abs(rr[3] - (y + h)) < 1 for rr in rects):
                cells += 1
        if tabs != len(LEFT_TABS) or cells != len(BOTTOM_CELLS):
            bad.append(f"page {i + 1}: {tabs} tabs / {cells} cells")
    return not bad, (f"{len(list(pages))} pages carry 7 tabs + 14 month cells"
                     if not bad else f"{len(bad)} pages short: " + "; ".join(bad[:5]))


def check_size(path, limit_mb=60):
    mb = os.path.getsize(path) / (1024 * 1024)
    return mb < limit_mb, f"{mb:.1f} MB (limit {limit_mb})"

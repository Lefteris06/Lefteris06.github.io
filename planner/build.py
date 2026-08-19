#!/usr/bin/env python3
"""Digital Planner Suite — deterministic build.

    python build.py --all          # everything, then verify
    python build.py --planners     # the 24 books only
    python build.py --theme slate  # one theme (both starts, both formats)
    python build.py --stickers
    python build.py --covers
    python build.py --guide --mockups --listing
    python build.py --verify
"""
import argparse
import multiprocessing as mp
import os
import random
import shutil
import sys
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from config.branding import PRODUCT_NAME                        # noqa: E402
from config.layout import FORMATS                               # noqa: E402
from config.themes import THEMES, THEME_ORDER                   # noqa: E402

OUT = os.path.join(HERE, "out")
D = {
    "planners": os.path.join(OUT, "planners"),
    "covers": os.path.join(OUT, "covers"),
    "stickers": os.path.join(OUT, "stickers"),
    "listing": os.path.join(OUT, "listing"),
    "mockups": os.path.join(OUT, "listing", "mockups"),
    "qa": os.path.join(OUT, "qa"),
}
STARTS = ["monday", "sunday"]
FMTS = ["landscape", "a5"]
ZIP_NAME = "Digital-Planner-Suite.zip"


def book_name(theme_key, start, fmt):
    suffix = "" if fmt == "landscape" else "-A5"
    return f"{THEMES[theme_key].name}-{start.capitalize()}{suffix}.pdf"


def _build_one(args):
    theme_key, start, fmt = args
    from pages.book import build_book
    path = os.path.join(D["planners"], book_name(theme_key, start, fmt))
    reg, manifest = build_book(theme_key, start, fmt, path)
    return dict(theme=theme_key, start=start, fmt=fmt, path=path,
                pages=len(manifest), links=reg.total_links,
                dangling=len(reg.dangling), orphans=len(reg.orphans()),
                mb=os.path.getsize(path) / (1024 * 1024))


def build_planners(themes, log=print):
    os.makedirs(D["planners"], exist_ok=True)
    jobs = [(t, s, f) for t in themes for s in STARTS for f in FMTS]
    t0 = time.time()
    workers = min(len(jobs), max(1, (os.cpu_count() or 2)))
    log(f"building {len(jobs)} books on {workers} workers…")
    with mp.Pool(workers) as pool:
        results = pool.map(_build_one, jobs)
    for r in sorted(results, key=lambda r: (r["theme"], r["start"], r["fmt"])):
        flag = "OK " if r["dangling"] == 0 and r["orphans"] == 0 else "!! "
        log(f"  {flag}{os.path.basename(r['path']):32s} {r['pages']:4d} pp  "
            f"{r['links']:6d} links  {r['mb']:5.1f} MB")
    log(f"  {len(results)} books in {time.time() - t0:.1f}s")
    return results


def qa_renders(results, n_per_book=12, seed=7, log=print):
    """Rasterise a random sample of pages from every theme for eyeballing."""
    import pypdfium2 as pdfium
    os.makedirs(D["qa"], exist_ok=True)
    for f in os.listdir(D["qa"]):
        os.remove(os.path.join(D["qa"], f))
    rnd = random.Random(seed)
    n = 0
    for r in results:
        if r["start"] != "monday":
            continue
        doc = pdfium.PdfDocument(r["path"])
        picks = sorted(rnd.sample(range(len(doc)), min(n_per_book, len(doc))))
        for i in picks:
            img = doc[i].render(scale=0.9).to_pil()
            img.save(os.path.join(
                D["qa"], f"{r['theme']}-{r['fmt']}-p{i + 1:04d}.png"))
            n += 1
    log(f"  {n} QA renders in out/qa/")
    return n


def build_stickers(log=print):
    from make import stickers
    log("stickers…")
    return stickers.build(D["stickers"], log=log)


def build_covers(log=print):
    from make import covers
    log("covers…")
    return covers.build(D["covers"], log=log)


def build_guide(log=print):
    from make import guide
    log("guide…")
    n = guide.build(os.path.join(D["listing"], "Start-Here-Guide.pdf"))
    log(f"  {n}-page Start-Here-Guide.pdf")
    return n


def build_mockups(counts, log=print):
    from make import mockups
    log("mockups…")
    return mockups.build(D["planners"], D["stickers"], D["covers"], D["mockups"],
                         counts, log=log)


def build_listing(counts, log=print):
    from make import delivery, listing
    log("listing copy…")
    r = listing.build(D["listing"], counts, log=log)
    delivery.build(os.path.join(D["listing"], "Etsy-Delivery.pdf"), counts)
    log("  Etsy-Delivery.pdf")
    return r


def make_zip(log=print):
    from make.listing import TITLE
    path = os.path.join(OUT, ZIP_NAME)
    if os.path.exists(path):
        os.remove(path)
    readme = os.path.join(OUT, "_README.txt")
    with open(readme, "w") as f:
        f.write(f"{PRODUCT_NAME}\n{'=' * len(PRODUCT_NAME)}\n\n"
                "Start with Start-Here-Guide.pdf.\n\n"
                "planners/  the planner PDFs — pick a theme, a week start and a page shape\n"
                "stickers/  pre-cropped transparent sticker PNGs, plus sticker sheets\n"
                "covers/    cover images, 1024 x 768\n\n"
                "Single-user licence, personal use only. See the guide for full terms.\n")
    n = 0
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        z.write(readme, "README.txt")
        z.write(os.path.join(D["listing"], "Start-Here-Guide.pdf"), "Start-Here-Guide.pdf")
        n += 2
        for folder, arc in (("planners", "planners"), ("stickers", "stickers"),
                            ("covers", "covers")):
            for fn in sorted(os.listdir(D[folder])):
                z.write(os.path.join(D[folder], fn), f"{arc}/{fn}")
                n += 1
    os.remove(readme)
    mb = os.path.getsize(path) / (1024 * 1024)
    log(f"  {ZIP_NAME}: {n} files, {mb:.1f} MB")
    return n, mb


ETSY_LIMIT_MB = 20.0
ETSY_MAX_FILES = 5


def make_theme_zips(log=print):
    """Per-theme archives, split so every part fits a 20 MB marketplace cap.

    This is what makes the 'one listing per theme' route actually workable.
    """
    out_dir = os.path.join(D["listing"], "per-theme")
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    guide = os.path.join(D["listing"], "Start-Here-Guide.pdf")
    summary = {}
    for tk in THEME_ORDER:
        name = THEMES[tk].name
        files = [(guide, "Start-Here-Guide.pdf")] if os.path.exists(guide) else []
        for start in STARTS:
            for fmt in FMTS:
                p = os.path.join(D["planners"], book_name(tk, start, fmt))
                if os.path.exists(p):
                    files.append((p, f"planners/{os.path.basename(p)}"))
        for fn in sorted(os.listdir(D["covers"])) if os.path.isdir(D["covers"]) else []:
            if fn.startswith(f"cover_{tk}_"):
                files.append((os.path.join(D["covers"], fn), f"covers/{fn}"))
        for fn in sorted(os.listdir(D["stickers"])) if os.path.isdir(D["stickers"]) else []:
            if fn.endswith(f"_{tk}.png") or fn.startswith(f"sheet_{tk}_"):
                files.append((os.path.join(D["stickers"], fn), f"stickers/{fn}"))
        parts = _pack_zip_parts(files, out_dir, name)
        summary[name] = parts
        mb = [os.path.getsize(p) / (1024 * 1024) for p in parts]
        log(f"  {name:9s} {len(parts)} part(s): " + ", ".join(f"{m:.1f} MB" for m in mb))
    return summary


def _pack_zip_parts(files, out_dir, name, limit_mb=ETSY_LIMIT_MB):
    limit = limit_mb * 1024 * 1024 * 0.97
    parts, idx = [], 1
    z = None
    path = None

    def open_part(i):
        p = os.path.join(out_dir, f"{name}-Pack-{i:02d}.zip")
        return p, zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED, compresslevel=6)

    path, z = open_part(idx)
    for src, arc in files:
        if z.fp.tell() > 0 and z.fp.tell() + os.path.getsize(src) * 0.6 > limit:
            z.close()
            parts.append(path)
            idx += 1
            path, z = open_part(idx)
        z.write(src, arc)
    z.close()
    parts.append(path)
    return parts


# ------------------------------------------------------------------- verify
class Report:
    def __init__(self):
        self.rows = []

    def add(self, name, ok, detail):
        self.rows.append((name, bool(ok), detail))
        print(f"  [{'PASS' if ok else 'FAIL'}] {name:38s} {detail}")
        return ok

    @property
    def failed(self):
        return [r for r in self.rows if not r[1]]


def verify(log=print, deep_pages=None):
    from pages.book import build_book, build_manifest
    from tests import verify_assets as VA
    from tests import verify_links as VL
    from tests import verify_pages as VP

    rep = Report()
    manifest = build_manifest()
    books = sorted(f for f in os.listdir(D["planners"])) if os.path.isdir(D["planners"]) else []
    log(f"\nVERIFY — {len(books)} planner PDFs\n" + "-" * 78)

    rep.add("1. block counts match spec", *VP.check_block_counts(manifest))

    if not books:
        rep.add("planner PDFs present", False, "out/planners is empty — run --planners first")
        return rep

    for fn in books:
        path = os.path.join(D["planners"], fn)
        fmt = "a5" if fn.endswith("-A5.pdf") else "landscape"
        rep.add(f"1. page count · {fn}", *VP.check_page_count(path, manifest))
        rep.add(f"7. size < 60 MB · {fn}", *VP.check_size(path))
        rep.add(f"   page size · {fn}", *VP.check_media_box(path, fmt))

    # links + orphans are proved from a live rebuild (registry) and from the file
    for tk in THEME_ORDER[:1]:
        for fmt in FMTS:
            tmp = os.path.join(D["planners"], f".verify-{tk}-{fmt}.pdf")
            reg, _ = build_book(tk, "monday", fmt, tmp)
            rep.add(f"2. anchors resolve · {fmt}", *VL.check_registry(reg))
            rep.add(f"3. no orphan pages · {fmt}", *VL.check_orphans(reg))
            os.remove(tmp)

    for fn in books:
        path = os.path.join(D["planners"], fn)
        rep.add(f"2. PDF links resolve · {fn}", *VL.check_pdf_links(path))
        rep.add(f"4. fonts embedded+subset · {fn}", *VP.check_fonts(path))

    # Exhaustive on one book per page format; sampled on the rest, since every
    # book comes off the same renderer and differs only by palette and start day.
    seen_full = set()
    for fn in books:
        path = os.path.join(D["planners"], fn)
        fmt = "a5" if fn.endswith("-A5.pdf") else "landscape"
        if fmt not in seen_full:
            seen_full.add(fmt)
            rep.add(f"5. tab strips, ALL pages · {fn}", *VP.check_chrome(path, fmt, None))
        else:
            rep.add(f"5. tab strips, sampled · {fn}", *VP.check_chrome(path, fmt, deep_pages))

    if os.path.isdir(D["stickers"]):
        rep.add("6. stickers >= 1000, alpha ok", *VA.check_stickers(D["stickers"]))
        rep.add("6. sticker sheets", *VA.check_sheets(D["stickers"]))
    if os.path.isdir(D["covers"]):
        rep.add("   54 covers", *VA.check_covers(D["covers"]))
    if os.path.isdir(D["mockups"]):
        rep.add("   10 listing mockups", *VA.check_mockups(D["mockups"]))
    if os.path.exists(os.path.join(D["listing"], "title.txt")):
        rep.add("   listing copy", *VA.check_listing(D["listing"]))
    pack_dir = os.path.join(D["listing"], "per-theme")
    if os.path.isdir(pack_dir):
        rep.add("7. per-theme packs fit 20 MB cap", *VA.check_marketplace_packs(pack_dir))
    if os.path.isdir(D["qa"]):
        n = len([f for f in os.listdir(D["qa"]) if f.endswith(".png")])
        rep.add("8. QA renders", n >= 12 * len(THEME_ORDER),
                f"{n} pages rendered to out/qa/")
    return rep


def checklist(log=print):
    def count(d, pred=lambda f: True):
        return len([f for f in os.listdir(d) if pred(f)]) if os.path.isdir(d) else 0

    rows = [
        ("Planner PDFs", count(D["planners"], lambda f: f.endswith(".pdf"))),
        ("  · landscape", count(D["planners"], lambda f: f.endswith(".pdf") and "-A5" not in f)),
        ("  · A5 portrait", count(D["planners"], lambda f: f.endswith("-A5.pdf"))),
        ("Sticker PNGs", count(D["stickers"], lambda f: f.startswith("sticker_"))),
        ("Sticker sheets", count(D["stickers"], lambda f: f.startswith("sheet_"))),
        ("Cover PNGs", count(D["covers"], lambda f: f.endswith(".png"))),
        ("Listing mockups", count(D["mockups"], lambda f: f.endswith(".png"))),
        ("QA renders", count(D["qa"], lambda f: f.endswith(".png"))),
        ("Per-theme packs", count(os.path.join(D["listing"], "per-theme"),
                                  lambda f: f.endswith(".zip"))),
    ]
    log("\nDELIVERABLES\n" + "-" * 78)
    for name, n in rows:
        log(f"  {name:24s} {n:5d}")
    for f in ("listing/title.txt", "listing/tags.txt", "listing/description.md",
              "listing/DELIVERY.md", "listing/Start-Here-Guide.pdf",
              "listing/Etsy-Delivery.pdf", ZIP_NAME):
        p = os.path.join(OUT, f)
        mark = "OK " if os.path.exists(p) else "-- "
        size = f"{os.path.getsize(p) / 1024:.0f} KB" if os.path.exists(p) else "missing"
        log(f"  {mark}{f:38s} {size}")
    return dict(rows)


def asset_counts():
    def count(d, pred):
        return len([f for f in os.listdir(d) if pred(f)]) if os.path.isdir(d) else 0
    from pages.book import build_manifest
    return {
        "pages": len(build_manifest()),
        "pdfs": count(D["planners"], lambda f: f.endswith(".pdf")),
        "stickers": count(D["stickers"], lambda f: f.startswith("sticker_")),
        "sheets": count(D["stickers"], lambda f: f.startswith("sheet_")),
        "covers": count(D["covers"], lambda f: f.endswith(".png")),
        "zip_mb": (os.path.getsize(os.path.join(OUT, ZIP_NAME)) / (1024 * 1024)
                   if os.path.exists(os.path.join(OUT, ZIP_NAME)) else 0.0),
        "theme_parts": 0,
        "theme_mb": 0.0,
    }


def main():
    ap = argparse.ArgumentParser(description=PRODUCT_NAME + " build")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--planners", action="store_true")
    ap.add_argument("--theme", help="build one theme only")
    ap.add_argument("--stickers", action="store_true")
    ap.add_argument("--covers", action="store_true")
    ap.add_argument("--guide", action="store_true")
    ap.add_argument("--mockups", action="store_true")
    ap.add_argument("--listing", action="store_true")
    ap.add_argument("--qa", action="store_true")
    ap.add_argument("--zip", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--quick-chrome", type=int, default=0,
                    help="check tab geometry on N sampled pages instead of all")
    a = ap.parse_args()
    if not any(vars(a).values()):
        ap.print_help()
        return 0

    for d in D.values():
        os.makedirs(d, exist_ok=True)

    t0 = time.time()
    results = []
    if a.all or a.planners or a.theme:
        themes = [a.theme] if a.theme else THEME_ORDER
        for t in themes:
            if t not in THEMES:
                raise SystemExit(f"unknown theme {t!r}; pick from {', '.join(THEME_ORDER)}")
        results = build_planners(themes)
    if a.all or a.stickers:
        build_stickers()
    if a.all or a.covers:
        build_covers()
    if a.all or a.guide:
        build_guide()
    if a.all or a.qa:
        if not results:
            results = [dict(theme=t, fmt=f, start="monday",
                            path=os.path.join(D["planners"], book_name(t, "monday", f)))
                       for t in THEME_ORDER for f in FMTS
                       if os.path.exists(os.path.join(D["planners"], book_name(t, "monday", f)))]
        qa_renders(results)
    counts = asset_counts()
    if a.all or a.mockups:
        build_mockups(counts)
    if a.all or a.zip:
        _, counts["zip_mb"] = make_zip()
        log_parts = make_theme_zips()
        counts["theme_parts"] = max(len(v) for v in log_parts.values())
        counts["theme_mb"] = max(
            os.path.getsize(p) / (1024 * 1024) for v in log_parts.values() for p in v)
    if a.all or a.listing:
        build_listing(counts)

    rep = None
    if a.all or a.verify:
        sample = None
        if a.quick_chrome:
            from pages.book import build_manifest
            n = len(build_manifest())
            sample = sorted(random.Random(3).sample(range(n), min(a.quick_chrome, n)))
        rep = verify(deep_pages=sample)

    checklist()
    print(f"\nfinished in {time.time() - t0:.1f}s")
    if rep is not None:
        if rep.failed:
            print(f"\n{len(rep.failed)} CHECK(S) FAILED")
            return 1
        print(f"\nall {len(rep.rows)} checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

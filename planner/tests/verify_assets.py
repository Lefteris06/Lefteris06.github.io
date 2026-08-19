"""Sticker, cover and listing asset checks."""
import os

from PIL import Image


def check_stickers(sticker_dir, minimum=1000):
    files = [f for f in os.listdir(sticker_dir) if f.startswith("sticker_") and f.endswith(".png")]
    problems = []
    opaque = 0
    for f in files:
        im = Image.open(os.path.join(sticker_dir, f))
        if im.mode != "RGBA":
            problems.append(f"{f}: mode {im.mode}")
            continue
        a = im.getchannel("A")
        lo, hi = a.getextrema()
        if lo == 255:
            opaque += 1
        if max(im.size) != 512:
            problems.append(f"{f}: long edge {max(im.size)}")
    ok = len(files) >= minimum and not problems and opaque == 0
    msg = f"{len(files)} stickers, all RGBA, long edge 512, {opaque} with fully-opaque bounds"
    if problems:
        msg += " | " + "; ".join(problems[:5])
    if len(files) < minimum:
        msg += f" | below minimum {minimum}"
    return ok, msg


def check_sheets(sticker_dir, expected=24, size=(2400, 3200)):
    files = [f for f in os.listdir(sticker_dir) if f.startswith("sheet_")]
    bad = [f for f in files if Image.open(os.path.join(sticker_dir, f)).size != size]
    return len(files) == expected and not bad, \
        f"{len(files)} sheets at {size[0]}x{size[1]}" + (f" | bad: {bad[:3]}" if bad else "")


def check_covers(cover_dir, expected=54, size=(1024, 768)):
    files = [f for f in os.listdir(cover_dir) if f.endswith(".png")]
    bad = [f for f in files if Image.open(os.path.join(cover_dir, f)).size != size]
    return len(files) == expected and not bad, \
        f"{len(files)} covers at {size[0]}x{size[1]}" + (f" | bad: {bad[:3]}" if bad else "")


def check_mockups(mock_dir, expected=10, size=(2000, 2000)):
    files = sorted(f for f in os.listdir(mock_dir) if f.endswith(".png"))
    bad = [f for f in files if Image.open(os.path.join(mock_dir, f)).size != size]
    hero_ok = bool(files) and "hero" in files[0]
    return len(files) == expected and not bad and hero_ok, \
        f"{len(files)} mockups at {size[0]}x{size[1]}, hero={files[0] if files else 'missing'}"


def check_listing(listing_dir):
    problems = []
    t = open(os.path.join(listing_dir, "title.txt")).read().strip()
    if len(t) > 140:
        problems.append(f"title {len(t)} chars")
    tags = [x for x in open(os.path.join(listing_dir, "tags.txt")).read().split("\n") if x.strip()]
    if len(tags) != 13:
        problems.append(f"{len(tags)} tags")
    for x in tags:
        if len(x) > 20:
            problems.append(f"tag {x!r} too long")
    d = open(os.path.join(listing_dir, "description.md")).read()
    if len(d) < 1200:
        problems.append("description too short")
    return not problems, (f"title {len(t)}/140, {len(tags)} tags, description {len(d)} chars"
                          if not problems else "; ".join(problems))


def check_marketplace_packs(pack_dir, limit_mb=20.0, max_files=5):
    """Every per-theme pack must fit a 20 MB / 5 file marketplace cap."""
    if not os.path.isdir(pack_dir):
        return False, "per-theme packs missing"
    parts = {}
    for f in sorted(os.listdir(pack_dir)):
        if not f.endswith(".zip"):
            continue
        theme = f.split("-Pack-")[0]
        parts.setdefault(theme, []).append(
            os.path.getsize(os.path.join(pack_dir, f)) / (1024 * 1024))
    problems = []
    for theme, sizes in parts.items():
        if len(sizes) > max_files:
            problems.append(f"{theme}: {len(sizes)} files")
        for m in sizes:
            if m > limit_mb:
                problems.append(f"{theme}: a part is {m:.1f} MB")
    biggest = max((m for v in parts.values() for m in v), default=0)
    return (not problems and len(parts) == 6), \
        (f"{len(parts)} themes, max {max(len(v) for v in parts.values()) if parts else 0} "
         f"file(s)/theme, largest part {biggest:.1f} MB"
         + ("" if not problems else " | " + "; ".join(problems[:4])))

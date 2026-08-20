"""Etsy listing package: title, tags and description, written from scratch."""
import os

from config.branding import PRODUCT_NAME, SHOP_NAME, SUPPORT_EMAIL

TITLE = ("Undated Digital Planner for GoodNotes Notability Penly | 731 Hyperlinked Pages, "
         "84 Templates, 1290 Stickers, 6 Themes, iPad Android")

TAGS = [
    "digital planner",
    "goodnotes planner",
    "undated planner",
    "ipad planner",
    "notability planner",
    "hyperlinked planner",
    "planner templates",
    "digital stickers",
    "android planner",
    "penly planner",
    "budget planner",
    "habit tracker",
    "planner bundle",
]


def description(counts):
    n_pdf = counts["pdfs"]
    return f"""# {PRODUCT_NAME}

An undated, fully hyperlinked planner for tablet handwriting apps. Import it once, tap
straight to the page you need, and write on it with a stylus. No printing, no year
stamped on anything, no waiting until January to start.

---

## What you get

**{n_pdf} planner PDFs** — six themes (Slate, Fern, Ink, Plum, Harbour, Graphite), each
built twice for week start (Monday and Sunday) and twice for page shape (landscape 4:3
for tablets, A5 portrait). Pick the one that matches how you work; the rest are yours to
keep anyway.

**{counts['pages']} hyperlinked pages in every book:**

- Year overview, yearly goals, year at a glance, key dates, monthly highlights, yearly reflection
- Quarterly planners, Q1 to Q4
- 12 monthly planners, plus a month-at-a-glance, budget, review and habit tracker for each
- 53 weeks, each with a planner, an hourly schedule (6am to 11pm) and a weekly review
- 366 daily pages with a blank date field, top priority, hourly column and reflection
- 84 bonus templates across Life, Body, Mind, Work and Money
- 30 note layouts — lined, dot, grid, graph, Cornell, boxed, columns, timeline, storyboard
- 12 custom sections you can name and grow yourself

**{counts['stickers']} digital stickers** — pre-cropped transparent PNGs at 300 DPI: date
numerals in three styles, weekday chips, month banners, priority flags, geometric mood
faces, habit icons, weather glyphs, checkbox states, washi strips, arrows and dividers,
blank label boxes and milestone badges. Every sticker exists in all six themes. Plus
{counts['sheets']} sticker sheets for apps that prefer to import a sheet and lasso from it.

**{counts['covers']} cover images** at 1024x768, so you can change the look of your
notebook whenever you feel like it.

**An 8-page start-here guide** covering import, navigation, duplicating pages, stickers,
covers and troubleshooting.

---

## The 84 templates

**Life** — Wishlist, Order Tracker, Birthday Calendar, Contacts, Book Log, Reading
Tracker, Film Log, Series Watchlist, Trip Planner, Trip Itinerary, Packing List, Travel
Budget, Cleaning Schedule, Home Maintenance, Gift Planner, Password Vault

**Body** — Meal Planner, Meal Ideas, Grocery List, Recipe Card, Pantry Inventory, Water
Tracker, Mood Tracker, Sleep Log, Symptom Tracker, Pain Map, Cycle Tracker, Supplement
Log, Workout Log, Training Split, Step Tracker, Body Measurements, Self-Care Menu, Energy
Audit

**Mind** — Gratitude Journal, Daily Gratitude, Weekly Gratitude, Bucket List, Quote
Collection, Letter to Future Self, Vision Board, Dream Life Blueprint, Dream Journal,
Affirmations, Brain Dump, Mind Map, Reflection Prompts, Digital Detox Log

**Work** — To-Do List, Master Task List, Time Blocking, Time Audit, Focus Session Log,
Priority Matrix, Appointment Log, Meeting Notes, SMART Goals, 90-Day Goals, Long-Term
Goals, Project Planner, Project Timeline, Habit Grid, 30-Day Challenge, Weekly Review,
Idea Capture, Decision Log

**Money** — Finance Overview, Financial Goals, Monthly Expenses, Savings Tracker, Sinking
Funds, Bill Tracker, Subscription Tracker, Debt Payoff, Upcoming Expenses, Emergency
Fund, Investment Tracker, Net Worth, Income Log, Side Income Tracker, No-Spend Challenge,
Annual Spending Review, Deductible Expenses, Instalment Tracker

---

## How the navigation works

Seven tabs run down the **left** edge — Home, Plan, Life, Body, Mind, Work, Money — and a
strip of fourteen cells runs along the **bottom** — the twelve months, Notes and Index.
Both are on every single page. Nothing in the book is more than two taps from the Index:
a month links to its own weeks and to all of its days, a week links to its seven days,
a day links back to its week and month.

## Compatibility

Built for **GoodNotes, Notability, Penly, Noteshelf and Xodo** on iPad, Android tablets
and Windows tablets. Any PDF reader that follows internal links will navigate the book;
you only need a handwriting app if you want to write on it. Works with Apple Pencil,
S Pen and any active stylus your app supports.

Files are standard PDF and PNG. Nothing to install, no account, no subscription.

## How to use it

1. Download the ZIP and unzip it on your tablet or computer.
2. Choose a planner PDF — theme, week start, page shape.
3. Import it into your handwriting app (the guide has the exact steps for five apps).
4. Land on the Index and start tapping.

Import the file properly rather than opening it in a preview window — preview windows
flatten the links.

## Terms

This is a digital download. Nothing is shipped. Files are available immediately after
purchase.

Single-user licence, personal use only. You may print pages for yourself and keep private
backups. You may not resell, redistribute, share or modify these files for resale, and
you may not include them in another product or bundle.

Because the files are delivered instantly, they are non-returnable. If something is wrong
with a file, email {SUPPORT_EMAIL} and it will be fixed — that is faster than a refund
for both of us.

Every cover, icon, ornament and sticker in this suite was generated from geometric
primitives specifically for this product. Typefaces are Fraunces and Inter, both under
the SIL Open Font Licence, embedded in every PDF.

{SHOP_NAME}
"""


DELIVERY = """# Delivering this product

The finished ZIP is **{zip_mb:.0f} MB**. That matters, because the marketplaces have
very different limits and Etsy's is the tightest.

## Etsy — 5 files, 20 MB each

The full suite in one archive does not fit. Two routes work, and the build produces
what each of them needs.

**1 · One listing per theme (recommended).** `listing/per-theme/` holds every theme
split into parts that each fit under 20 MB — {theme_parts} part(s) per theme, largest
part {theme_mb:.1f} MB, comfortably inside the five-file cap. Each pack is
self-contained: all four builds of that theme (Monday and Sunday start, landscape and
A5), its stickers, its covers and the start-here guide. Sell six listings, or sell one
and treat the others as variations.

**2 · Link delivery.** Upload `Etsy-Delivery.pdf` — a one-page branded PDF carrying
your download link and the licence terms — and host the full ZIP yourself (Dropbox,
Drive, your own site). Replace `[DOWNLOAD LINK]` before listing. This is what most
large-bundle shops do; keep the link stable and unlisted.

## Gumroad, Payhip, Ko-fi, Lemon Squeezy

No practical size problem. Upload `Digital-Planner-Suite.zip` as it is.

## What is in the full ZIP

```
README.txt
Start-Here-Guide.pdf
planners/   {pdfs} PDFs
stickers/   {stickers} sticker PNGs + {sheets} sheets
covers/     {covers} cover PNGs
```
"""


def delivery(counts, zip_mb):
    return DELIVERY.format(
        zip_mb=zip_mb,
        theme_parts=counts.get("theme_parts") or "several",
        theme_mb=counts.get("theme_mb", 0.0),
        pdfs=counts["pdfs"], stickers=counts["stickers"], sheets=counts["sheets"],
        covers=counts["covers"])


def build(out_dir, counts, log=print):
    os.makedirs(out_dir, exist_ok=True)
    problems = []
    if len(TITLE) > 140:
        problems.append(f"title is {len(TITLE)} chars (max 140)")
    if len(TAGS) != 13:
        problems.append(f"{len(TAGS)} tags (need 13)")
    for t in TAGS:
        if len(t) > 20:
            problems.append(f"tag too long: {t!r} ({len(t)})")
    if problems:
        raise ValueError("; ".join(problems))

    with open(os.path.join(out_dir, "title.txt"), "w") as f:
        f.write(TITLE + "\n")
    with open(os.path.join(out_dir, "tags.txt"), "w") as f:
        f.write("\n".join(TAGS) + "\n")
    with open(os.path.join(out_dir, "description.md"), "w") as f:
        f.write(description(counts))
    zip_mb = counts.get("zip_mb", 0.0)
    with open(os.path.join(out_dir, "DELIVERY.md"), "w") as f:
        f.write(delivery(counts, zip_mb))
    log(f"  title {len(TITLE)}/140 chars · {len(TAGS)} tags · description.md · DELIVERY.md")
    return {"title_len": len(TITLE), "tags": len(TAGS)}

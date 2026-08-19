"""Single source of truth for shop-facing strings.

Change SHOP_NAME here and it propagates to every cover, guide page,
licence page and listing file the build produces.
"""

SHOP_NAME = "[SHOP NAME]"
SUPPORT_EMAIL = "[SUPPORT EMAIL]"
PRODUCT_NAME = "Digital Planner Suite"
PRODUCT_TAGLINE = "Undated hyperlinked planner for tablet handwriting apps"
EDITION = "Edition 1"

LICENCE_SUMMARY = (
    "Single-user licence. Personal use only. You may print pages for your own use "
    "and keep private backups. You may not resell, redistribute, share, sublicense, "
    "or modify these files for resale, and you may not include them in another "
    "product, bundle, course or membership."
)

LICENCE_CLAUSES = [
    ("Permitted", "Personal planning on any device you own. Private printing. Private backups."),
    ("Not permitted", "Resale, redistribution, file sharing, listing on any marketplace, "
                      "bundling, or use inside a paid or free product of your own."),
    ("Derivatives", "Editing pages for resale, extracting artwork, stickers or covers for "
                    "resale, and template-tracing for resale are all prohibited."),
    ("Ownership", f"Copyright remains with {SHOP_NAME}. Purchase grants a licence, not ownership."),
    ("Refunds", "Digital downloads are non-returnable once delivered. Reach out before "
                "opening a dispute and we will try to fix the problem."),
]

APPS = ["GoodNotes", "Notability", "Penly", "Noteshelf", "Xodo"]

"""Packs all product files into one ZIP for the bundle listing
(Etsy allows max 5 files per listing, the bundle has 11)."""
import zipfile

from brand import PRODUCTS
from listings import LISTINGS  # noqa: F401  (keeps product list in one place)

SLUGS = ["handmade-pricing-calculator", "craft-inventory-tracker", "order-and-profit-tracker",
         "craft-fair-market-planner"]
out = PRODUCTS / "maker-business-bundle"
out.mkdir(parents=True, exist_ok=True)
zpath = out / "maker-business-bundle.zip"
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    for slug in SLUGS:
        for f in sorted((PRODUCTS / slug).glob("*.*")):
            z.write(f, f"Maker Business Bundle/{slug}/{f.name}")
print(zpath.relative_to(PRODUCTS.parent), f"{zpath.stat().st_size / 1e6:.1f} MB")

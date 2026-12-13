# Etsy digital products shop

Niche: **business templates for handmade sellers / makers** (pricing, inventory, orders + profit, craft fairs).
Brand: "Maker & Ledger" (placeholder, pick your real name from `shop/shop-info.md`).

## What's here

```
etsy-shop/
├── products/
│   ├── handmade-pricing-calculator/   .xlsx + 3-page PDF (Letter + A4)
│   ├── craft-inventory-tracker/       .xlsx + 4-page PDF (Letter + A4)
│   ├── order-and-profit-tracker/      .xlsx + 4-page PDF (Letter + A4)
│   ├── craft-fair-market-planner/     6-page PDF (Letter + A4)
│   └── maker-business-bundle/         all 4 in one ZIP ($18), 4 listing images
│       └── listing/                   listing.md (title, 13 tags, description, price) + 5 images 2000x2000
├── shop/shop-info.md                  shop names, bio, FAQ, launch checklist
├── brand/                             brand guide + fonts (Google Fonts, OFL license)
└── scripts/                           the code that builds everything
```

Files to upload to Etsy as the digital download = everything in a product folder **except** `listing/`.
Images to upload as listing photos = `listing/01..05*.png`, in order.

## Rebuild after changes

Change the shop name in `scripts/brand.py` (`BRAND_NAME`), then:

```
scripts/build_all.sh
```

## Reminder
Check Etsy's current rules on AI-made or AI-assisted items and disclose it in your listings if required.

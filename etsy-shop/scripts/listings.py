"""Writes listing/listing.md for every product and checks Etsy's limits
(title <= 140 chars, exactly 13 tags, each tag <= 20 chars)."""
from brand import PRODUCTS

FOOTER = """
HOW TO USE
{how}

PLEASE NOTE
• This is a DIGITAL DOWNLOAD. No physical item will be shipped.
• Files are available right after purchase from your Etsy Purchases page (on a computer: You > Purchases and reviews).
• Colors can look slightly different on screen vs. printed.
• Because files are delivered instantly, digital downloads can't be returned or refunded. If something's wrong with a file, message me and I'll fix it.
• For personal and small business use only. Please don't share, resell or redistribute the files.
"""

LISTINGS = [
    dict(
        slug="handmade-pricing-calculator",
        title="Handmade Pricing Calculator Spreadsheet, Etsy Seller Price Template, Craft Business Profit "
              "Calculator, Excel Google Sheets",
        tags=["pricing calculator", "etsy seller tools", "craft pricing", "handmade business",
              "product pricing", "profit calculator", "small business", "excel template",
              "google sheets", "pricing worksheet", "maker spreadsheet", "candle business",
              "side hustle"],
        price="$6.50",
        price_note="Comparable single pricing spreadsheets usually sit around $4 to $12. Start at $6.50 "
                   "while you have zero reviews, then move to $8 after your first 5 to 10 reviews.",
        intro="Stop guessing your prices. This calculator adds up your materials, time, packaging and "
              "overhead, then shows you wholesale, retail and the exact price you need to hit your "
              "profit goal after marketplace fees.",
        included=[
            "1 spreadsheet (.xlsx) with 5 tabs: Start Here, Pricing Calculator, Settings, Materials, plus examples",
            "Materials cost helper: enter pack price + quantity, get cost per item automatically",
            "Pricing calculator for up to 50 products: total cost, wholesale, suggested retail, target-margin price, fees, profit and margin",
            "Red warning when a product loses money, green when it hits your target margin",
            "Settings tab for your hourly rate, multipliers, margin goal and fee percentages",
            "3-page printable PDF: Pricing Worksheet, Price Research page, Pricing Cheat Sheet",
        ],
        formats="• handmade-pricing-calculator.xlsx: works in Microsoft Excel and Google Sheets (free)\n"
                "• pricing-worksheets-US-Letter.pdf: 8.5 x 11 in\n"
                "• pricing-worksheets-A4.pdf: 210 x 297 mm",
        how="1. Download the files.\n2. Google Sheets: upload the .xlsx to Google Drive and open it with "
            "Google Sheets. Excel: just open it.\n3. Fill in the Settings tab, then your materials and "
            "products. Cream cells are for typing, everything else calculates.\n4. Print the PDF at home "
            "if you like working on paper.",
    ),
    dict(
        slug="craft-inventory-tracker",
        title="Craft Inventory Tracker Spreadsheet, Small Business Supply Inventory Template, Etsy Shop "
              "Stock Tracker, Excel Google Sheets",
        tags=["inventory tracker", "inventory template", "supply tracker", "stock tracker",
              "craft inventory", "etsy seller tools", "small business", "excel template",
              "google sheets", "handmade business", "reorder list", "printable inventory",
              "maker organizer"],
        price="$6.50",
        price_note="Similar inventory spreadsheets usually go for about $4 to $12. $6.50 is a safe "
                   "launch price. Raise it to $8 after reviews come in.",
        intro="Know exactly what supplies you have, what they're worth and what to reorder before you "
              "run out mid-order. Track your finished products too, with alerts when a best seller "
              "is running low.",
        included=[
            "1 spreadsheet (.xlsx): Start Here, Dashboard, Supplies, Products, Lists",
            "Supplies tab for up to 200 items with automatic REORDER alerts and stock value",
            "Products tab for up to 100 products: on hand, MAKE MORE alerts, retail and cost value",
            "Dashboard: supply value, items to reorder, units on hand, value by category",
            "Category dropdowns you can edit to match your craft",
            "4-page printable PDF: Supply Inventory, Finished Product Inventory, Reorder & Shopping List, Supplier Directory",
        ],
        formats="• craft-inventory-tracker.xlsx: works in Microsoft Excel and Google Sheets (free)\n"
                "• inventory-printables-US-Letter.pdf: 8.5 x 11 in\n"
                "• inventory-printables-A4.pdf: 210 x 297 mm",
        how="1. Download the files.\n2. Open the .xlsx in Excel, or upload it to Google Drive and open "
            "with Google Sheets.\n3. Edit the categories on the Lists tab, then add your supplies and "
            "products.\n4. Update your counts once a month. Print the PDFs for counting on paper.",
    ),
    dict(
        slug="order-and-profit-tracker",
        title="Small Business Order Tracker and Profit Spreadsheet, Etsy Sales Tracker, Monthly Income "
              "Expense Template, Excel Google Sheets",
        tags=["order tracker", "sales tracker", "profit tracker", "expense tracker",
              "etsy seller tools", "small business", "business planner", "excel template",
              "google sheets", "income tracker", "bookkeeping", "monthly profit",
              "handmade business"],
        price="$7.50",
        price_note="Order + profit dashboard spreadsheets with charts usually go for about $5 to $15. "
                   "It's the most useful of the set, so it can sit a bit higher. Launch at $7.50, go to "
                   "$9.50 after reviews.",
        intro="See your real profit every month, not just your sales. Log orders and expenses in a few "
              "minutes a week and the dashboard does the math: revenue, fees, shipping, materials, "
              "expenses and net profit, with a chart.",
        included=[
            "1 spreadsheet (.xlsx): Start Here, Dashboard, Orders, Expenses, Settings, Lists",
            "Orders log for up to 1,000 orders with automatic order totals, fees and profit per order",
            "Expenses log for up to 1,000 costs with category dropdowns",
            "Dashboard with monthly totals, net profit, average order value and a revenue vs profit chart",
            "Reusable every year: change the year on the Settings tab",
            "4-page printable PDF: Order Log, Monthly Sales Summary, Expense Log, Yearly Profit Overview",
        ],
        formats="• order-and-profit-tracker.xlsx: works in Microsoft Excel and Google Sheets (free)\n"
                "• order-profit-printables-US-Letter.pdf: 8.5 x 11 in\n"
                "• order-profit-printables-A4.pdf: 210 x 297 mm",
        how="1. Download the files.\n2. Open the .xlsx in Excel, or upload it to Google Drive and open "
            "with Google Sheets.\n3. Set the year and your fee percentages on Settings.\n4. Log orders and "
            "expenses. Check the Dashboard any time.\nThis is a tracking tool, not tax or accounting advice.",
    ),
    dict(
        slug="craft-fair-market-planner",
        title="Craft Fair Planner Printable, Vendor Market Checklist, Booth Packing List, Craft Show Sales "
              "Tracker, Letter and A4 PDF",
        tags=["craft fair planner", "vendor checklist", "craft show", "market day planner",
              "booth packing list", "vendor event", "craft fair", "sales tally sheet",
              "booth layout", "small business", "printable planner", "handmade business",
              "pop up shop"],
        price="$4.50",
        price_note="PDF-only planners like this usually sell for about $3 to $8. $4.50 is an easy "
                   "impulse buy. Bundle it with the trackers for more per sale.",
        intro="Show up to every craft fair, farmers market or pop-up fully prepared, and leave knowing "
              "if it was worth it. Plan the event, pack without forgetting anything, sketch your booth, "
              "tally sales live and recap the day.",
        included=[
            "Cover page",
            "Event Details + countdown checklist (4 weeks out to day before)",
            "Packing Checklist: booth + display, payments, packaging, tools, comfort, marketing",
            "Booth Layout planner with dot grid",
            "Inventory & Sales Tally sheet",
            "End-of-Day Recap: cash + card totals, profit, event rating, lessons learned",
        ],
        formats="• craft-fair-market-planner-US-Letter.pdf: 8.5 x 11 in, 6 pages\n"
                "• craft-fair-market-planner-A4.pdf: 210 x 297 mm, 6 pages",
        how="1. Download the PDF in your paper size.\n2. Print at home or at a print shop. Print the "
            "event pages again for every market.\n3. Choose 'Actual size' or 'Fit to page' in your "
            "printer settings.",
    ),
    dict(
        slug="maker-business-bundle",
        title="Small Business Bundle for Makers, Pricing Calculator, Inventory Tracker, Order and Profit "
              "Spreadsheet, Craft Fair Planner",
        tags=["business bundle", "etsy seller tools", "small business", "pricing calculator",
              "inventory tracker", "profit tracker", "order tracker", "craft fair planner",
              "excel template", "google sheets", "handmade business", "maker spreadsheet",
              "side hustle"],
        price="$18.00",
        price_note="The 4 products cost $25 bought separately, so $18 saves buyers about 28%. Bundles "
                   "like this usually go for about $12 to $30. List it after the single products so "
                   "you can point buyers to it.",
        intro="Every tool you need to run the business side of your handmade shop, in one download. "
              "Price your products right, keep supplies stocked, see your real monthly profit and "
              "show up prepared to every craft fair.",
        included=[
            "Handmade Pricing Calculator: .xlsx + 3-page printable",
            "Craft Inventory Tracker: .xlsx + 4-page printable",
            "Order & Profit Tracker: .xlsx with dashboard + chart, plus a 4-page printable",
            "Craft Fair & Market Planner: 6-page printable",
            "3 spreadsheets + 17 printable pages total, every PDF in US Letter and A4",
        ],
        formats="• 1 ZIP file (maker-business-bundle.zip) with a folder for each tool\n"
                "• Spreadsheets: .xlsx, works in Microsoft Excel and Google Sheets (free)\n"
                "• Printables: PDF in US Letter (8.5 x 11 in) and A4 (210 x 297 mm)",
        how="1. Download the ZIP from your Etsy Purchases page (use a computer).\n2. Unzip it: "
            "double-click on Mac or Windows (right-click > Extract All on Windows).\n3. Open each "
            ".xlsx in Excel or Google Sheets and start with the Start Here tab.\n4. Print the PDFs in "
            "your paper size.",
        images="01-hero.png, 02-whats-included.png, 03-value.png, 04-how-it-works.png (2000 x 2000 px). "
               "Upload in this order, 01 is your thumbnail.",
        files="maker-business-bundle.zip",
    ),
]


def render(d):
    included = "\n".join(f"• {i}" for i in d["included"])
    desc = (f"{d['intro']}\n\nWHAT'S INCLUDED\n{included}\n\nFILE FORMATS + SIZES\n{d['formats']}\n"
            + FOOTER.format(how=d["how"]))
    tags = "\n".join(f"{i}. {t} ({len(t)})" for i, t in enumerate(d["tags"], 1))
    imgs = d.get("images") or ("01-hero.png, 02-whats-included.png, 03-feature.png, 04-feature.png, "
            "05-how-it-works.png (2000 x 2000 px). Upload in this order, 01 is your thumbnail.")
    files = d.get("files", "the files from the product folder (not this listing folder)")
    return f"""# Etsy listing: {d['slug']}

## Title ({len(d['title'])}/140 characters)
{d['title']}

## Tags (13, each max 20 characters)
{tags}

Copy-paste: {', '.join(d['tags'])}

## Suggested price
**{d['price']}**. {d['price_note']}
These ranges are estimates, not live Etsy data. Search your main keyword on Etsy and check
what the top sellers charge before you publish.

## Listing images
{imgs}

## Description (paste into Etsy)
```
{desc.strip()}
```

## Listing settings
- Type: Digital files. Upload {files}.
- Who made it: I did. What is it: A finished product. When was it made: 2020 to 2026.
- AI disclosure: check Etsy's current Creativity Standards / AI policy and tick the box or add a note if it applies.
"""


def main():
    for d in LISTINGS:
        assert len(d["title"]) <= 140, (d["slug"], len(d["title"]))
        assert len(d["tags"]) == 13 and len(set(d["tags"])) == 13, d["slug"]
        for t in d["tags"]:
            assert len(t) <= 20, (d["slug"], t)
        folder = PRODUCTS / d["slug"] / "listing"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "listing.md").write_text(render(d))
        print(f"ok {d['slug']}: title {len(d['title'])} chars")


if __name__ == "__main__":
    main()

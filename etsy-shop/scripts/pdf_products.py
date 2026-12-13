"""Builds every printable PDF in US Letter and A4."""
from reportlab.lib.pagesizes import A4, letter
from reportlab.pdfgen import canvas

from brand import (BRAND_NAME, C, MARGIN, PRODUCTS, box, checkbox, checklist,
                   dot_grid, field, footer, header, section, spaced, stat_box,
                   table)

BOTTOM = 44  # keep content above the footer


def rows_fit(y, row_h=18, header_h=20, reserve=0):
    return int((y - BOTTOM - header_h - reserve) // row_h)


# ==========================================================================
# 1. Handmade Pricing Calculator (printable worksheets)
# ==========================================================================
P1 = "Handmade Pricing Calculator"


def p1_worksheet(c, w, h):
    cw = w - 2 * MARGIN
    y = header(c, w, h, "Product Pricing Worksheet", "Pricing calculator · worksheet")
    half = (cw - 16) / 2
    field(c, MARGIN, y, half, "Product")
    field(c, MARGIN + half + 16, y, half, "Date")
    y -= 26
    y = section(c, MARGIN, y, "Materials (cost per item)", 1)
    y = table(c, MARGIN, y, cw, [("Material", 3), ("Pack price", 1.3), ("Pack qty", 1.1),
                                  ("Used per item", 1.4), ("Cost per item", 1.5)],
              rows=10 if h > 800 else 9)
    c.setFont("SansSemi", 8)
    c.setFillColor(C["teal"])
    c.drawRightString(w - MARGIN - 90, y - 14, "Materials total  =")
    c.setStrokeColor(C["clay"])
    c.roundRect(w - MARGIN - 84, y - 20, 84, 18, 3)
    c.setFont("Sans", 6.5)
    c.setFillColor(C["muted"])
    c.drawString(MARGIN, y - 14, "Cost per item = pack price ÷ pack qty × used per item")
    y -= 40

    y = section(c, MARGIN, y, "Labor", 2)
    _formula_row(c, MARGIN, y, cw, ["Minutes to make", "÷ 60  ×", "Hourly rate", "=", "Labor cost"])
    y -= 52

    y = section(c, MARGIN, y, "Other costs per item", 3)
    third = (cw - 24) / 3
    for i, lbl in enumerate(["Packaging", "Overhead", "Other"]):
        stat_box(c, MARGIN + i * (third + 12), y, third, 36, lbl)
    y -= 52

    y = section(c, MARGIN, y, "Your price", 4)
    steps = [
        ("Total cost", "materials + labor + packaging + overhead + other"),
        ("Wholesale price", "total cost × 2"),
        ("Retail price", "wholesale × 2   (or × 2.5 for premium items)"),
        ("Estimated fees", "retail price × your marketplace fee %"),
        ("Profit per sale", "retail price − total cost − fees"),
    ]
    rh = min(34, (y - BOTTOM - 10) / len(steps))
    for lbl, hint in steps:
        c.setFont("SansMed", 8.5)
        c.setFillColor(C["ink"])
        c.drawString(MARGIN, y - 12, lbl)
        c.setFont("Sans", 7)
        c.setFillColor(C["muted"])
        c.drawString(MARGIN + 110, y - 12, hint)
        c.setStrokeColor(C["sage"])
        c.setFillColor(C["cream"])
        c.roundRect(w - MARGIN - 110, y - 20, 110, 19, 3, stroke=1, fill=1)
        y -= rh
    footer(c, w, P1)


def _formula_row(c, x, y, width, parts):
    boxes = [p for i, p in enumerate(parts) if i % 2 == 0]
    ops = [p for i, p in enumerate(parts) if i % 2 == 1]
    op_w = 46
    bw = (width - op_w * len(ops)) / len(boxes)
    cx = x
    for i, b in enumerate(boxes):
        stat_box(c, cx, y, bw, 34, b, fill="clay_light" if i == len(boxes) - 1 else "sage_light")
        cx += bw
        if i < len(ops):
            c.setFont("SansSemi", 8)
            c.setFillColor(C["teal"])
            c.drawCentredString(cx + op_w / 2, y - 20, ops[i])
            cx += op_w


def p1_research(c, w, h):
    cw = w - 2 * MARGIN
    y = header(c, w, h, "Price Research", "Pricing calculator · compare")
    field(c, MARGIN, y, cw, "Product I'm pricing")
    y -= 24
    n = rows_fit(y, 20, reserve=190)
    y = table(c, MARGIN, y, cw, [("Shop / listing", 3), ("Price", 1), ("Shipping", 1),
                                  ("Reviews", 1), ("What's different", 3)], rows=n, row_h=20)
    y -= 18
    third = (cw - 24) / 3
    for i, lbl in enumerate(["Lowest price seen", "Average price", "Highest price seen"]):
        stat_box(c, MARGIN + i * (third + 12), y, third, 40, lbl)
    y -= 54
    box(c, MARGIN, y, cw, y - BOTTOM, "My pricing decision + why")
    footer(c, w, P1)


def p1_cheatsheet(c, w, h):
    cw = w - 2 * MARGIN
    y = header(c, w, h, "Pricing Cheat Sheet", "Pricing calculator · reference")
    items = [
        ("Cost per item", "Materials + Labor + Packaging + Overhead",
         "Overhead = monthly costs you can't tie to one item (tools, software, electricity) ÷ items made per month."),
        ("Labor", "Minutes to make ÷ 60 × Hourly rate",
         "Pay yourself a real wage. Underpricing your time is the #1 reason makers burn out."),
        ("Wholesale price", "Cost per item × 2",
         "What a shop pays you if they stock your work. Never sell below this."),
        ("Retail price", "Wholesale price × 2  (2.5 for premium)",
         "What a customer pays you directly. Leaves room for sales, fees and wholesale later."),
        ("Marketplace fees", "Price × fee %  + fixed fees",
         "Fees change. Check your marketplace's current fee page and update the % you use."),
        ("Profit margin", "(Price − Cost − Fees) ÷ Price",
         "30%+ is a healthy goal for handmade. Under 15% means raise prices or cut costs."),
    ]
    rh = (y - BOTTOM - 120) / len(items)
    for lbl, formula, tip in items:
        c.setFillColor(C["sage_light"])
        c.roundRect(MARGIN, y - rh + 8, cw, rh - 8, 6, stroke=0, fill=1)
        c.setFont("Serif", 15)
        c.setFillColor(C["teal"])
        c.drawString(MARGIN + 14, y - 26, lbl)
        c.setFont("SansSemi", 9.5)
        c.setFillColor(C["clay"])
        c.drawString(MARGIN + 14, y - 42, formula)
        c.setFont("Sans", 7.5)
        c.setFillColor(C["ink"])
        c.drawString(MARGIN + 14, y - 56, tip)
        y -= rh
    y -= 6
    box(c, MARGIN, y, cw, y - BOTTOM, "My numbers: hourly rate, fee %, target margin")
    footer(c, w, P1)


# ==========================================================================
# 2. Craft Inventory Tracker (printables)
# ==========================================================================
P2 = "Craft Inventory Tracker"


def p2_supplies(c, w, h):
    cw = w - 2 * MARGIN
    y = header(c, w, h, "Supply Inventory", "Inventory tracker · supplies")
    half = (cw - 16) / 2
    field(c, MARGIN, y, half, "Category")
    field(c, MARGIN + half + 16, y, half, "Counted on")
    y -= 24
    table(c, MARGIN, y, cw, [("Item", 3), ("Supplier", 2), ("Unit cost", 1.1), ("In stock", 1.1),
                              ("Reorder at", 1.2), ("Reorder?", 1)], rows=rows_fit(y))
    footer(c, w, P2)


def p2_products(c, w, h):
    cw = w - 2 * MARGIN
    y = header(c, w, h, "Finished Product Inventory", "Inventory tracker · products")
    field(c, MARGIN, y, cw / 2 - 8, "Month")
    y -= 24
    table(c, MARGIN, y, cw, [("Product", 3), ("SKU", 1.2), ("Price", 1), ("Made", 0.9),
                              ("Sold", 0.9), ("On hand", 1), ("Make more?", 1.2)], rows=rows_fit(y))
    footer(c, w, P2)


def p2_reorder(c, w, h):
    cw = w - 2 * MARGIN
    y = header(c, w, h, "Reorder & Shopping List", "Inventory tracker · restock")
    field(c, MARGIN, y, cw / 2 - 8, "Order by")
    field(c, MARGIN + cw / 2 + 8, y, cw / 2 - 8, "Budget")
    y -= 24
    n = rows_fit(y, reserve=60)
    y = table(c, MARGIN, y, cw, [("✓", 0.5), ("Item", 3), ("Qty", 1), ("Supplier", 2),
                                  ("Est. cost", 1.2)], rows=n)
    # checkboxes in first column
    total_w = 7.7
    for i in range(n):
        checkbox(c, MARGIN + (cw * 0.5 / total_w) / 2 - 4, y + (n - i - 1) * 18 + 5)
    y -= 14
    stat_box(c, w - MARGIN - 180, y, 180, 38, "Estimated total")
    footer(c, w, P2)


def p2_suppliers(c, w, h):
    cw = w - 2 * MARGIN
    y = header(c, w, h, "Supplier Directory", "Inventory tracker · contacts")
    n = rows_fit(y, 28)
    table(c, MARGIN, y, cw, [("Supplier", 2), ("Website / contact", 3), ("Ships in", 1),
                              ("Min. order", 1.1), ("Notes", 2.4)], rows=n, row_h=28)
    footer(c, w, P2)


# ==========================================================================
# 3. Order & Profit Tracker (printables)
# ==========================================================================
P3 = "Order & Profit Tracker"


def p3_orders(c, w, h):
    cw = w - 2 * MARGIN
    y = header(c, w, h, "Order Log", "Order & profit tracker · orders")
    field(c, MARGIN, y, cw / 2 - 8, "Month")
    y -= 24
    table(c, MARGIN, y, cw, [("Date", 1), ("Order #", 1.3), ("Customer", 2.2), ("Item", 2.4),
                              ("Qty", 0.6), ("Total", 1), ("Shipped", 0.9)], rows=rows_fit(y))
    footer(c, w, P3)


def p3_monthly(c, w, h):
    cw = w - 2 * MARGIN
    y = header(c, w, h, "Monthly Sales Summary", "Order & profit tracker · month")
    half = (cw - 16) / 2
    field(c, MARGIN, y, half, "Month")
    field(c, MARGIN + half + 16, y, half, "Goal")
    y -= 22
    third = (cw - 24) / 3
    labels = ["Revenue", "Orders", "Avg. order", "Fees", "Costs + expenses", "Profit"]
    for i, lbl in enumerate(labels):
        col, row = i % 3, i // 3
        stat_box(c, MARGIN + col * (third + 12), y - row * 52, third, 42, lbl,
                 fill="clay_light" if lbl == "Profit" else "sage_light")
    y -= 112
    y = section(c, MARGIN, y, "Sales by week")
    y = table(c, MARGIN, y, cw, [("Week", 1), ("Orders", 1), ("Revenue", 1.2), ("Notes", 4)], rows=5,
              data=[[f"Week {i}"] for i in range(1, 6)])
    y -= 18
    y = section(c, MARGIN, y, "Best sellers")
    y = table(c, MARGIN, y, cw, [("#", 0.4), ("Product", 4), ("Units", 1), ("Revenue", 1.2)], rows=3,
              data=[["1"], ["2"], ["3"]])
    y -= 16
    half = (cw - 14) / 2
    box(c, MARGIN, y, half, y - BOTTOM, "What worked")
    box(c, MARGIN + half + 14, y, half, y - BOTTOM, "Next month I'll")
    footer(c, w, P3)


def p3_expenses(c, w, h):
    cw = w - 2 * MARGIN
    y = header(c, w, h, "Expense Log", "Order & profit tracker · expenses")
    field(c, MARGIN, y, cw / 2 - 8, "Month")
    y -= 24
    n = rows_fit(y, reserve=56)
    y = table(c, MARGIN, y, cw, [("Date", 1), ("Category", 1.8), ("Description", 3.4),
                                  ("Amount", 1.1), ("Receipt", 0.9)], rows=n)
    y -= 14
    stat_box(c, w - MARGIN - 180, y, 180, 38, "Total expenses")
    footer(c, w, P3)


def p3_year(c, w, h):
    cw = w - 2 * MARGIN
    y = header(c, w, h, "Yearly Profit Overview", "Order & profit tracker · year")
    field(c, MARGIN, y, cw / 2 - 8, "Year")
    y -= 24
    months = ["January", "February", "March", "April", "May", "June", "July", "August",
              "September", "October", "November", "December", "TOTAL"]
    y = table(c, MARGIN, y, cw, [("Month", 1.6), ("Orders", 1), ("Revenue", 1.3), ("Fees", 1.1),
                                  ("Expenses", 1.3), ("Profit", 1.3)], rows=13, row_h=26,
              data=[[m] for m in months])
    y -= 16
    box(c, MARGIN, y, cw, y - BOTTOM, "Wins this year + goals for next year")
    footer(c, w, P3)


# ==========================================================================
# 4. Craft Fair & Market Day Planner
# ==========================================================================
P4 = "Craft Fair & Market Planner"


def p4_cover(c, w, h):
    c.setFillColor(C["cream"])
    c.rect(0, 0, w, h, stroke=0, fill=1)
    c.setFillColor(C["sage_light"])
    c.circle(w * 0.85, h * 0.82, 150, stroke=0, fill=1)
    c.setFillColor(C["clay_light"])
    c.circle(w * 0.1, h * 0.12, 110, stroke=0, fill=1)
    spaced(c, w / 2, h * 0.62, "THE MAKER'S", "SansSemi", 10, C["clay"], 3, "center")
    c.setFillColor(C["teal"])
    c.setFont("Serif", 46)
    c.drawCentredString(w / 2, h * 0.55, "Craft Fair")
    c.drawCentredString(w / 2, h * 0.55 - 50, "& Market Planner")
    c.setStrokeColor(C["clay"])
    c.setLineWidth(1.5)
    c.line(w / 2 - 30, h * 0.55 - 74, w / 2 + 30, h * 0.55 - 74)
    c.setFont("Sans", 10)
    c.setFillColor(C["ink"])
    c.drawCentredString(w / 2, h * 0.55 - 98, "Plan it. Pack it. Sell it. Track it.")
    field(c, w / 2 - 130, h * 0.28, 260, "Event")
    field(c, w / 2 - 130, h * 0.28 - 28, 260, "Date")
    c.setFont("Sans", 7)
    c.setFillColor(C["muted"])
    c.drawCentredString(w / 2, 30, BRAND_NAME)


def p4_event(c, w, h):
    cw = w - 2 * MARGIN
    y = header(c, w, h, "Event Details", "Market planner · plan")
    half = (cw - 20) / 2
    left = ["Event name", "Date(s)", "Location", "Hours", "Setup from", "Booth #", "Booth fee"]
    right = ["Organizer", "Phone / email", "Booth size", "Indoor / outdoor", "Power available",
             "Parking / load-in", "Fee paid on"]
    for i, (a, b) in enumerate(zip(left, right)):
        field(c, MARGIN, y - i * 24, half, a)
        field(c, MARGIN + half + 20, y - i * 24, half, b)
    y -= len(left) * 24 + 8
    y = section(c, MARGIN, y, "Countdown checklist")
    cols = [
        ("4 weeks out", ["Confirm booth + pay fee", "List products to bring", "Order supplies",
                         "Plan booth layout"]),
        ("2 weeks out", ["Make + tag inventory", "Print signs + price list", "Test card reader",
                         "Post event on social"]),
        ("1 week out", ["Pack display kit", "Get cash float", "Charge devices", "Check weather"]),
        ("Day before", ["Load the car", "Pack food + water", "Set alarm", "Sleep early"]),
    ]
    colw = (cw - 3 * 12) / 4
    for i, (title, items) in enumerate(cols):
        x = MARGIN + i * (colw + 12)
        c.setFillColor(C["sage_light"])
        c.roundRect(x, y - 18, colw, 18, 3, stroke=0, fill=1)
        c.setFont("SansSemi", 7.5)
        c.setFillColor(C["teal"])
        c.drawString(x + 7, y - 12, title.upper())
        checklist(c, x + 4, y - 34, colw - 8, items, row_h=17, blanks=2)
    y -= 34 + 6 * 17 + 6
    box(c, MARGIN, y, cw, y - BOTTOM, "Notes")
    footer(c, w, P4)


def p4_packing(c, w, h):
    cw = w - 2 * MARGIN
    y = header(c, w, h, "Packing Checklist", "Market planner · pack")
    groups = [
        ("Booth + display", ["Table + tablecloth", "Tent + weights", "Display stands", "Mirror",
                             "Banner / sign", "Lighting + extension cord"]),
        ("Payments", ["Card reader (charged)", "Phone + charger", "Cash float", "Cash box",
                      "Payment QR sign", "Receipt book"]),
        ("Packaging", ["Bags", "Tissue paper", "Gift boxes", "Business cards", "Thank-you cards"]),
        ("Tools + repairs", ["Scissors", "Tape", "Zip ties", "Pens + markers", "Price tags",
                             "Clips + safety pins"]),
        ("Comfort", ["Chair", "Water + snacks", "Layers / jacket", "Sunscreen", "Hand sanitizer"]),
        ("Marketing", ["Email signup sheet", "Social media sign", "Discount cards", "Samples"]),
    ]
    colw = (cw - 20) / 2
    col_y = [y, y]
    for i, (title, items) in enumerate(groups):
        col = i % 2
        x = MARGIN + col * (colw + 20)
        yy = col_y[col]
        yy = section(c, x, yy, title)
        yy = checklist(c, x, yy - 2, colw, items, row_h=15, blanks=2) - 10
        col_y[col] = yy
    footer(c, w, P4)


def p4_layout(c, w, h):
    cw = w - 2 * MARGIN
    y = header(c, w, h, "Booth Layout", "Market planner · design")
    half = (cw - 16) / 2
    field(c, MARGIN, y, half, "Booth size")
    field(c, MARGIN + half + 16, y, half, "Table size")
    y -= 22
    grid_h = (y - BOTTOM) * 0.66
    c.setStrokeColor(C["sage"])
    c.setLineWidth(0.9)
    c.roundRect(MARGIN, y - grid_h, cw, grid_h, 6)
    dot_grid(c, MARGIN, y, cw, grid_h)
    spaced(c, w / 2, y + 4, "BACK OF BOOTH", "SansSemi", 6.5, C["muted"], 1.5, "center")
    c.setFillColor(C["clay_light"])
    c.roundRect(w / 2 - 70, y - grid_h - 8, 140, 16, 8, stroke=0, fill=1)
    spaced(c, w / 2, y - grid_h - 3, "CUSTOMERS / AISLE", "SansSemi", 6.5, C["clay"], 1.5, "center")
    y -= grid_h + 24
    half = (cw - 14) / 2
    box(c, MARGIN, y, half, y - BOTTOM, "Eye-level best sellers")
    box(c, MARGIN + half + 14, y, half, y - BOTTOM, "Signs + pricing")
    footer(c, w, P4)


def p4_tally(c, w, h):
    cw = w - 2 * MARGIN
    y = header(c, w, h, "Inventory & Sales Tally", "Market planner · sell")
    field(c, MARGIN, y, cw / 2 - 8, "Event")
    y -= 24
    table(c, MARGIN, y, cw, [("Product", 2.6), ("Price", 0.9), ("Brought", 1), ("Tally marks", 3),
                              ("Sold", 0.8), ("Left", 0.8), ("Revenue", 1.1)],
          rows=rows_fit(y, 24), row_h=24)
    footer(c, w, P4)


def p4_recap(c, w, h):
    cw = w - 2 * MARGIN
    y = header(c, w, h, "End-of-Day Recap", "Market planner · review")
    third = (cw - 24) / 3
    money = ["Starting cash", "Cash sales", "Card sales", "Other payments", "Total sales",
             "Booth fee", "Other costs", "Ending cash", "Profit"]
    for i, lbl in enumerate(money):
        col, row = i % 3, i // 3
        stat_box(c, MARGIN + col * (third + 12), y - row * 50, third, 40, lbl,
                 fill="clay_light" if lbl == "Profit" else "sage_light")
    y -= 158
    third_w = (cw - 24) / 3
    for i, lbl in enumerate(["Customers (approx.)", "Email signups", "Custom orders taken"]):
        field(c, MARGIN + i * (third_w + 12), y, third_w, lbl)
    y -= 22
    y = section(c, MARGIN, y, "Rate this event")
    for i, lbl in enumerate(["Sales", "Foot traffic", "Organization", "Would I return?"]):
        x = MARGIN + i * (cw / 4)
        c.setFont("SansMed", 8)
        c.setFillColor(C["ink"])
        c.drawString(x, y - 2, lbl)
        for s in range(5):
            c.setStrokeColor(C["clay"])
            c.circle(x + 6 + s * 14, y - 14, 4.5)
    y -= 34
    half = (cw - 14) / 2
    hh = (y - BOTTOM - 14) / 2
    box(c, MARGIN, y, half, hh, "Best sellers")
    box(c, MARGIN + half + 14, y, half, hh, "Customers asked for")
    box(c, MARGIN, y - hh - 14, half, hh, "What went well")
    box(c, MARGIN + half + 14, y - hh - 14, half, hh, "Change next time")
    footer(c, w, P4)


# ==========================================================================
PRODUCTS_PDF = {
    "handmade-pricing-calculator": ("pricing-worksheets", [p1_worksheet, p1_research, p1_cheatsheet]),
    "craft-inventory-tracker": ("inventory-printables", [p2_supplies, p2_products, p2_reorder, p2_suppliers]),
    "order-and-profit-tracker": ("order-profit-printables", [p3_orders, p3_monthly, p3_expenses, p3_year]),
    "craft-fair-market-planner": ("craft-fair-market-planner", [p4_cover, p4_event, p4_packing, p4_layout,
                                                                p4_tally, p4_recap]),
}


def build():
    out = []
    for slug, (fname, pages) in PRODUCTS_PDF.items():
        folder = PRODUCTS / slug
        folder.mkdir(parents=True, exist_ok=True)
        for size_name, size in (("US-Letter", letter), ("A4", A4)):
            path = folder / f"{fname}-{size_name}.pdf"
            cv = canvas.Canvas(str(path), pagesize=size)
            cv.setTitle(f"{fname.replace('-', ' ').title()} ({size_name})")
            cv.setAuthor(BRAND_NAME)
            for draw in pages:
                draw(cv, *size)
                cv.showPage()
            cv.save()
            out.append(path)
    return out


if __name__ == "__main__":
    for p in build():
        print(p.relative_to(PRODUCTS.parent))

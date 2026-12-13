"""Builds the Excel / Google Sheets templates with working formulas."""
from datetime import date

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from brand import BRAND_NAME, PALETTE, PRODUCTS

FONT = "Arial"  # safe in Excel + Google Sheets on every computer
hexc = lambda k: PALETTE[k].lstrip("#").upper()
FILL = {k: PatternFill("solid", fgColor=hexc(k)) for k in PALETTE}
WHITE = PatternFill("solid", fgColor="FFFFFF")
THIN = Side(style="thin", color=hexc("line"))
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
MONEY = "#,##0.00"
PCT = "0.0%"
DATE = "yyyy-mm-dd"


def f(size=10, bold=False, color="ink", italic=False):
    return Font(name=FONT, size=size, bold=bold, color=hexc(color), italic=italic)


def sheet_title(ws, title, subtitle, width_cols):
    ws.sheet_view.showGridLines = False
    ws["A1"] = BRAND_NAME.upper()
    ws["A1"].font = f(8, True, "clay")
    ws["A2"] = title
    ws["A2"].font = f(18, True, "teal")
    ws["A3"] = subtitle
    ws["A3"].font = f(9, color="muted", italic=True)
    ws.row_dimensions[2].height = 28
    for col in range(1, width_cols + 1):
        ws.cell(row=4, column=col).border = Border(bottom=Side(style="medium", color=hexc("sage")))


def header_row(ws, row, headers, widths):
    for i, (h, wd) in enumerate(zip(headers, widths), start=1):
        cell = ws.cell(row=row, column=i, value=h)
        cell.font = f(9, True, "teal")
        cell.fill = FILL["sage_light"]
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
        ws.column_dimensions[get_column_letter(i)].width = wd
    ws.row_dimensions[row].height = 32
    ws.freeze_panes = ws.cell(row=row + 1, column=1)


def style_body(ws, first, last, ncols, input_cols, fmts):
    """input_cols get the cream 'type here' fill, others are formula cells."""
    for r in range(first, last + 1):
        for cidx in range(1, ncols + 1):
            cell = ws.cell(row=r, column=cidx)
            cell.border = BORDER
            letter = get_column_letter(cidx)
            if letter in input_cols:
                cell.fill = FILL["cream"]
                cell.font = f(10)
            else:
                cell.fill = WHITE
                cell.font = f(10, color="teal")
            if letter in fmts:
                cell.number_format = fmts[letter]


def instructions(wb, title, steps, extra=None):
    ws = wb.active
    ws.title = "Start Here"
    sheet_title(ws, title, "Read me first. Takes 2 minutes.", 6)
    ws.column_dimensions["A"].width = 4
    ws.column_dimensions["B"].width = 100
    r = 6
    key = [("Cream cells", "cream", "Type here. These are your inputs."),
           ("White cells", None, "Calculate automatically. Don't type over them.")]
    for label, fill, text in key:
        ws.cell(row=r, column=1).fill = FILL[fill] if fill else WHITE
        ws.cell(row=r, column=1).border = BORDER
        ws.cell(row=r, column=2, value=f"{label}: {text}").font = f(10, True)
        r += 1
    r += 1
    ws.cell(row=r, column=2, value="HOW TO USE").font = f(9, True, "clay")
    r += 1
    for i, step in enumerate(steps, 1):
        ws.cell(row=r, column=1, value=i).font = f(11, True, "teal")
        c = ws.cell(row=r, column=2, value=step)
        c.font = f(10)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = 30
        r += 1
    r += 1
    notes = (extra or []) + [
        "Google Sheets: upload this file to Google Drive, then open it with Google Sheets "
        "(File > Save as Google Sheets). Everything keeps working.",
        "The example rows are there to show you how it works. Delete them or type over them.",
        "This template is for your own business use. Please don't share or resell it.",
    ]
    ws.cell(row=r, column=2, value="GOOD TO KNOW").font = f(9, True, "clay")
    r += 1
    for n in notes:
        c = ws.cell(row=r, column=2, value="•  " + n)
        c.font = f(10, color="muted")
        c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = 30
        r += 1
    return ws


def settings_sheet(wb, rows, note):
    """rows = [(label, value, fmt, help)]. Returns {label: absolute ref}."""
    ws = wb.create_sheet("Settings")
    sheet_title(ws, "Settings", note, 3)
    header_row(ws, 6, ["Setting", "Value", "What it means"], [34, 14, 70])
    ws.freeze_panes = None
    refs = {}
    for i, (label, value, fmt, helptext) in enumerate(rows, start=7):
        ws.cell(row=i, column=1, value=label).font = f(10, True)
        v = ws.cell(row=i, column=2, value=value)
        v.fill = FILL["cream"]
        v.number_format = fmt
        v.font = f(10)
        ws.cell(row=i, column=3, value=helptext).font = f(9, color="muted")
        for col in (1, 2, 3):
            ws.cell(row=i, column=col).border = BORDER
        refs[label] = f"Settings!$B${i}"
    return ws, refs


def lists_sheet(wb, lists):
    ws = wb.create_sheet("Lists")
    sheet_title(ws, "Dropdown Lists", "Edit these lists to change the dropdown choices.", len(lists))
    refs = {}
    for ci, (name, items) in enumerate(lists.items(), start=1):
        header_row(ws, 6, [n for n in lists], [22] * len(lists))
        ws.freeze_panes = None
        for ri, item in enumerate(items, start=7):
            c = ws.cell(row=ri, column=ci, value=item)
            c.fill = FILL["cream"]
            c.border = BORDER
            c.font = f(10)
        col = get_column_letter(ci)
        refs[name] = f"Lists!${col}$7:${col}$40"
    return refs


def dropdown(ws, ref, rng):
    dv = DataValidation(type="list", formula1=f"={ref}", allow_blank=True)
    dv.error = "Pick from the list (edit choices on the Lists tab)."
    ws.add_data_validation(dv)
    dv.add(rng)


def kpi(ws, cell, label, formula, fmt, fill="sage_light"):
    """Two-row KPI tile: label above, value below."""
    col = ws[cell].column
    row = ws[cell].row
    lab = ws.cell(row=row, column=col, value=label.upper())
    lab.font = f(8, True, "teal")
    lab.fill = FILL[fill]
    val = ws.cell(row=row + 1, column=col, value=formula)
    val.font = f(16, True, "teal")
    val.fill = FILL[fill]
    val.number_format = fmt
    val.alignment = Alignment(horizontal="left")
    ws.row_dimensions[row + 1].height = 26


# ==========================================================================
# 1. Handmade Pricing Calculator
# ==========================================================================
def build_pricing():
    wb = Workbook()
    instructions(wb, "Handmade Pricing Calculator", [
        "Open the Settings tab. Set your hourly rate, price multipliers, target profit margin "
        "and your marketplace fees.",
        "Open Materials. For each product list the materials: what you paid for a pack, how many "
        "are in it, and how many you use per item. Cost per item calculates for you.",
        "Open Pricing Calculator. Type the product name EXACTLY as on the Materials tab, and its "
        "materials cost pulls in automatically.",
        "Add packaging, minutes to make and overhead. You get wholesale, retail and a "
        "target-margin price instantly.",
        "Type the price you'll actually charge in 'Your price'. You'll see fees, profit and margin. "
        "Red means you're losing money on it.",
    ], extra=["Marketplace fees change. The Settings tab has example numbers. Check your "
              "marketplace's current fee page and update them."])

    _, s = settings_sheet(wb, [
        ("Hourly rate (pay yourself)", 20, MONEY, "What your time is worth per hour."),
        ("Wholesale multiplier", 2, "0.0", "Wholesale = total cost × this. 2 is the maker standard."),
        ("Retail multiplier", 2, "0.0", "Retail = wholesale × this. Use 2 to 2.5."),
        ("Target profit margin", 0.30, "0%", "Profit you want to keep from each sale, after fees."),
        ("Transaction fee %", 0.065, PCT, "Example value. Check your marketplace's current fees."),
        ("Payment processing %", 0.03, PCT, "Example value. Varies by country."),
        ("Payment processing fixed fee", 0.25, MONEY, "Example value. Fixed amount per order."),
        ("Listing fee per sale", 0.20, MONEY, "Example value. Charged again when an item sells."),
    ], "Your numbers. Every calculation uses these.")
    rate, wm, rm, margin = (s["Hourly rate (pay yourself)"], s["Wholesale multiplier"],
                            s["Retail multiplier"], s["Target profit margin"])
    tf, pp, pf, lf = (s["Transaction fee %"], s["Payment processing %"],
                      s["Payment processing fixed fee"], s["Listing fee per sale"])

    # --- Materials
    m = wb.create_sheet("Materials")
    sheet_title(m, "Materials Cost Helper", "List every material per product. Cost per item is calculated.", 7)
    header_row(m, 6, ["Product", "Material", "Pack price", "Pack quantity", "Unit",
                      "Used per item", "Cost per item"], [26, 26, 13, 13, 10, 13, 14])
    first, last = 7, 106
    style_body(m, first, last, 7, "ABCDEF", {"C": MONEY, "D": "0.##", "F": "0.##", "G": MONEY})
    examples = [
        ("Soy Candle 8oz", "Soy wax", 32.00, 160, "oz", 7),
        ("Soy Candle 8oz", "Fragrance oil", 18.00, 16, "oz", 0.6),
        ("Soy Candle 8oz", "Amber jar", 30.00, 12, "pcs", 1),
        ("Soy Candle 8oz", "Cotton wick", 6.00, 100, "pcs", 1),
        ("Soy Candle 8oz", "Label", 9.00, 90, "pcs", 1),
        ("Beaded Bracelet", "Glass beads", 12.00, 600, "pcs", 22),
        ("Beaded Bracelet", "Stretch cord", 7.00, 50, "m", 0.25),
        ("Beaded Bracelet", "Charm", 10.00, 20, "pcs", 1),
        ("Crochet Beanie", "Yarn (skein)", 8.50, 1, "skein", 1),
        ("Crochet Beanie", "Faux fur pom", 15.00, 10, "pcs", 1),
    ]
    for i, row in enumerate(examples, start=first):
        for j, v in enumerate(row, start=1):
            m.cell(row=i, column=j, value=v)
    for r in range(first, last + 1):
        m.cell(row=r, column=7, value=f'=IF(OR(C{r}="",D{r}="",D{r}=0),"",C{r}/D{r}*F{r})')

    # --- Calculator
    p = wb.create_sheet("Pricing Calculator", 1)
    sheet_title(p, "Pricing Calculator", "Cream = type here. White = calculated for you.", 15)
    headers = ["Product", "Materials cost", "Packaging", "Minutes to make", "Hourly rate",
               "Labor cost", "Overhead per item", "TOTAL COST", "Wholesale price",
               "Suggested retail", "Price for target margin", "YOUR PRICE", "Fees at your price",
               "Profit per sale", "Profit margin"]
    header_row(p, 6, headers, [24, 12, 11, 11, 10, 11, 11, 12, 12, 12, 13, 12, 12, 12, 11])
    first, last = 7, 56
    style_body(p, first, last, 15, "ACDEGL",
               {c: MONEY for c in "BCEFGHIJKLMN"} | {"D": "0", "O": PCT})
    for col in "HL":
        for r in range(first, last + 1):
            p[f"{col}{r}"].font = f(10, True, "teal" if col == "H" else "ink")
    ex = [("Soy Candle 8oz", 0.75, 25, 0.60, 28), ("Beaded Bracelet", 0.40, 20, 0.35, 18),
          ("Crochet Beanie", 0.90, 95, 0.75, 38)]
    for r in range(first, last + 1):
        A = f'A{r}'
        p[f"B{r}"] = f'=IF({A}="","",SUMIF(Materials!$A$7:$A$106,{A},Materials!$G$7:$G$106))'
        p[f"E{r}"] = f'=IF({A}="","",{rate})'
        p[f"F{r}"] = f'=IF({A}="","",D{r}/60*E{r})'
        p[f"H{r}"] = f'=IF({A}="","",B{r}+C{r}+F{r}+G{r})'
        p[f"I{r}"] = f'=IF({A}="","",H{r}*{wm})'
        p[f"J{r}"] = f'=IF({A}="","",I{r}*{rm})'
        p[f"K{r}"] = f'=IF({A}="","",(H{r}+{pf}+{lf})/(1-{tf}-{pp}-{margin}))'
        p[f"M{r}"] = f'=IF(OR({A}="",L{r}=""),"",L{r}*({tf}+{pp})+{pf}+{lf})'
        p[f"N{r}"] = f'=IF(OR({A}="",L{r}=""),"",L{r}-H{r}-M{r})'
        p[f"O{r}"] = f'=IF(OR({A}="",L{r}="",L{r}=0),"",N{r}/L{r})'
    for i, (name, pack, mins, over, price) in enumerate(ex, start=first):
        p[f"A{i}"], p[f"C{i}"], p[f"D{i}"], p[f"G{i}"], p[f"L{i}"] = name, pack, mins, over, price
    rng = f"N{first}:O{last}"
    p.conditional_formatting.add(f"N{first}:N{last}", CellIsRule(
        operator="lessThan", formula=["0"], fill=PatternFill("solid", fgColor="F4C7C3"),
        font=Font(name=FONT, color="9C2B23", bold=True)))
    p.conditional_formatting.add(f"O{first}:O{last}", FormulaRule(
        formula=[f'AND(O{first}<>"",O{first}<{margin})'], fill=FILL["clay_light"]))
    p.conditional_formatting.add(f"O{first}:O{last}", FormulaRule(
        formula=[f'AND(O{first}<>"",O{first}>={margin})'], fill=FILL["sage_light"]))
    num = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=True)
    num.error = "Enter a number of 0 or more."
    p.add_data_validation(num)
    num.add(f"C{first}:G{last}")
    num.add(f"L{first}:L{last}")
    p["A58"] = ("Price for target margin = the price that leaves your target margin after fees. "
                "Profit cell turns red if you lose money. Margin is green at or above your target.")
    p["A58"].font = f(9, color="muted", italic=True)
    wb.active = 1
    return wb


# ==========================================================================
# 2. Craft Inventory Tracker
# ==========================================================================
def build_inventory():
    wb = Workbook()
    instructions(wb, "Craft Inventory Tracker", [
        "Open Lists and change the supply categories to match your craft.",
        "Open Supplies. Add every material, what it costs per unit, how many you have and the "
        "level where you want to reorder. Status flags REORDER automatically.",
        "Open Products. Add each finished product, how many you've made and sold. On hand, "
        "stock value and MAKE MORE alerts calculate for you.",
        "Check the Dashboard any time for your stock value and what needs reordering.",
        "Do a quick count once a month and update the numbers (and the Last updated date).",
    ])
    cats = lists_sheet(wb, {"Supply categories": [
        "Raw materials", "Packaging", "Shipping supplies", "Labels & printing", "Tools",
        "Findings & hardware", "Other"]})["Supply categories"]

    s = wb.create_sheet("Supplies", 1)
    sheet_title(s, "Supplies Inventory", "Track materials and get reorder alerts.", 10)
    header_row(s, 6, ["Item", "Category", "Supplier", "Unit", "Cost per unit", "In stock",
                      "Reorder at", "Status", "Stock value", "Last updated"],
               [26, 18, 18, 9, 12, 10, 10, 11, 12, 13])
    first, last = 7, 206
    style_body(s, first, last, 10, "ABCDEFGJ",
               {"E": MONEY, "F": "0.##", "G": "0.##", "I": MONEY, "J": DATE})
    d = date(2027, 1, 5)
    ex = [("Soy wax flakes", "Raw materials", "Wax Supply Co", "lb", 3.20, 18, 10),
          ("Fragrance oil, cedar", "Raw materials", "Scent Lab", "oz", 1.15, 6, 8),
          ("Amber jars 8oz", "Packaging", "Jar Depot", "pcs", 2.50, 40, 24),
          ("Cotton wicks", "Raw materials", "Wax Supply Co", "pcs", 0.06, 220, 100),
          ("Kraft mailer boxes", "Shipping supplies", "Box Hub", "pcs", 0.85, 15, 25),
          ("Product labels", "Labels & printing", "Print Shop", "pcs", 0.10, 300, 100),
          ("Tissue paper", "Packaging", "Box Hub", "sheet", 0.05, 90, 50)]
    for i, row in enumerate(ex, start=first):
        for j, v in enumerate(row, start=1):
            s.cell(row=i, column=j, value=v)
        s.cell(row=i, column=10, value=d)
    for r in range(first, last + 1):
        s[f"H{r}"] = f'=IF(A{r}="","",IF(F{r}<=G{r},"REORDER","OK"))'
        s[f"I{r}"] = f'=IF(A{r}="","",E{r}*F{r})'
        s[f"H{r}"].alignment = Alignment(horizontal="center")
    dropdown(s, cats, f"B{first}:B{last}")
    s.conditional_formatting.add(f"H{first}:H{last}", CellIsRule(
        operator="equal", formula=['"REORDER"'], fill=FILL["clay"], font=Font(name=FONT, bold=True, color="FFFFFF")))
    s.conditional_formatting.add(f"H{first}:H{last}", CellIsRule(
        operator="equal", formula=['"OK"'], fill=FILL["sage_light"]))

    pr = wb.create_sheet("Products", 2)
    sheet_title(pr, "Finished Products", "Know what's on the shelf and what to make next.", 11)
    header_row(pr, 6, ["Product", "SKU", "Price", "Cost to make", "Made", "Sold", "On hand",
                       "Make more at", "Status", "Retail value", "Cost value"],
               [26, 12, 10, 12, 9, 9, 10, 12, 13, 12, 12])
    first2, last2 = 7, 106
    style_body(pr, first2, last2, 11, "ABCDEFH",
               {"C": MONEY, "D": MONEY, "E": "0", "F": "0", "G": "0", "H": "0", "J": MONEY, "K": MONEY})
    ex2 = [("Cedar Soy Candle 8oz", "CND-CED-8", 28, 7.10, 40, 31, 6),
           ("Lavender Soy Candle 8oz", "CND-LAV-8", 28, 7.10, 30, 12, 6),
           ("Wax Melt 6-pack", "MLT-6", 12, 2.40, 50, 22, 10),
           ("Candle Gift Set", "SET-3", 64, 19.50, 10, 9, 3)]
    for i, row in enumerate(ex2, start=first2):
        for j, v in enumerate(row[:6], start=1):
            pr.cell(row=i, column=j, value=v)
        pr.cell(row=i, column=8, value=row[6])
    for r in range(first2, last2 + 1):
        pr[f"G{r}"] = f'=IF(A{r}="","",E{r}-F{r})'
        pr[f"I{r}"] = f'=IF(A{r}="","",IF(G{r}<=H{r},"MAKE MORE","OK"))'
        pr[f"J{r}"] = f'=IF(A{r}="","",C{r}*G{r})'
        pr[f"K{r}"] = f'=IF(A{r}="","",D{r}*G{r})'
        pr[f"I{r}"].alignment = Alignment(horizontal="center")
    pr.conditional_formatting.add(f"I{first2}:I{last2}", CellIsRule(
        operator="equal", formula=['"MAKE MORE"'], fill=FILL["clay"], font=Font(name=FONT, bold=True, color="FFFFFF")))
    pr.conditional_formatting.add(f"I{first2}:I{last2}", CellIsRule(
        operator="equal", formula=['"OK"'], fill=FILL["sage_light"]))

    db = wb.create_sheet("Dashboard", 1)
    sheet_title(db, "Inventory Dashboard", "Updates automatically from Supplies and Products.", 6)
    for col in "ABCDEF":
        db.column_dimensions[col].width = 20
    sup, prd = f"Supplies!$A${first}:$A${last}", f"Products!$A${first2}:$A${last2}"
    kpi(db, "A6", "Supply stock value", f"=SUM(Supplies!$I${first}:$I${last})", MONEY)
    kpi(db, "C6", "Supplies to reorder", f'=COUNTIF(Supplies!$H${first}:$H${last},"REORDER")', "0", "clay_light")
    kpi(db, "E6", "Supply items tracked", f'=COUNTA({sup})', "0")
    kpi(db, "A9", "Products on hand", f"=SUM(Products!$G${first2}:$G${last2})", "0")
    kpi(db, "C9", "Products to make", f'=COUNTIF(Products!$I${first2}:$I${last2},"MAKE MORE")', "0", "clay_light")
    kpi(db, "E9", "Retail value on hand", f"=SUM(Products!$J${first2}:$J${last2})", MONEY)
    db["A12"] = "SUPPLY VALUE BY CATEGORY"
    db["A12"].font = f(9, True, "clay")
    header_row(db, 13, ["Category", "Items", "Stock value", "To reorder"], [24, 12, 16, 14])
    db.freeze_panes = None
    for i in range(7):
        r = 14 + i
        db[f"A{r}"] = f"=IF(INDEX({cats},{i + 1})=\"\",\"\",INDEX({cats},{i + 1}))"
        db[f"B{r}"] = f'=IF(A{r}="","",COUNTIF(Supplies!$B${first}:$B${last},A{r}))'
        db[f"C{r}"] = f'=IF(A{r}="","",SUMIF(Supplies!$B${first}:$B${last},A{r},Supplies!$I${first}:$I${last}))'
        db[f"D{r}"] = (f'=IF(A{r}="","",COUNTIFS(Supplies!$B${first}:$B${last},A{r},'
                       f'Supplies!$H${first}:$H${last},"REORDER"))')
        for col in "ABCD":
            db[f"{col}{r}"].border = BORDER
            db[f"{col}{r}"].font = f(10, color="teal")
        db[f"C{r}"].number_format = MONEY
    wb.active = 1
    return wb


# ==========================================================================
# 3. Order & Profit Tracker
# ==========================================================================
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def build_orders():
    wb = Workbook()
    instructions(wb, "Order & Profit Tracker", [
        "Open Settings. Type the year you're tracking and your marketplace fees.",
        "Log every sale on the Orders tab, one row per order. Pick the channel from the dropdown. "
        "Marketplace fees fill in automatically when the channel is 'Etsy'. For other channels "
        "type the fees in 'Other fees'.",
        "Log every business cost on the Expenses tab (supplies, ads, software, market fees...).",
        "The Dashboard shows revenue, costs and real profit for every month, plus a chart.",
        "Update it weekly. 10 minutes a week and tax time gets way easier.",
    ], extra=["Fee percentages on Settings are example numbers. Check your marketplace's "
              "current fee page and update them.",
              "This is a simple tracker, not tax or accounting advice."])
    _, s = settings_sheet(wb, [
        ("Year to track", 2027, "0", "The Dashboard shows this year."),
        ("Transaction fee %", 0.065, PCT, "Example value. Applied to the order total."),
        ("Payment processing %", 0.03, PCT, "Example value."),
        ("Payment processing fixed fee", 0.25, MONEY, "Example value, per order."),
        ("Listing fee per item sold", 0.20, MONEY, "Example value, per item."),
    ], "Your numbers. The Orders and Dashboard tabs use these.")
    yr = s["Year to track"]
    tf, pp, pf, lf = (s["Transaction fee %"], s["Payment processing %"],
                      s["Payment processing fixed fee"], s["Listing fee per item sold"])
    L = lists_sheet(wb, {
        "Channels": ["Etsy", "Website", "Market / fair", "Instagram", "Wholesale", "Other"],
        "Order status": ["New", "In progress", "Shipped", "Delivered", "Refunded"],
        "Expense categories": ["Materials", "Packaging", "Shipping labels", "Advertising",
                               "Software & apps", "Equipment", "Market & booth fees", "Other"],
    })

    o = wb.create_sheet("Orders", 1)
    sheet_title(o, "Orders", "One row per order. Cream = type here.", 16)
    headers = ["Date", "Order #", "Customer", "Channel", "Product", "Qty", "Item price",
               "Shipping charged", "Discount", "Order total", "Marketplace fees", "Other fees",
               "Shipping cost", "Materials cost", "Profit", "Status"]
    header_row(o, 6, headers, [12, 12, 18, 14, 24, 6, 10, 11, 10, 11, 12, 10, 11, 11, 11, 12])
    first, last = 7, 1006
    style_body(o, first, last, 16, "ABCDEFGHILMNP",
               {"A": DATE, "F": "0"} | {c: MONEY for c in "GHIJKLMNO"})
    ex = [
        (date(2027, 1, 4), "1001", "Jamie R.", "Etsy", "Cedar Soy Candle 8oz", 2, 28, 5.50, 0, 4.60, 14.20, "Delivered"),
        (date(2027, 1, 11), "1002", "Priya S.", "Etsy", "Candle Gift Set", 1, 64, 0, 6.40, 6.10, 19.50, "Delivered"),
        (date(2027, 1, 19), "1003", "Market sale", "Market / fair", "Wax Melt 6-pack", 4, 12, 0, 0, 0, 9.60, "Delivered"),
        (date(2027, 2, 2), "1004", "Ana M.", "Website", "Lavender Soy Candle 8oz", 1, 28, 5.50, 0, 4.60, 7.10, "Delivered"),
        (date(2027, 2, 9), "1005", "Leo T.", "Etsy", "Cedar Soy Candle 8oz", 3, 28, 6.50, 4.20, 5.10, 21.30, "Shipped"),
        (date(2027, 2, 14), "1006", "Cafe Linden", "Wholesale", "Cedar Soy Candle 8oz", 12, 14, 0, 0, 12.80, 85.20, "Shipped"),
        (date(2027, 3, 3), "1007", "Sam K.", "Etsy", "Wax Melt 6-pack", 2, 12, 4.50, 0, 4.20, 4.80, "In progress"),
        (date(2027, 3, 8), "1008", "Rosa D.", "Instagram", "Candle Gift Set", 1, 64, 6.00, 0, 6.10, 19.50, "New"),
    ]
    other_fee_col = {"Website": 2.10, "Instagram": 2.05}
    for i, (dt, num, cust, ch, prod, q, price, ship, disc, shipcost, mat, st) in enumerate(ex, start=first):
        vals = {"A": dt, "B": num, "C": cust, "D": ch, "E": prod, "F": q, "G": price, "H": ship,
                "I": disc, "L": other_fee_col.get(ch, 0), "M": shipcost, "N": mat, "P": st}
        for col, v in vals.items():
            o[f"{col}{i}"] = v
    for r in range(first, last + 1):
        o[f"J{r}"] = f'=IF(A{r}="","",F{r}*G{r}+H{r}-I{r})'
        o[f"K{r}"] = f'=IF(A{r}="","",IF(D{r}="Etsy",J{r}*({tf}+{pp})+{pf}+{lf}*F{r},0))'
        o[f"O{r}"] = f'=IF(A{r}="","",J{r}-K{r}-L{r}-M{r}-N{r})'
    dropdown(o, L["Channels"], f"D{first}:D{last}")
    dropdown(o, L["Order status"], f"P{first}:P{last}")
    o.conditional_formatting.add(f"O{first}:O{last}", CellIsRule(
        operator="lessThan", formula=["0"], fill=PatternFill("solid", fgColor="F4C7C3")))

    e = wb.create_sheet("Expenses", 2)
    sheet_title(e, "Expenses", "Every business cost that isn't tied to one order.", 6)
    header_row(e, 6, ["Date", "Category", "Description", "Amount", "Paid with", "Receipt saved?"],
               [12, 20, 34, 12, 14, 14])
    efirst, elast = 7, 1006
    style_body(e, efirst, elast, 6, "ABCDEF", {"A": DATE, "D": MONEY})
    exp = [(date(2027, 1, 2), "Materials", "Wax + wicks restock", 86.40, "Card", "Yes"),
           (date(2027, 1, 15), "Software & apps", "Design app subscription", 12.99, "Card", "Yes"),
           (date(2027, 1, 19), "Market & booth fees", "Winter makers market booth", 45, "Cash", "Yes"),
           (date(2027, 2, 6), "Advertising", "Marketplace ads", 30, "Card", "Yes"),
           (date(2027, 2, 20), "Packaging", "Mailer boxes x50", 42.50, "Card", "No"),
           (date(2027, 3, 1), "Equipment", "Pouring pitcher", 24.99, "Card", "Yes")]
    for i, row in enumerate(exp, start=efirst):
        for j, v in enumerate(row, start=1):
            e.cell(row=i, column=j, value=v)
    dropdown(e, L["Expense categories"], f"B{efirst}:B{elast}")
    yn = DataValidation(type="list", formula1='"Yes,No"', allow_blank=True)
    e.add_data_validation(yn)
    yn.add(f"F{efirst}:F{elast}")

    db = wb.create_sheet("Dashboard", 1)
    sheet_title(db, "Profit Dashboard", "Updates automatically. Change the year on the Settings tab.", 9)
    widths = [12, 10, 13, 13, 12, 13, 13, 13, 13]
    hdr = ["Month", "Orders", "Revenue", "Marketplace fees", "Other fees", "Shipping costs",
           "Materials", "Expenses", "NET PROFIT"]
    ORD = lambda col: f"Orders!${col}${first}:${col}${last}"
    EXP = lambda col: f"Expenses!${col}${efirst}:${col}${elast}"
    kpi(db, "A6", "Year", f"={yr}", "0")
    kpi(db, "C6", "Revenue", "=C27", MONEY)
    kpi(db, "E6", "Net profit", "=I27", MONEY, "clay_light")
    kpi(db, "G6", "Orders", "=B27", "0")
    kpi(db, "I6", "Avg. order", '=IF(B27=0,0,C27/B27)', MONEY)
    db["A10"] = "PROFIT BY MONTH"
    db["A10"].font = f(9, True, "clay")
    header_row(db, 14, hdr, widths)
    db.freeze_panes = None
    # move header to row 14 and rows 15-26 = months, 27 = total
    for i, mname in enumerate(MONTHS):
        r = 15 + i
        start = f"DATE({yr},{i + 1},1)"
        end = f"DATE({yr},{i + 2},1)"
        crit = f'{ORD("A")},">="&{start},{ORD("A")},"<"&{end}'
        ecrit = f'{EXP("A")},">="&{start},{EXP("A")},"<"&{end}'
        db[f"A{r}"] = mname
        db[f"B{r}"] = f"=COUNTIFS({crit})"
        for col, src in zip("CDEFG", "JKLMN"):
            db[f"{col}{r}"] = f"=SUMIFS({ORD(src)},{crit})"
        db[f"H{r}"] = f"=SUMIFS({EXP('D')},{ecrit})"
        db[f"I{r}"] = f"=C{r}-D{r}-E{r}-F{r}-G{r}-H{r}"
    db["A27"] = "TOTAL"
    for col in "BCDEFGHI":
        db[f"{col}27"] = f"=SUM({col}15:{col}26)"
    for r in range(15, 28):
        for ci, col in enumerate("ABCDEFGHI"):
            cell = db[f"{col}{r}"]
            cell.border = BORDER
            cell.font = f(10, bold=(r == 27 or col == "I"), color="teal")
            cell.number_format = "0" if col == "B" else MONEY
            if r == 27:
                cell.fill = FILL["sage_light"]
            if col == "I" and r < 27:
                cell.fill = FILL["clay_light"]
    db.conditional_formatting.add("I15:I27", CellIsRule(
        operator="lessThan", formula=["0"], font=Font(name=FONT, bold=True, color="9C2B23")))
    # legend line between KPIs and table
    db["A11"] = ("Revenue = order totals. Net profit = revenue minus fees, shipping, materials and "
                 "expenses. Dates outside the year on Settings are ignored.")
    db["A11"].font = f(9, color="muted", italic=True)

    ch = BarChart()
    ch.type = "col"
    ch.title = "Revenue vs Net Profit"
    ch.y_axis.title = None
    ch.height, ch.width = 8, 22
    ch.add_data(Reference(db, min_col=3, min_row=14, max_row=26), titles_from_data=True)
    ch.add_data(Reference(db, min_col=9, min_row=14, max_row=26), titles_from_data=True)
    ch.set_categories(Reference(db, min_col=1, min_row=15, max_row=26))
    ch.series[0].graphicalProperties.solidFill = hexc("teal")
    ch.series[1].graphicalProperties.solidFill = hexc("clay")
    db.add_chart(ch, "A29")
    wb.active = 1
    return wb


BUILDERS = {
    "handmade-pricing-calculator": ("handmade-pricing-calculator.xlsx", build_pricing),
    "craft-inventory-tracker": ("craft-inventory-tracker.xlsx", build_inventory),
    "order-and-profit-tracker": ("order-and-profit-tracker.xlsx", build_orders),
}


def build():
    out = []
    for slug, (fname, fn) in BUILDERS.items():
        folder = PRODUCTS / slug
        folder.mkdir(parents=True, exist_ok=True)
        wb = fn()
        wb.properties.creator = BRAND_NAME
        path = folder / fname
        wb.save(path)
        out.append(path)
    return out


if __name__ == "__main__":
    for p in build():
        print(p.relative_to(PRODUCTS.parent))

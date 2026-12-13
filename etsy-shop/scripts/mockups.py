"""Builds 2000x2000 Etsy listing images for every product.

1. renders PDF pages to PNG (pdftoppm)
2. renders spreadsheet tabs to HTML from the LibreOffice-recalculated copies
3. lays out each listing image in HTML and screenshots it with Playwright (node)
Run verify_xlsx.py first (it makes build/recalc/).
"""
import datetime as dt
import html
import json
import subprocess
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter as L

from brand import BRAND_NAME, BUILD, FONTS, PALETTE, PRODUCTS, ROOT

P = PALETTE
PAGES = BUILD / "pages"
HTML = BUILD / "html"
SHEETS = BUILD / "sheets"
for d in (PAGES, HTML, SHEETS):
    d.mkdir(parents=True, exist_ok=True)

FONT_CSS = f"""
@font-face {{ font-family: 'DM Serif Display'; src: url('file://{FONTS}/DMSerifDisplay-Regular.ttf'); }}
@font-face {{ font-family: 'Poppins'; font-weight: 300; src: url('file://{FONTS}/Poppins-Light.ttf'); }}
@font-face {{ font-family: 'Poppins'; font-weight: 400; src: url('file://{FONTS}/Poppins-Regular.ttf'); }}
@font-face {{ font-family: 'Poppins'; font-weight: 500; src: url('file://{FONTS}/Poppins-Medium.ttf'); }}
@font-face {{ font-family: 'Poppins'; font-weight: 600; src: url('file://{FONTS}/Poppins-SemiBold.ttf'); }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: Poppins; color: {P['ink']}; }}
"""

# --------------------------------------------------------------------------
# Spreadsheet -> HTML
# --------------------------------------------------------------------------


def fmt(v, nf):
    if v is None:
        return ""
    if isinstance(v, (dt.datetime, dt.date)):
        return v.strftime("%Y-%m-%d")
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if "%" in nf:
            return f"{v * 100:.1f}%" if ".0" in nf else f"{v * 100:.0f}%"
        if "0.00" in nf:
            return f"{v:,.2f}"
        if nf in ("0", "General") and float(v).is_integer():
            return f"{int(v)}"
        if "0.##" in nf:
            return f"{v:g}"
        return f"{v:,.2f}" if not float(v).is_integer() else f"{int(v)}"
    return str(v)


def sheet_html(xlsx_name, sheet, rows, cols, chart=None):
    style_wb = load_workbook(next(PRODUCTS.glob(f"*/{xlsx_name}")))
    val_wb = load_workbook(BUILD / "recalc" / xlsx_name, data_only=True)
    ws, vs = style_wb[sheet], val_wb[sheet]
    cols = list(range(1, cols + 1)) if isinstance(cols, int) else cols
    tabs = "".join(
        f'<div class="tab{" on" if n == sheet else ""}">{html.escape(n)}</div>' for n in style_wb.sheetnames)
    head = '<tr><th class="rn"></th>' + "".join(
        f'<th style="width:{(ws.column_dimensions[L(c)].width or 9) * 8.2:.0f}px">{L(c)}</th>'
        for c in cols) + "</tr>"
    body = ""
    for r in range(1, rows + 1):
        h = ws.row_dimensions[r].height
        tr = f'<tr style="height:{(h or 17) * 1.45:.0f}px"><td class="rn">{r}</td>'
        for c in cols:
            sc, vc = ws.cell(r, c), vs.cell(r, c)
            text = fmt(vc.value, sc.number_format)
            css = []
            if sc.fill and sc.fill.patternType == "solid":
                css.append(f"background:#{sc.fill.fgColor.rgb[-6:]}")
            if sc.font:
                css.append(f"font-size:{(sc.font.sz or 10) * 1.32:.0f}px")
                if sc.font.b:
                    css.append("font-weight:600")
                if sc.font.color is not None and isinstance(sc.font.color.rgb, str):
                    css.append(f"color:#{sc.font.color.rgb[-6:]}")
            if sc.border and sc.border.left and sc.border.left.style:
                css.append(f"border:1px solid {P['line']}")
            if sc.border and sc.border.bottom and sc.border.bottom.style == "medium":
                css.append(f"border-bottom:3px solid {P['sage']}")
            # mirror the conditional formatting
            if text in ("REORDER", "MAKE MORE"):
                css += [f"background:{P['clay']}", "color:#fff", "font-weight:600"]
            elif text == "OK":
                css.append(f"background:{P['sage_light']}")
            if isinstance(vc.value, (int, float)) and vc.value < 0:
                css += ["background:#F4C7C3", "color:#9C2B23", "font-weight:600"]
            align = "right" if isinstance(vc.value, (int, float)) and not isinstance(vc.value, bool) else "left"
            if sc.alignment and sc.alignment.horizontal == "center":
                align = "center"
            css.append(f"text-align:{align}")
            wrap = "white-space:normal;line-height:1.2" if sc.alignment and sc.alignment.wrap_text else ""
            tr += f'<td style="{";".join(css)};{wrap}">{html.escape(text)}</td>'
        body += tr + "</tr>"
    chart_html = ""
    if chart:
        vals = [(vs.cell(r, 1).value, vs.cell(r, 3).value or 0, vs.cell(r, 9).value or 0)
                for r in range(chart[0], chart[1] + 1)]
        top = max(max(v[1], v[2]) for v in vals) or 1
        bars = "".join(
            f'<div class="grp"><div class="bars"><div class="b" style="height:{a / top * 100:.0f}%;'
            f'background:{P["teal"]}"></div><div class="b" style="height:{max(b, 0) / top * 100:.0f}%;'
            f'background:{P["clay"]}"></div></div><span>{m}</span></div>' for m, a, b in vals)
        chart_html = f"""<div class="chart"><div class="ct">Revenue vs Net Profit
          <i style="background:{P['teal']}"></i>Revenue <i style="background:{P['clay']}"></i>Net profit</div>
          <div class="plot">{bars}</div></div>"""
    return f"""<!doctype html><html><head><style>{FONT_CSS}
    body {{ background: transparent; font-family: Arial, Helvetica, sans-serif; }}
    .win {{ display:inline-block; background:#fff; border-radius:14px; overflow:hidden; border:1px solid #d9d9d9; }}
    .bar {{ height:40px; background:#f1f1f1; display:flex; align-items:center; padding:0 16px; gap:8px; border-bottom:1px solid #ddd; }}
    .bar i {{ width:13px; height:13px; border-radius:50%; background:#cfcfcf; display:block; }}
    .bar span {{ margin-left:16px; font:500 14px Poppins; color:#777; }}
    table {{ border-collapse:collapse; table-layout:fixed; font-size:13px; color:{P['ink']}; }}
    th {{ background:#f5f5f5; color:#888; font-weight:400; font-size:12px; height:24px; border:1px solid #e4e4e4; }}
    td {{ padding:2px 7px; white-space:nowrap; overflow:hidden; text-overflow:clip; border:1px solid #f0f0f0; }}
    .rn {{ width:38px; background:#f5f5f5; color:#999; font-size:12px; text-align:center; border:1px solid #e4e4e4; }}
    .tabs {{ display:flex; gap:2px; background:#f1f1f1; padding:0 10px; border-top:1px solid #ddd; }}
    .tab {{ font:400 13px Arial; padding:9px 16px; color:#666; }}
    .tab.on {{ background:#fff; color:{P['teal']}; font-weight:700; border-bottom:3px solid {P['teal']}; }}
    .chart {{ padding:18px 60px 24px 50px; }}
    .ct {{ font:600 15px Poppins; color:{P['teal']}; margin-bottom:10px; }}
    .ct i {{ display:inline-block; width:12px; height:12px; margin:0 6px 0 22px; vertical-align:-1px; }}
    .plot {{ display:flex; gap:14px; height:220px; align-items:flex-end; border-bottom:1px solid #ccc; padding-bottom:26px; }}
    .grp {{ flex:1; height:100%; display:flex; flex-direction:column; align-items:center; position:relative; }}
    .bars {{ flex:1; width:100%; display:flex; align-items:flex-end; justify-content:center; gap:3px; }}
    .b {{ width:38%; border-radius:3px 3px 0 0; }}
    .grp span {{ position:absolute; bottom:-24px; font:12px Arial; color:#777; }}
    </style></head><body><div class="win" id="shot"><div class="bar"><i></i><i></i><i></i>
    <span>{html.escape(xlsx_name)}</span></div><table>{head}{body}</table>{chart_html}
    <div class="tabs">{tabs}</div></div></body></html>"""


# --------------------------------------------------------------------------
# Listing image templates
# --------------------------------------------------------------------------
BASE = f"""{FONT_CSS}
html, body {{ width:2000px; height:2000px; overflow:hidden; }}
.cv {{ width:2000px; height:2000px; position:relative; background:{P['cream']}; overflow:hidden; }}
.blob {{ position:absolute; border-radius:50%; }}
.kick {{ font-weight:600; letter-spacing:9px; font-size:30px; color:{P['clay']}; text-transform:uppercase; }}
.title {{ font-family:'DM Serif Display'; color:{P['teal']}; line-height:1.02; }}
.sub {{ font-size:38px; color:{P['ink']}; font-weight:300; }}
.page {{ position:absolute; background:#fff; box-shadow:0 30px 70px rgba(38,50,56,.18), 0 4px 14px rgba(38,50,56,.10); }}
.page img, .shot img {{ width:100%; display:block; }}
.shot {{ position:absolute; border-radius:16px; box-shadow:0 40px 90px rgba(38,50,56,.22); overflow:hidden; }}
.badges {{ position:absolute; left:0; right:0; bottom:90px; display:flex; justify-content:center; gap:24px; }}
.badge {{ background:{P['teal']}; color:#fff; font-weight:500; font-size:32px; padding:20px 38px; border-radius:60px; }}
.badge.alt {{ background:#fff; color:{P['teal']}; border:3px solid {P['teal']}; }}
.brand {{ position:absolute; bottom:34px; width:100%; text-align:center; font-size:24px; letter-spacing:6px; color:{P['muted']}; text-transform:uppercase; }}
.call {{ position:absolute; background:#fff; border-radius:26px; padding:30px 36px; width:560px;
        box-shadow:0 20px 50px rgba(38,50,56,.16); border-left:12px solid {P['clay']}; }}
.call b {{ display:block; font-family:'DM Serif Display'; font-weight:400; color:{P['teal']}; font-size:46px; line-height:1.05; margin-bottom:10px; }}
.call span {{ font-size:28px; line-height:1.4; }}
"""


def doc(body, extra_css=""):
    return f"<!doctype html><html><head><style>{BASE}{extra_css}</style></head><body><div class='cv'>{body}</div></body></html>"


def blobs():
    return (f"<div class='blob' style='width:900px;height:900px;right:-300px;top:-320px;background:{P['sage_light']}'></div>"
            f"<div class='blob' style='width:700px;height:700px;left:-260px;bottom:-280px;background:{P['clay_light']}'></div>")


def img(path):
    return f"file://{path}"


def hero(prod):
    pages = prod["pages"]
    visual = ""
    if prod.get("sheets"):
        s = prod["sheets"][0]
        visual += f"<div class='shot' style='left:110px;top:640px;width:1420px'><img src='{img(s)}'></div>"
        visual += (f"<div class='page' style='right:110px;top:900px;width:620px;transform:rotate(3deg)'>"
                   f"<img src='{img(pages[0])}'></div>")
    else:
        for i, (x, rot) in enumerate([(160, -6), (690, 0), (1220, 6)]):
            visual += (f"<div class='page' style='left:{x}px;top:{690 + abs(rot) * 8}px;width:620px;"
                       f"transform:rotate({rot}deg);z-index:{3 - abs(i - 1)}'><img src='{img(pages[i])}'></div>")
    badges = "".join(f"<div class='badge{' alt' if i % 2 else ''}'>{b}</div>" for i, b in enumerate(prod["badges"]))
    body = f"""{blobs()}
    <div style='position:absolute;top:150px;width:100%;text-align:center'>
      <div class='kick'>{prod['kicker']}</div>
      <div class='title' style='font-size:150px;margin-top:26px'>{prod['name']}</div>
      <div class='sub' style='margin-top:26px'>{prod['tagline']}</div></div>
    {visual}
    <div class='badges'>{badges}</div>"""
    return doc(body)


def included(prod):
    items = prod["included"]
    n = len(items)
    cols = 3 if n in (3, 5, 6) else 4 if n > 6 else 2 if n == 4 else 3
    w = {2: 600, 3: 470, 4: 380}[cols]
    cards = ""
    for path, label in items:
        cards += (f"<div style='width:{w}px;text-align:center'><div style='background:#fff;box-shadow:0 20px 50px "
                  f"rgba(38,50,56,.15);border-radius:{12 if 'sheet' in str(path) else 0}px;overflow:hidden;"
                  f"height:{w * 1.18:.0f}px;display:flex;align-items:flex-start;justify-content:center'>"
                  f"<img src='{img(path)}' style='width:100%;object-fit:cover;object-position:top left;height:100%'></div>"
                  f"<div style='font-size:31px;font-weight:500;margin-top:22px;color:{P['teal']}'>{label}</div></div>")
    body = f"""{blobs()}
    <div style='position:absolute;top:120px;width:100%;text-align:center'>
      <div class='kick'>What's included</div>
      <div class='title' style='font-size:110px;margin-top:20px'>{prod['included_title']}</div></div>
    <div style='position:absolute;top:470px;left:90px;right:90px;display:flex;flex-wrap:wrap;gap:60px 70px;justify-content:center'>{cards}</div>
    <div class='brand'>{BRAND_NAME}</div>"""
    return doc(body)


def feature(prod, idx):
    f = prod["features"][idx]
    calls = ""
    n = len(f["callouts"])
    for i, (title, text) in enumerate(f["callouts"]):
        if f.get("call_row"):
            cw = (1840 - (n - 1) * 50) / n
            pos = f"left:{80 + i * (cw + 50):.0f}px;width:{cw:.0f}px;top:{f['call_top']}px"
        else:
            pos = f"right:80px;top:{f.get('call_top', 1060) + i * 290}px"
        calls += f"<div class='call' style='{pos}'><b>{title}</b><span>{text}</span></div>"
    body = f"""{blobs()}
    <div style='position:absolute;top:120px;left:120px;right:120px'>
      <div class='kick'>{f['kicker']}</div>
      <div class='title' style='font-size:108px;margin-top:20px'>{f['title']}</div></div>
    <div class='{"shot" if f.get("is_sheet") else "page"}' style='{f["style"]}'><img src='{img(f["image"])}'></div>
    {calls}
    <div class='brand'>{BRAND_NAME}</div>"""
    return doc(body)


def how(prod):
    steps = "".join(
        f"""<div style='display:flex;gap:40px;align-items:flex-start;margin-bottom:56px'>
        <div style='flex:none;width:110px;height:110px;border-radius:50%;background:{P['clay']};color:#fff;
        font:600 52px Poppins;display:flex;align-items:center;justify-content:center'>{i}</div>
        <div><div style='font-family:"DM Serif Display";font-size:60px;color:{P['teal']}'>{t}</div>
        <div style='font-size:34px;line-height:1.45;margin-top:6px'>{d}</div></div></div>"""
        for i, (t, d) in enumerate(prod["steps"], 1))
    specs = "".join(
        f"<div style='display:flex;justify-content:space-between;padding:26px 0;border-bottom:2px solid {P['line']};"
        f"font-size:33px'><span style='font-weight:600;color:{P['teal']}'>{a}</span><span>{b}</span></div>"
        for a, b in prod["specs"])
    body = f"""{blobs()}
    <div style='position:absolute;top:130px;left:150px;right:150px'>
      <div class='kick'>Instant download</div>
      <div class='title' style='font-size:118px;margin-top:20px'>How it works</div>
      <div style='margin-top:80px'>{steps}</div>
      <div style='background:#fff;border-radius:30px;padding:30px 60px;margin-top:20px;box-shadow:0 20px 50px rgba(38,50,56,.10)'>{specs}</div>
      <div style='font-size:27px;color:{P['muted']};margin-top:34px;text-align:center'>Digital download only. No physical item will be shipped.</div>
    </div>"""
    return doc(body)


# --------------------------------------------------------------------------
# Product configs
# --------------------------------------------------------------------------
def pdf_pages(slug, fname):
    pdf = PRODUCTS / slug / f"{fname}-US-Letter.pdf"
    prefix = PAGES / fname
    subprocess.run(["pdftoppm", "-r", "150", "-png", str(pdf), str(prefix)], check=True)
    return sorted(PAGES.glob(f"{fname}-*.png"), key=lambda p: int(p.stem.rsplit("-", 1)[1]))


def sheet_shot(jobs, xlsx, sheet, rows, cols, chart=None, tag=""):
    name = f"sheet-{xlsx.split('.')[0]}-{sheet.replace(' ', '_')}{tag}"
    path = HTML / f"{name}.html"
    path.write_text(sheet_html(xlsx, sheet, rows, cols, chart))
    out = SHEETS / f"{name}.png"
    jobs.append({"html": str(path), "out": str(out), "selector": "#shot", "scale": 2})
    return out


def configs(jobs):
    out = []
    # 1 pricing
    pg = pdf_pages("handmade-pricing-calculator", "pricing-worksheets")
    s_calc = sheet_shot(jobs, "handmade-pricing-calculator.xlsx", "Pricing Calculator", 10, 15)
    s_mat = sheet_shot(jobs, "handmade-pricing-calculator.xlsx", "Materials", 17, 7)
    s_set = sheet_shot(jobs, "handmade-pricing-calculator.xlsx", "Settings", 14, 3)
    s_zoom = sheet_shot(jobs, "handmade-pricing-calculator.xlsx", "Pricing Calculator", 10,
                        [1, 8, 9, 10, 11, 12, 13, 14, 15], tag="-zoom")
    out.append(dict(
        slug="handmade-pricing-calculator", name="Pricing Calculator", kicker="For handmade sellers",
        tagline="Know your real cost, fees and profit on every product", pages=pg, sheets=[s_zoom],
        badges=["Excel + Google Sheets", "Printable PDF", "Letter + A4"],
        included_title="Spreadsheet + 3 printables",
        included=[(s_calc, "Pricing calculator"), (s_mat, "Materials cost helper"), (s_set, "Your settings"),
                  (pg[0], "Pricing worksheet"), (pg[1], "Price research"), (pg[2], "Pricing cheat sheet")],
        features=[
            dict(kicker="Automatic formulas", title="Type your costs.<br>Get your price.", image=s_zoom, is_sheet=True,
                 style="left:80px;top:500px;width:1840px", call_top=1400, call_row=True,
                 callouts=[("Real profit", "Fees and profit at your price, per sale"),
                           ("Red = losing money", "Underpriced items flag themselves")]),
            dict(kicker="Printable too", title="Price it by hand<br>with the worksheet", image=pg[0],
                 style="left:150px;top:520px;width:1000px", call_top=720,
                 callouts=[("Step by step", "Materials, labor, other costs, price"),
                           ("Cheat sheet", "Every formula explained in plain English"),
                           ("Price research", "Compare competitors before you decide")]),
        ],
        steps=[("Download", "Get the files instantly from your Etsy Purchases page."),
               ("Open or print", "Open the .xlsx in Excel or Google Sheets. Print the PDFs at home."),
               ("Price with confidence", "Add your costs once and see your profit on every item.")],
        specs=[("Spreadsheet", ".xlsx · Excel & Google Sheets"), ("Printables", "3-page PDF"),
               ("Paper sizes", "US Letter + A4"), ("Delivery", "Instant digital download")],
    ))
    # 2 inventory
    pg = pdf_pages("craft-inventory-tracker", "inventory-printables")
    s_sup = sheet_shot(jobs, "craft-inventory-tracker.xlsx", "Supplies", 14, 10)
    s_supz = sheet_shot(jobs, "craft-inventory-tracker.xlsx", "Supplies", 14, [1, 2, 5, 6, 7, 8, 9], tag="-zoom")
    s_prd = sheet_shot(jobs, "craft-inventory-tracker.xlsx", "Products", 11, 11)
    s_db = sheet_shot(jobs, "craft-inventory-tracker.xlsx", "Dashboard", 20, 6)
    out.append(dict(
        slug="craft-inventory-tracker", name="Inventory Tracker", kicker="For handmade sellers",
        tagline="Never run out of supplies or best sellers again", pages=pg, sheets=[s_supz],
        badges=["Excel + Google Sheets", "4 Printables", "Letter + A4"],
        included_title="Spreadsheet + 4 printables",
        included=[(s_sup, "Supplies + reorder alerts"), (s_prd, "Finished products"), (s_db, "Dashboard"),
                  (pg[0], "Supply inventory"), (pg[1], "Product inventory"), (pg[2], "Reorder list")],
        features=[
            dict(kicker="Automatic alerts", title="See what to reorder<br>at a glance", image=s_supz, is_sheet=True,
                 style="left:80px;top:500px;width:1840px", call_top=1560, call_row=True,
                 callouts=[("Reorder alerts", "Status flips when stock hits your level"),
                           ("Stock value", "Know what your supplies are worth")]),
            dict(kicker="Dashboard", title="Your whole stock<br>on one screen", image=s_db, is_sheet=True,
                 style="left:120px;top:520px;width:1100px", call_top=640,
                 callouts=[("Totals", "Supply value, units on hand, retail value"),
                           ("By category", "Spending and reorders per category"),
                           ("Make more", "Best sellers flag when they're running low")]),
        ],
        steps=[("Download", "Get the files instantly from your Etsy Purchases page."),
               ("Add your stock", "List supplies and products once. Update when you count."),
               ("Restock on time", "Alerts show what to reorder or make next.")],
        specs=[("Spreadsheet", ".xlsx · Excel & Google Sheets"), ("Printables", "4-page PDF"),
               ("Paper sizes", "US Letter + A4"), ("Delivery", "Instant digital download")],
    ))
    # 3 orders
    pg = pdf_pages("order-and-profit-tracker", "order-profit-printables")
    s_ord = sheet_shot(jobs, "order-and-profit-tracker.xlsx", "Orders", 15, 16)
    s_db = sheet_shot(jobs, "order-and-profit-tracker.xlsx", "Dashboard", 27, 9, chart=(15, 26))
    s_exp = sheet_shot(jobs, "order-and-profit-tracker.xlsx", "Expenses", 13, 6)
    s_ordz = sheet_shot(jobs, "order-and-profit-tracker.xlsx", "Orders", 15, [1, 4, 5, 6, 10, 11, 15, 16], tag="-zoom")
    out.append(dict(
        slug="order-and-profit-tracker", name="Order & Profit Tracker", kicker="For small shops",
        tagline="Log orders, track expenses, see your real monthly profit", pages=pg, sheets=[s_db],
        badges=["Excel + Google Sheets", "4 Printables", "Letter + A4"],
        included_title="Spreadsheet + 4 printables",
        included=[(s_ord, "Order log"), (s_db, "Profit dashboard"), (s_exp, "Expense log"),
                  (pg[0], "Printable order log"), (pg[1], "Monthly summary"), (pg[3], "Yearly overview")],
        features=[
            dict(kicker="Profit dashboard", title="Every month.<br>Every cost. Real profit.", image=s_db, is_sheet=True,
                 style="left:80px;top:480px;width:1250px", call_top=620,
                 callouts=[("Auto monthly totals", "Revenue, fees, costs and profit"),
                           ("Built-in chart", "Revenue vs profit, month by month"),
                           ("Change the year", "Reuse it every year")]),
            dict(kicker="Order log", title="One row per order.<br>Fees calculate themselves.", image=s_ordz,
                 is_sheet=True, style="left:80px;top:500px;width:1840px", call_top=1560, call_row=True,
                 callouts=[("Dropdowns", "Channel, status and expense categories"),
                           ("Profit per order", "After fees, shipping and materials")]),
        ],
        steps=[("Download", "Get the files instantly from your Etsy Purchases page."),
               ("Log your sales", "Add orders and expenses in a few minutes a week."),
               ("Know your numbers", "The dashboard shows profit by month, ready for tax time.")],
        specs=[("Spreadsheet", ".xlsx · Excel & Google Sheets"), ("Printables", "4-page PDF"),
               ("Paper sizes", "US Letter + A4"), ("Delivery", "Instant digital download")],
    ))
    # 4 market planner
    pg = pdf_pages("craft-fair-market-planner", "craft-fair-market-planner")
    out.append(dict(
        slug="craft-fair-market-planner", name="Craft Fair Planner", kicker="For market + vendor days",
        tagline="Plan it. Pack it. Sell it. Track it.", pages=[pg[0], pg[2], pg[5]], sheets=None,
        badges=["6 Printable Pages", "US Letter + A4", "Instant Download"],
        included_title="6 printable pages",
        included=[(pg[0], "Cover"), (pg[1], "Event details"), (pg[2], "Packing checklist"),
                  (pg[3], "Booth layout"), (pg[4], "Sales tally"), (pg[5], "End-of-day recap")],
        features=[
            dict(kicker="Never forget a thing", title="The packing list<br>every vendor needs", image=pg[2],
                 style="left:150px;top:520px;width:1000px", call_top=720,
                 callouts=[("6 categories", "Booth, payments, packaging, tools, comfort, marketing"),
                           ("Blank lines", "Add the extras your craft needs"),
                           ("Countdown", "4 weeks out to day before, on the event page")]),
            dict(kicker="After the market", title="Know if the event<br>was worth it", image=pg[5],
                 style="left:150px;top:520px;width:1000px", call_top=720,
                 callouts=[("Cash + card totals", "Sales, booth fee, real profit"),
                           ("Sales tally", "Track every item sold, live"),
                           ("Rate the event", "Decide if you'll come back")]),
        ],
        steps=[("Download", "Get the PDF instantly from your Etsy Purchases page."),
               ("Print", "Print at home on Letter or A4. Print extra pages for every event."),
               ("Sell + review", "Plan, pack, tally sales and recap every market.")],
        specs=[("Pages", "6-page printable PDF"), ("Paper sizes", "US Letter + A4"),
               ("Use", "Print at home or a print shop"), ("Delivery", "Instant digital download")],
    ))
    return out


# --------------------------------------------------------------------------
# Bundle (uses the finished product images, so its jobs run last)
# --------------------------------------------------------------------------
BUNDLE = [("handmade-pricing-calculator", "Pricing Calculator", 6.50),
          ("craft-inventory-tracker", "Inventory Tracker", 6.50),
          ("order-and-profit-tracker", "Order & Profit Tracker", 7.50),
          ("craft-fair-market-planner", "Craft Fair Planner", 4.50)]
BUNDLE_PRICE = 18.00


def bundle_hero():
    tiles = "".join(
        f"<div style='width:700px;height:700px;border-radius:24px;overflow:hidden;box-shadow:0 30px 70px "
        f"rgba(38,50,56,.18)'><img src='{img(PRODUCTS / slug / 'listing' / '01-hero.png')}' "
        f"style='width:100%;height:100%'></div>" for slug, _, _ in BUNDLE)
    total = sum(p for _, _, p in BUNDLE)
    save = round((1 - BUNDLE_PRICE / total) * 100)
    body = f"""{blobs()}
    <div style='position:absolute;top:110px;width:100%;text-align:center'>
      <div class='kick'>4 tools · 1 download</div>
      <div class='title' style='font-size:140px;margin-top:20px'>Maker Business Bundle</div></div>
    <div style='position:absolute;top:420px;left:260px;width:1480px;display:flex;flex-wrap:wrap;gap:80px'>{tiles}</div>
    <div style='position:absolute;right:60px;top:1660px;width:270px;height:270px;border-radius:50%;z-index:5;
      background:{P["clay"]};color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;
      transform:rotate(8deg);box-shadow:0 20px 50px rgba(0,0,0,.15)'>
      <div style='font:600 34px Poppins'>SAVE</div><div style='font:600 96px Poppins;line-height:1'>{save}%</div></div>"""
    return doc(body)


def bundle_value():
    rows = "".join(
        f"<div style='display:flex;justify-content:space-between;padding:40px 0;border-bottom:2px solid {P['line']};"
        f"font-size:48px'><span style='font-family:\"DM Serif Display\";color:{P['teal']}'>{name}</span>"
        f"<span>${price:.2f}</span></div>" for _, name, price in BUNDLE)
    total = sum(p for _, _, p in BUNDLE)
    body = f"""{blobs()}
    <div style='position:absolute;top:150px;left:200px;right:200px'>
      <div class='kick'>Better together</div>
      <div class='title' style='font-size:120px;margin-top:20px'>Everything you need<br>to run your shop</div>
      <div style='background:#fff;border-radius:34px;padding:40px 80px;margin-top:90px;box-shadow:0 20px 50px rgba(38,50,56,.10)'>
        {rows}
        <div style='display:flex;justify-content:space-between;padding:40px 0 10px;font-size:44px;color:{P['muted']}'>
          <span>Bought separately</span><span style='text-decoration:line-through'>${total:.2f}</span></div>
        <div style='display:flex;justify-content:space-between;padding:10px 0 30px;font:600 64px Poppins;color:{P['clay']}'>
          <span>Bundle price</span><span>${BUNDLE_PRICE:.2f}</span></div>
      </div>
      <div style='font-size:30px;color:{P['muted']};margin-top:40px;text-align:center'>3 spreadsheets + 17 printable pages · US Letter + A4</div>
    </div>"""
    return doc(body)


def bundle_jobs(jobs, prods):
    by = {p["slug"]: p for p in prods}
    inc = [(by["handmade-pricing-calculator"]["included"][0][0], "Pricing calculator"),
           (by["craft-inventory-tracker"]["included"][0][0], "Inventory tracker"),
           (by["order-and-profit-tracker"]["included"][1][0], "Profit dashboard"),
           (by["handmade-pricing-calculator"]["pages"][0], "Pricing worksheet"),
           (by["order-and-profit-tracker"]["pages"][1], "Monthly summary"),
           (by["craft-fair-market-planner"]["included"][2][0], "Market packing list")]
    b = dict(included_title="3 spreadsheets + 17 printables", included=inc,
             steps=[("Download", "Get the ZIP instantly from your Etsy Purchases page."),
                    ("Unzip", "Double-click the ZIP. Each tool has its own folder."),
                    ("Run your shop", "Price, track stock, log orders and plan markets.")],
             specs=[("Spreadsheets", "3 x .xlsx · Excel & Google Sheets"), ("Printables", "17 pages, PDF"),
                    ("Paper sizes", "US Letter + A4"), ("Delivery", "1 ZIP file, instant download")])
    listing = PRODUCTS / "maker-business-bundle" / "listing"
    listing.mkdir(parents=True, exist_ok=True)
    for name, content in [("01-hero", bundle_hero()), ("02-whats-included", included(b)),
                          ("03-value", bundle_value()), ("04-how-it-works", how(b))]:
        hp = HTML / f"bundle-{name}.html"
        hp.write_text(content)
        jobs.append({"html": str(hp), "out": str(listing / f"{name}.png"), "w": 2000, "h": 2000,
                     "after_sheets": True})


def main():
    jobs = []
    prods = configs(jobs)
    for prod in prods:
        listing = PRODUCTS / prod["slug"] / "listing"
        listing.mkdir(parents=True, exist_ok=True)
        imgs = [("01-hero", hero(prod)), ("02-whats-included", included(prod)),
                ("03-feature", feature(prod, 0)), ("04-feature", feature(prod, 1)), ("05-how-it-works", how(prod))]
        for name, content in imgs:
            hp = HTML / f"{prod['slug']}-{name}.html"
            hp.write_text(content)
            jobs.append({"html": str(hp), "out": str(listing / f"{name}.png"), "w": 2000, "h": 2000,
                         "after_sheets": True})
    bundle_jobs(jobs, prods)
    (BUILD / "jobs.json").write_text(json.dumps(jobs, indent=1))
    subprocess.run(["node", str(ROOT / "scripts" / "shoot.js"), str(BUILD / "jobs.json")], check=True)


if __name__ == "__main__":
    main()

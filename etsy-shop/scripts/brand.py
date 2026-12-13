"""Shared brand settings + PDF drawing helpers.

Change BRAND_NAME once you pick your shop name, then rerun build_all.sh
and every PDF, spreadsheet and mockup updates.
"""
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "brand" / "fonts"
PRODUCTS = ROOT / "products"
BUILD = ROOT / "build"  # temp renders (gitignored)

BRAND_NAME = "Maker & Ledger"
TAGLINE = "Simple business tools for handmade sellers"

# Palette (hex). Same values are used in the spreadsheets and mockups.
PALETTE = {
    "ink": "#263238",        # body text
    "teal": "#2F5D58",       # primary
    "sage": "#A9C4B5",       # secondary
    "sage_light": "#E7F0EA", # table headers / fills
    "cream": "#FAF6EF",      # backgrounds
    "clay": "#D98B63",       # accent
    "clay_light": "#F8E7DC", # input cells / highlights
    "line": "#C9D3CE",       # rules + table lines
    "muted": "#6B7B78",      # small print
}
C = {k: HexColor(v) for k, v in PALETTE.items()}

# Google Fonts, SIL Open Font License (commercial use OK, see brand/fonts/OFL-*.txt)
_FONT_FILES = {
    "Serif": "DMSerifDisplay-Regular.ttf",
    "Sans": "Poppins-Regular.ttf",
    "SansLight": "Poppins-Light.ttf",
    "SansMed": "Poppins-Medium.ttf",
    "SansSemi": "Poppins-SemiBold.ttf",
}
for _name, _file in _FONT_FILES.items():
    pdfmetrics.registerFont(TTFont(_name, str(FONTS / _file)))


# --------------------------------------------------------------------------
# PDF page helpers. Every function takes the canvas plus coordinates so the
# same layout works on US Letter (612x792pt) and A4 (595x842pt).
# --------------------------------------------------------------------------
MARGIN = 40


def spaced(c, x, y, text, font, size, color, spacing=1.2, align="left"):
    """Letter-spaced small caps style label."""
    w = sum(pdfmetrics.stringWidth(ch, font, size) + spacing for ch in text) - spacing
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    c.saveState()
    t = c.beginText(x, y)
    t.setFont(font, size)
    t.setFillColor(color)
    t.setCharSpace(spacing)
    t.textOut(text)
    c.drawText(t)
    c.restoreState()


def header(c, w, h, title, kicker):
    """Draws the page header, returns the y where content can start."""
    top = h - MARGIN
    spaced(c, MARGIN, top - 8, kicker.upper(), "SansSemi", 7.5, C["clay"], 1.6)
    c.setFillColor(C["teal"])
    c.setFont("Serif", 26)
    c.drawString(MARGIN, top - 38, title)
    c.setStrokeColor(C["sage"])
    c.setLineWidth(1.2)
    c.line(MARGIN, top - 50, w - MARGIN, top - 50)
    return top - 66


def footer(c, w, product):
    c.setFont("Sans", 7)
    c.setFillColor(C["muted"])
    c.drawString(MARGIN, 24, f"{BRAND_NAME}  ·  {product}")
    c.drawRightString(w - MARGIN, 24, "For personal & small business use. Not for resale.")


def field(c, x, y, width, label, size=8):
    """A label with a write-in line after it."""
    c.setFont("SansMed", size)
    c.setFillColor(C["ink"])
    c.drawString(x, y, label)
    lw = pdfmetrics.stringWidth(label, "SansMed", size)
    c.setStrokeColor(C["line"])
    c.setLineWidth(0.7)
    c.line(x + lw + 6, y - 2, x + width, y - 2)


def section(c, x, y, text, number=None):
    """Section title. Returns y below it."""
    if number is not None:
        c.setFillColor(C["clay"])
        c.circle(x + 7, y + 3.5, 7, stroke=0, fill=1)
        c.setFillColor(HexColor("#FFFFFF"))
        c.setFont("SansSemi", 8)
        c.drawCentredString(x + 7, y + 0.8, str(number))
        x += 20
    c.setFillColor(C["teal"])
    c.setFont("SansSemi", 10.5)
    c.drawString(x, y, text)
    return y - 14


def table(c, x, y, width, cols, rows, row_h=18, header_h=20, data=None):
    """cols = [(label, weight), ...]. Returns y of the table bottom."""
    total = sum(wt for _, wt in cols)
    widths = [width * wt / total for _, wt in cols]
    c.setFillColor(C["sage_light"])
    c.roundRect(x, y - header_h, width, header_h, 3, stroke=0, fill=1)
    cx = x
    for (label, _), cw in zip(cols, widths):
        c.setFillColor(C["teal"])
        c.setFont("SansSemi", 7)
        c.drawString(cx + 5, y - header_h + 7, label.upper())
        cx += cw
    top = y - header_h
    c.setStrokeColor(C["line"])
    c.setLineWidth(0.6)
    for i in range(rows):
        ry = top - (i + 1) * row_h
        c.line(x, ry, x + width, ry)
        if data and i < len(data):
            cx = x
            for val, cw in zip(data[i], widths):
                c.setFont("Sans", 7.5)
                c.setFillColor(C["ink"])
                c.drawString(cx + 5, ry + 6, str(val))
                cx += cw
    bottom = top - rows * row_h
    cx = x
    c.setLineWidth(0.4)
    for cw in widths[:-1]:
        cx += cw
        c.line(cx, top, cx, bottom)
    return bottom


def checkbox(c, x, y, size=8):
    c.setStrokeColor(C["teal"])
    c.setLineWidth(0.8)
    c.roundRect(x, y, size, size, 1.5, stroke=1, fill=0)


def checklist(c, x, y, width, items, row_h=16, blanks=0):
    """Checkbox list. Returns y below it."""
    for item in list(items) + [""] * blanks:
        checkbox(c, x, y - 1)
        if item:
            c.setFont("Sans", 8)
            c.setFillColor(C["ink"])
            c.drawString(x + 14, y, item)
        else:
            c.setStrokeColor(C["line"])
            c.setLineWidth(0.6)
            c.line(x + 14, y - 1, x + width, y - 1)
        y -= row_h
    return y


def box(c, x, y_top, width, height, title=None, lines=True, line_gap=17):
    """Rounded outline box, optional title tab and write-in lines."""
    c.setStrokeColor(C["sage"])
    c.setLineWidth(0.9)
    c.roundRect(x, y_top - height, width, height, 6, stroke=1, fill=0)
    start = y_top - 10
    if title:
        c.setFont("SansSemi", 7.5)
        c.setFillColor(C["teal"])
        c.drawString(x + 10, y_top - 16, title.upper())
        start = y_top - 22
    if lines:
        c.setStrokeColor(C["line"])
        c.setLineWidth(0.5)
        ly = start - line_gap
        while ly > y_top - height + 8:
            c.line(x + 10, ly, x + width - 10, ly)
            ly -= line_gap


def stat_box(c, x, y_top, width, height, label, hint=None, fill="sage_light"):
    """Filled box with a label, space to write a number."""
    c.setFillColor(C[fill])
    c.roundRect(x, y_top - height, width, height, 6, stroke=0, fill=1)
    c.setFont("SansSemi", 7)
    c.setFillColor(C["teal"])
    c.drawString(x + 9, y_top - 14, label.upper())
    if hint:
        c.setFont("Sans", 6.5)
        c.setFillColor(C["muted"])
        c.drawString(x + 9, y_top - height + 8, hint)


def dot_grid(c, x, y_top, width, height, step=14):
    c.setFillColor(C["sage"])
    yy = y_top - step / 2
    while yy > y_top - height:
        xx = x + step / 2
        while xx < x + width:
            c.circle(xx, yy, 0.7, stroke=0, fill=1)
            xx += step
        yy -= step

"""Recalculates every .xlsx in LibreOffice and fails on any formula error.

Recalculated copies land in build/recalc/ (used for the mockup screenshots).
"""
import subprocess
import sys

from openpyxl import load_workbook

from brand import BUILD, PRODUCTS

ERRORS = ("#VALUE!", "#REF!", "#NAME?", "#DIV/0!", "#N/A", "#NUM!", "#NULL!", "Err:")

out = BUILD / "recalc"
out.mkdir(parents=True, exist_ok=True)
bad = 0
for xl in sorted(PRODUCTS.glob("*/*.xlsx")):
    subprocess.run(["soffice", "--headless", "--calc", "--convert-to", "xlsx", "--outdir", str(out), str(xl)],
                   check=True, capture_output=True)
    wb = load_workbook(out / xl.name, data_only=True)
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith(ERRORS):
                    bad += 1
                    if bad < 20:
                        print(f"ERROR {xl.name} {ws.title}!{c.coordinate} = {c.value}")
    print(f"checked {xl.name}")
sys.exit(1 if bad else 0)

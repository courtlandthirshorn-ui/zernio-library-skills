#!/usr/bin/env bash
# Rebuilds every product file, listing image and listing text.
# Needs: python3 (reportlab, openpyxl, pillow), LibreOffice (soffice), pdftoppm, node + playwright.
set -euo pipefail
cd "$(dirname "$0")"
python3 pdf_products.py
python3 xlsx_products.py
python3 verify_xlsx.py      # recalculates in LibreOffice, fails on any formula error
python3 mockups.py
python3 listings.py
python3 bundle.py
echo "Done."

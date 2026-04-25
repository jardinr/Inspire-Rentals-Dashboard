"""
format_excel.py  -  Inspire Rentals CSV to formatted Excel
Run: python format_excel.py
Requires: openpyxl  (pip install openpyxl)
"""

import csv, os, sys
sys.stdout.reconfigure(encoding="utf-8")   # safe UTF-8 on Windows

from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# ── PATHS ─────────────────────────────────────────────────────────────────────
BASE = (r"c:\Users\Jardin\OneDrive\Documents\Market\Copy"
        r"\SMAIDM\SMAIDM\UAE\Beluga Events Platform"
        r"\Inspire Rentals Stock Opt")
SRC  = os.path.join(BASE, "CSV")
OUT  = os.path.join(BASE, "Inspire Inv Audit Margins")

FILES = {
    "Inspire_Inventory_Audit_Margins.csv": "Audit Margins",
    "liquidation_targets_v1.csv":          "Liquidation Targets",
    "stock_analysis_full_results.csv":     "Full Analysis",
    "inspire_optimal_soh_report.csv":      "Optimal SOH Report",
}

# ── COLOURS ───────────────────────────────────────────────────────────────────
TEAL_DARK  = "00636E"
TEAL_LIGHT = "E6F4F5"
WHITE      = "FFFFFF"
GOLD       = "C9A84C"
GREEN_FILL = "D6F0D6"
RED_FILL   = "FAD7D7"
AMBER_FILL = "FFF3CD"

STATUS_MAP = {
    "healthy":         GREEN_FILL,
    "underperforming": AMBER_FILL,
    "dead stock":      RED_FILL,
    "low risk":        GREEN_FILL,
    "monitor":         AMBER_FILL,
    "critical":        RED_FILL,
    "liquidate":       RED_FILL,
    "reduce":          AMBER_FILL,
    "retain":          GREEN_FILL,
}

# ── STYLE HELPERS ─────────────────────────────────────────────────────────────
def _side(style, color):      return Side(style=style, color=color)
def thin_border():
    s = _side("thin", "CCCCCC")
    return Border(left=s, right=s, top=s, bottom=s)
def header_border():
    b = _side("medium", GOLD)
    return Border(left=b, right=b, top=b, bottom=b)

def header_fill():  return PatternFill("solid", fgColor=TEAL_DARK)
def alt_a():        return PatternFill("solid", fgColor=TEAL_LIGHT)
def alt_b():        return PatternFill("solid", fgColor=WHITE)
def sfill(v):       return PatternFill("solid", fgColor=STATUS_MAP.get(v.lower().strip(), WHITE))

def hfont():  return Font(name="Calibri", bold=True, color="FFFFFF", size=10)
def dfont():  return Font(name="Calibri", size=9)
def tfont():  return Font(name="Calibri Light", bold=True, color=TEAL_DARK, size=13)

def ctr(): return Alignment(horizontal="center", vertical="center", wrap_text=False)
def lft(): return Alignment(horizontal="left",   vertical="center", wrap_text=False)
def rgt(): return Alignment(horizontal="right",  vertical="center", wrap_text=False)

CURRENCY_KEYS = {"revenue","rent","cost","margin","saving","annual","monthly","total","budget"}
PERCENT_KEYS  = {"ratio","percent","pct","rate"}

def num_fmt(hdr):
    h = hdr.lower()
    if any(k in h for k in CURRENCY_KEYS): return "#,##0.00"
    if any(k in h for k in PERCENT_KEYS):  return "0.00%"
    return None

STATUS_HDRS = {"status","health","recommendation","action","flag"}
def is_status(hdr):
    return any(k in hdr.lower() for k in STATUS_HDRS)

def is_num(v):
    try: float(v); return True
    except: return False

def fmt_val(v):
    try:
        f = float(v)
        return int(f) if f == int(f) else round(f, 2)
    except:
        return v

# ── CORE FORMATTER ────────────────────────────────────────────────────────────
def format_csv(src, sheet_name, dest):
    with open(src, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    if not rows:
        print(f"  [WARN] Empty: {src}")
        return

    headers = rows[0]
    data    = rows[1:]
    nc      = len(headers)

    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name[:31]

    # Title
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=nc)
    tc = ws.cell(row=1, column=1)
    tc.value     = f"Inspire Rentals  |  {sheet_name}"
    tc.font      = tfont()
    tc.fill      = PatternFill("solid", fgColor="F0F8F9")
    tc.alignment = lft()
    tc.border    = header_border()
    ws.row_dimensions[1].height = 22

    # Header
    for ci, h in enumerate(headers, 1):
        c = ws.cell(row=2, column=ci)
        c.value     = h.replace("_", " ").title()
        c.font      = hfont()
        c.fill      = header_fill()
        c.alignment = ctr()
        c.border    = header_border()
    ws.row_dimensions[2].height = 18

    # Data
    for ri, row in enumerate(data, 3):
        fill = alt_a() if ri % 2 == 1 else alt_b()
        for ci, val in enumerate(row, 1):
            c        = ws.cell(row=ri, column=ci)
            c.border = thin_border()
            c.font   = dfont()
            hdr      = headers[ci - 1]

            if is_status(hdr):
                c.value     = val
                c.fill      = sfill(val)
                c.alignment = ctr()
                c.font      = Font(name="Calibri", size=9, bold=True)
            elif is_num(val):
                c.value     = fmt_val(val)
                fmt         = num_fmt(hdr)
                if fmt:
                    c.number_format = fmt
                c.alignment = rgt()
                c.fill      = fill
            else:
                c.value     = val
                c.alignment = lft()
                c.fill      = fill

        ws.row_dimensions[ri].height = 15

    # Column widths (sample first 200 rows for speed)
    for ci, h in enumerate(headers, 1):
        vals    = [str(ws.cell(row=r, column=ci).value or "")
                   for r in range(2, min(len(data)+3, 202))]
        max_len = max((len(v) for v in vals), default=8)
        max_len = max(max_len, len(h.replace("_", " ").title()))
        ws.column_dimensions[get_column_letter(ci)].width = min(max(max_len + 2, 8), 45)

    ws.freeze_panes = ws["A3"]
    ws.auto_filter.ref = f"A2:{get_column_letter(nc)}{len(data)+2}"

    wb.save(dest)
    print(f"  [OK] {os.path.basename(dest)}  ({len(data):,} rows)")

# ── MAIN ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(f"\n[INFO] Formatting {len(FILES)} workbooks into Excel ...\n")

    for csv_file, label in FILES.items():
        src_path = os.path.join(SRC, csv_file)
        if not os.path.exists(src_path):
            print(f"  [SKIP] Not found: {src_path}")
            continue
        dest_path = os.path.join(OUT, csv_file.replace(".csv", "_formatted.xlsx"))
        print(f"  Processing: {label}")
        format_csv(src_path, label, dest_path)

    print(f"\n[DONE] Files saved to:\n   {OUT}\n")

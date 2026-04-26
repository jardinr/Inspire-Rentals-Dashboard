"""
embed_data.py
=============
Makes Inspire_Rentals_Presentation.html fully self-contained:
  1. Replaces xlsx href links with base64 data URIs so downloads work anywhere.
  2. Injects 4 new data slides with searchable, paginated HTML tables.

Run from the project root:
    python embed_data.py
"""
import os, csv, json, base64, sys, re
sys.stdout.reconfigure(encoding="utf-8")

BASE    = os.path.dirname(os.path.abspath(__file__))
HTML_IN = os.path.join(BASE, "Inspire_Rentals_Presentation.html")
CSV_DIR = os.path.join(BASE, "CSV")
XLS_DIR = os.path.join(BASE, "Inspire Inv Audit Margins")

XLSX_MAP = {
    "Inspect Inv Audit Margins/Inspire_Inventory_Audit_Margins_formatted.xlsx":
        "Inspire_Inventory_Audit_Margins_formatted.xlsx",
    "Inspire Inv Audit Margins/Inspire_Inventory_Audit_Margins_formatted.xlsx":
        "Inspire_Inventory_Audit_Margins_formatted.xlsx",
    "Inspire Inv Audit Margins/liquidation_targets_v1_formatted.xlsx":
        "liquidation_targets_v1_formatted.xlsx",
    "Inspire Inv Audit Margins/stock_analysis_full_results_formatted.xlsx":
        "stock_analysis_full_results_formatted.xlsx",
    "Inspire Inv Audit Margins/inspire_optimal_soh_report_formatted.xlsx":
        "inspire_optimal_soh_report_formatted.xlsx",
}

# ── CURRENCY FORMATTER ───────────────────────────────────────────────
def rands(v):
    try:
        f = float(v)
        if abs(f) >= 1e6: return f"R{f/1e6:.1f}M"
        if abs(f) >= 1e3: return f"R{int(round(f/1e3))}K"
        return f"R{int(round(f))}"
    except: return str(v)

def pct(v):
    try: return f"{float(v)*100:.1f}%"
    except: return str(v)

def num(v):
    try: return f"{int(float(v)):,}"
    except: return str(v)

# ── 1. LOAD CSVs ─────────────────────────────────────────────────────
def load_csv(filename, sort_by=None, reverse=True, limit=None):
    path = os.path.join(CSV_DIR, filename)
    with open(path, encoding="utf-8-sig") as f:
        lines = f.readlines()
    
    # Find the header row (skipping title rows like "Inspire Rentals | ...")
    header_idx = 0
    for i, line in enumerate(lines):
        # Look for common header keywords
        if "Id," in line or "Name," in line or "Product Group Name" in line:
            header_idx = i
            break
    
    # Use the identified header and subsequent rows
    reader = csv.DictReader(lines[header_idx:])
    rows = []
    for row in reader:
        # Normalize keys: lowercase and replace spaces with underscores
        normalized_row = {k.strip().lower().replace(" ", "_"): v for k, v in row.items() if k}
        rows.append(normalized_row)
    
    if sort_by:
        # Normalize sort_by key for lookup
        sort_key = sort_by.strip().lower().replace(" ", "_")
        # Convert to float safely
        def safe_float(v):
            if not v: return 0.0
            try: return float(str(v).replace(",", "").replace("R", "").strip()) 
            except: return 0.0
        rows.sort(key=lambda r: safe_float(r.get(sort_key, 0)), reverse=reverse)
    
    if limit:
        rows = rows[:limit]
    return rows

print("Loading CSV data...")
liq_rows   = load_csv("liquidation_targets_v1.csv",         "annual_rent_cost")
audit_rows = load_csv("Inspire_Inventory_Audit_Margins.csv","annual_rent_cost")
full_rows  = load_csv("stock_analysis_full_results.csv",    "annual_rent_cost")
opt_rows   = load_csv("inspire_optimal_soh_report.csv",     "rent_saving_if_optimised")
print(f"  Liquidation:  {len(liq_rows):,} rows")
print(f"  Audit Margins:{len(audit_rows):,} rows")
print(f"  Full Results: {len(full_rows):,} rows")
print(f"  Optimal SOH:  {len(opt_rows):,} rows")

import tempfile
import shutil

# ── 2. BASE64 XLSX ───────────────────────────────────────────────────
def b64_xlsx(filename):
    path = os.path.join(XLS_DIR, filename)
    if not os.path.exists(path):
        print(f"  WARNING: {filename} not found, skipping embed")
        return None
    try:
        with open(path, "rb") as f:
            data = f.read()
    except PermissionError:
        tmp = tempfile.mktemp(suffix=".xlsx")
        shutil.copy2(path, tmp)
        with open(tmp, "rb") as f:
            data = f.read()
        os.remove(tmp)
    b64 = base64.b64encode(data).decode("ascii")
    print(f"  {filename}: {len(data)/1024:.0f} KB → {len(b64)/1024:.0f} KB b64")
    return f"data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{b64}"

print("\nEncoding xlsx files...")
XLSX_DATA = {}
XLSX_DATA["audit"]  = b64_xlsx("Inspire_Inventory_Audit_Margins_formatted.xlsx")
XLSX_DATA["liq"]    = b64_xlsx("liquidation_targets_v1_formatted.xlsx")
XLSX_DATA["full"]   = b64_xlsx("stock_analysis_full_results_formatted.xlsx")
XLSX_DATA["opt"]    = b64_xlsx("inspire_optimal_soh_report_formatted.xlsx")

# ── 3. STATUS BADGE HELPER ───────────────────────────────────────────
def status_badge(status):
    st = str(status).strip()
    if "Dead" in st:   return f'<span style="background:rgba(239,68,68,0.12);color:#EF4444;font-size:9px;font-weight:800;padding:2px 7px;border-radius:100px;white-space:nowrap;">{st}</span>'
    if "Under" in st:  return f'<span style="background:rgba(245,158,11,0.12);color:#F59E0B;font-size:9px;font-weight:800;padding:2px 7px;border-radius:100px;white-space:nowrap;">{st}</span>'
    if "Healthy" in st:return f'<span style="background:rgba(16,185,129,0.12);color:#10B981;font-size:9px;font-weight:800;padding:2px 7px;border-radius:100px;white-space:nowrap;">{st}</span>'
    return f'<span style="background:#eee;color:#666;font-size:9px;padding:2px 7px;border-radius:100px;">{st}</span>'

# ── 4. TABLE BUILDER ─────────────────────────────────────────────────
def build_table_slide(slide_id, label, title, subtitle, rows, columns,
                      dl_key=None, search_placeholder="Search items..."):
    """columns = list of (header, field, formatter_fn)"""

    # Build rows HTML (all rows, JS handles pagination + search)
    all_trs = []
    for r in rows:
        tds = []
        for _, field, fmt_fn in columns:
            val = r.get(field, "")
            tds.append(f"<td>{fmt_fn(val) if fmt_fn else val}</td>")
        # store raw searchable text as data attr on tr
        raw = " ".join(str(r.get(f,"")) for _, f, _ in columns).lower()
        all_trs.append(f'<tr data-raw="{raw}">{"".join(tds)}</tr>')

    thead_ths = "".join(f"<th>{h}</th>" for h, _, _ in columns)
    tbody_html = "\n".join(all_trs)

    dl_btn = ""
    if dl_key and XLSX_DATA.get(dl_key):
        dl_btn = f'<a href="{XLSX_DATA[dl_key]}" download title="Download full Excel workbook" style="background:var(--teal);color:white;text-decoration:none;padding:5px 12px;border-radius:6px;font-size:9.5px;font-weight:800;letter-spacing:1px;white-space:nowrap;">&#8595; Download Excel</a>'

    uid = slide_id.replace("-","_")

    return f"""
<!-- ══════════════════════════════════════════════════════════════════
     DATA SLIDE — {title.upper()}
════════════════════════════════════════════════════════════════════ -->
<div class="slide" id="{slide_id}" style="background:var(--light-grey);padding:40px 44px 30px;overflow-y:auto;">
    <div class="slide-label">{label}</div>
    <h2 class="slide-title" style="font-size:22px;margin-bottom:10px;">{title}</h2>
    <p style="font-size:12px;color:var(--grey);margin-bottom:15px;max-width:800px;">{subtitle}</p>

    <!-- Controls bar -->
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;flex-wrap:wrap;">
        <input type="text" id="search_{uid}" placeholder="{search_placeholder}"
               oninput="filterTable_{uid}()"
               style="flex:1;min-width:200px;padding:7px 12px;border:1px solid #ddd;border-radius:6px;font-family:Montserrat,sans-serif;font-size:11px;color:var(--charcoal);">
        <div style="display:flex;gap:6px;align-items:center;">
            <button onclick="changePage_{uid}(-1)" style="background:white;border:1px solid #ddd;padding:5px 11px;border-radius:6px;cursor:pointer;font-size:11px;font-weight:700;">&#8592;</button>
            <span id="pageinfo_{uid}" style="font-size:10px;font-weight:700;color:var(--grey);white-space:nowrap;">Page 1</span>
            <button onclick="changePage_{uid}(1)"  style="background:white;border:1px solid #ddd;padding:5px 11px;border-radius:6px;cursor:pointer;font-size:11px;font-weight:700;">&#8594;</button>
        </div>
        <span id="rowcount_{uid}" style="font-size:10px;color:var(--grey);font-weight:600;white-space:nowrap;">{len(rows):,} rows</span>
        {dl_btn}
    </div>

    <!-- Table -->
    <div style="overflow-x:auto;border-radius:10px;border:1px solid #e5e7eb;background:white;box-shadow:0 4px 14px rgba(0,0,0,0.05);max-height:60vh;overflow-y:auto;">
        <table id="tbl_{uid}" style="width:100%;border-collapse:collapse;font-size:10px;font-family:Montserrat,sans-serif;">
            <thead>
                <tr style="background:var(--teal);color:white;text-align:left;position:sticky;top:0;z-index:10;">{thead_ths}</tr>
            </thead>
            <tbody id="tbody_{uid}">
{tbody_html}
            </tbody>
        </table>
    </div>

    <script>
    (function(){{
        const PER_PAGE = 15;
        let page_{uid} = 1;
        let filtered_{uid} = [];

        function getRows() {{
            return Array.from(document.querySelectorAll('#tbody_{uid} tr'));
        }}

        function render_{uid}() {{
            const rows = filtered_{uid}.length ? filtered_{uid} : getRows();
            const total = rows.length;
            const pages = Math.max(1, Math.ceil(total / PER_PAGE));
            if (page_{uid} > pages) page_{uid} = pages;
            const start = (page_{uid} - 1) * PER_PAGE;
            const end   = start + PER_PAGE;
            getRows().forEach(r => r.style.display = 'none');
            rows.slice(start, end).forEach((r, i) => {{
                r.style.display = '';
                r.style.background = i % 2 === 0 ? '#fff' : '#f8fafb';
            }});
            document.getElementById('pageinfo_{uid}').innerText =
                `Page ${{page_{uid}}} / ${{pages}}`;
            document.getElementById('rowcount_{uid}').innerText =
                `${{total.toLocaleString()}} rows`;
        }}

        window.filterTable_{uid} = function() {{
            const q = document.getElementById('search_{uid}').value.toLowerCase();
            filtered_{uid} = q
                ? getRows().filter(r => r.dataset.raw.includes(q))
                : [];
            page_{uid} = 1;
            render_{uid}();
        }};

        window.changePage_{uid} = function(dir) {{
            const rows = filtered_{uid}.length ? filtered_{uid} : getRows();
            const pages = Math.max(1, Math.ceil(rows.length / PER_PAGE));
            page_{uid} = Math.min(pages, Math.max(1, page_{uid} + dir));
            render_{uid}();
        }};

        // Style header cells
        document.querySelectorAll('#tbl_{uid} thead th').forEach(th => {{
            th.style.cssText = 'padding:9px 11px;font-size:9.5px;font-weight:800;letter-spacing:0.5px;white-space:nowrap;';
        }});
        document.querySelectorAll('#tbl_{uid} td').forEach(td => {{
            td.style.cssText = 'padding:6px 11px;border-bottom:1px solid #f3f4f6;white-space:nowrap;color:#1a1a1a;';
        }});

        render_{uid}();
    }})();
    </script>
</div>
<!-- END DATA SLIDE -->
"""

# ── 5. BUILD ALL 4 TABLE SLIDES ──────────────────────────────────────
print("\nBuilding data slides...")

# Split Liquidation rows by store
liq_rows_ct = [r for r in liq_rows if r.get('store_name_clean') == 'Cape Town']
liq_rows_jhb = [r for r in liq_rows if r.get('store_name_clean') == 'Johannesburg']

# Slide A1: Liquidation Targets CT
slide_liq_ct = build_table_slide(
    slide_id="slide-liquidation-ct",
    label="Data: Flagged Items — Cape Town",
    title="Liquidation Targets — Cape Town",
    subtitle=f"All {len(liq_rows_ct):,} flagged (Dead Stock + Underperforming) line items for Cape Town sorted by annual rent cost. Search by product name. Download the Excel for full column detail.",
    rows=liq_rows_ct,
    columns=[
        ("Product Name",       "name",             None),
        ("Est. SOH",           "estimated_soh",     num),
        ("Annual Rent Cost",   "annual_rent_cost",  rands),
        ("Status",             "status",            status_badge),
    ],
    dl_key="liq",
    search_placeholder="Search by name...",
)

# Slide A2: Liquidation Targets JHB
slide_liq_jhb = build_table_slide(
    slide_id="slide-liquidation-jhb",
    label="Data: Flagged Items — Johannesburg",
    title="Liquidation Targets — Johannesburg",
    subtitle=f"All {len(liq_rows_jhb):,} flagged (Dead Stock + Underperforming) line items for Johannesburg sorted by annual rent cost. Search by product name. Download the Excel for full column detail.",
    rows=liq_rows_jhb,
    columns=[
        ("Product Name",       "name",             None),
        ("Est. SOH",           "estimated_soh",     num),
        ("Annual Rent Cost",   "annual_rent_cost",  rands),
        ("Status",             "status",            status_badge),
    ],
    dl_key="liq",
    search_placeholder="Search by name...",
)

# Slide B: Audit Margins
slide_audit = build_table_slide(
    slide_id="slide-audit",
    label="Data: Full Inventory Audit & Margin Analysis",
    title="Inventory Audit — Margins & Rent Efficiency",
    subtitle=f"All {len(audit_rows):,} SKU-store lines with revenue, rent cost, margin per unit and rent-to-revenue ratio. Sorted by annual rent cost descending.",
    rows=audit_rows,
    columns=[
        ("Product",             "name",                  None),
        ("Category",            "product_group_name",    None),
        ("Store",               "store_name_clean",      None),
        ("SOH",                 "estimated_soh",         num),
        ("Annual Revenue",      "annual_revenue",        rands),
        ("Annual Rent Cost",    "annual_rent_cost",      rands),
        ("Rent/Rev Ratio",      "rent_to_revenue_ratio", pct),
        ("Status",              "status",                status_badge),
    ],
    dl_key="audit",
    search_placeholder="Search by product or category...",
)

# Slide C: Optimal SOH
slide_opt = build_table_slide(
    slide_id="slide-optimal",
    label="Data: Optimal Stock Holding Report",
    title="Optimal SOH — Recommended vs. Actual",
    subtitle=f"All {len(opt_rows):,} lines showing current SOH vs. recommended optimal SOH, with projected rent saving if right-sized. Sorted by potential saving descending.",
    rows=opt_rows,
    columns=[
        ("Product",            "name",                   None),
        ("Store",              "store_name_clean",       None),
        ("Action",             "action",                 None),
        ("Current SOH",        "estimated_soh",          num),
        ("Optimal SOH",        "optimal_soh",            num),
        ("Annual Rent",        "annual_rent_cost",       rands),
        ("Optimal Rent",       "optimal_annual_rent",    rands),
        ("Saving If Optimised","rent_saving_if_optimised",rands),
        ("Status",             "status",                 status_badge),
    ],
    dl_key="opt",
    search_placeholder="Search by product or action...",
)

# Slide D: Full Stock Analysis
slide_full = build_table_slide(
    slide_id="slide-full-analysis",
    label="Data: Complete Stock Analysis Results",
    title="Full Stock Analysis — All 7,274 SKU Lines",
    subtitle=f"Complete dataset including all {len(full_rows):,} SKU-store lines. Includes healthy, underperforming and dead stock. Rent and revenue figures at R50/m²/pm base rate.",
    rows=full_rows,
    columns=[
        ("Product",          "name",               None),
        ("Category",         "product_group_name", None),
        ("Store",            "store_name_clean",   None),
        ("SOH",              "estimated_soh",      num),
        ("Annual Revenue",   "annual_revenue",     rands),
        ("Annual Rent",      "annual_rent_cost",   rands),
        ("Area m²",          "estimated_area_m2",  lambda v: f"{float(v):.1f}" if v else ""),
        ("Rent/Rev",         "rent_to_revenue_ratio", pct),
        ("Status",           "status",             status_badge),
    ],
    dl_key="full",
    search_placeholder="Search by product, category or store...",
)

all_slides_end = slide_audit + slide_opt + slide_full
print(f"  Data slides built.")

# ── 6. PATCH HTML ────────────────────────────────────────────────────
print("\nPatching HTML...")
with open(HTML_IN, encoding="utf-8") as f:
    html = f.read()

original_size = len(html)

# 6a. Replace xlsx hrefs with base64 data URIs
for rel_path, xlsx_key in [
    ("Inspire Inv Audit Margins/Inspire_Inventory_Audit_Margins_formatted.xlsx", "audit"),
    ("Inspire Inv Audit Margins/liquidation_targets_v1_formatted.xlsx",          "liq"),
    ("Inspire Inv Audit Margins/stock_analysis_full_results_formatted.xlsx",     "full"),
    ("Inspire Inv Audit Margins/inspire_optimal_soh_report_formatted.xlsx",      "opt"),
]:
    uri = XLSX_DATA.get(xlsx_key)
    if uri:
        html = html.replace(f'href="{rel_path}"', f'href="{uri}"')
        count = html.count(uri[:50])
        print(f"  href replaced: {os.path.basename(rel_path)} ({count} occurrence/s)")

# 6b. Remove any previously injected data slides (idempotent)
html = re.sub(
    r'\n?<!-- ═+\s*DATA SLIDE[\s\S]*?<!-- END DATA SLIDE -->\n?',
    '',
    html
)

# 6c. Inject specific data slides BEFORE the next section to avoid nesting
import re

# Insert CT liquidation BEFORE Slide 6 (JOHANNESBURG HUB)
html, count_ct = re.subn(
    r'(<!-- ═+\r?\n\s*SLIDE 6 [-—] JOHANNESBURG HUB)',
    lambda m: slide_liq_ct + "\n" + m.group(1),
    html
)

# Insert JHB liquidation BEFORE Slide 7 (3-MONTH EXECUTION ROADMAP)
html, count_jhb = re.subn(
    r'(<!-- ═+\r?\n\s*SLIDE 7 [-—] 3-MONTH EXECUTION ROADMAP)',
    lambda m: slide_liq_jhb + "\n" + m.group(1),
    html
)

if count_ct == 0: print("Warning: CT injection point (Slide 6 marker) not found.")
if count_jhb == 0: print("Warning: JHB injection point (Slide 7 marker) not found.")

# 6d. Inject remaining data slides just before </div><!-- /deck -->
INJECT_MARKER = "</div><!-- /deck -->"
if INJECT_MARKER not in html:
    # fallback
    INJECT_MARKER = "</div>\n\n</div><!-- /deck -->"

html = html.replace(INJECT_MARKER, all_slides_end + "\n" + INJECT_MARKER)
print(f"  Data slides injected.")

# 6e. Save
with open(HTML_IN, "w", encoding="utf-8") as f:
    f.write(html)

new_size = len(html)
print(f"\n{'='*55}")
print(f"Done!  {HTML_IN}")
print(f"Original size: {original_size/1024:.0f} KB")
print(f"New size:      {new_size/1024:.0f} KB")
print(f"Added:         {(new_size-original_size)/1024:.0f} KB")
print(f"{'='*55}")
print("\nThe presentation is now fully self-contained with separated CT & JHB slides.")
print("Send the single HTML file — no zip, no Excel files needed.")

"""
package_for_client.py
=====================
Creates a self-contained ZIP package of the Inspire Rentals presentation
that a client can open and use without any server or special software.

Usage:
    python package_for_client.py

Output:
    Inspire_Rentals_Recovery_Hub.zip  (in the same folder as this script)

The ZIP contains:
    Inspire_Rentals_Recovery_Hub/
    ├── Inspire_Rentals_Presentation.html   (the interactive deck)
    ├── Inspire Inv Audit Margins/           (all 4 formatted Excel workbooks)
    │   ├── Inspire_Inventory_Audit_Margins_formatted.xlsx
    │   ├── liquidation_targets_v1_formatted.xlsx
    │   ├── stock_analysis_full_results_formatted.xlsx
    │   └── inspire_optimal_soh_report_formatted.xlsx
    └── README - Open Me First.txt
"""

import os, zipfile, shutil, sys
from datetime import datetime

# ── CONFIG ───────────────────────────────────────────────────────────
SCRIPT_DIR   = os.path.dirname(os.path.abspath(__file__))
HTML_FILE    = os.path.join(SCRIPT_DIR, "Inspire_Rentals_Presentation.html")
EXCEL_DIR    = os.path.join(SCRIPT_DIR, "Inspire Inv Audit Margins")
OUTPUT_ZIP   = os.path.join(SCRIPT_DIR, "Inspire_Rentals_Recovery_Hub.zip")
ZIP_ROOT     = "Inspire Rentals Recovery Hub"   # folder name inside the ZIP

EXCEL_FILES  = [
    "Inspire_Inventory_Audit_Margins_formatted.xlsx",
    "liquidation_targets_v1_formatted.xlsx",
    "stock_analysis_full_results_formatted.xlsx",
    "inspire_optimal_soh_report_formatted.xlsx",
]

README_TEXT  = f"""INSPIRE RENTALS — STOCK OPTIMIZATION DASHBOARD
=============================================
Prepared: {datetime.now().strftime('%d %B %Y')}

This package contains your interactive strategy deck and supporting data.

QUICK START:
-----------
1. UNZIP THIS FOLDER: Right-click the ZIP file and select "Extract All".
2. OPEN THE DECK: Double-click 'Inspire_Rentals_Presentation.html' to open it in your browser.
3. VIEW DATA: The supporting Excel workbooks are in the 'Inspire Inv Audit Margins' folder.

HOW TO USE:
----------
• Use your arrow keys or the on-screen buttons to move through the slides.
• Click '⚙ Variables' at the top right to model different rent rates and targets.
• Click 'Download' buttons on data slides to open the relevant Excel reports.

Note: No installation or special software is required.
"""

# ── BUILD ZIP ────────────────────────────────────────────────────────
def build_package():
    errors = []

    # Check source files exist
    if not os.path.exists(HTML_FILE):
        errors.append(f"MISSING: {HTML_FILE}")
    for xf in EXCEL_FILES:
        p = os.path.join(EXCEL_DIR, xf)
        if not os.path.exists(p):
            errors.append(f"MISSING: {p}")

    if errors:
        print("Cannot build package — missing files:")
        for e in errors:
            print(f"  {e}")
        print("\nRun format_excel.py first to generate the Excel workbooks.")
        sys.exit(1)

    # Remove old ZIP if exists
    if os.path.exists(OUTPUT_ZIP):
        os.remove(OUTPUT_ZIP)
        print(f"Removed old: {os.path.basename(OUTPUT_ZIP)}")

    total_bytes = 0
    with zipfile.ZipFile(OUTPUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:

        # README
        readme_path = f"{ZIP_ROOT}/README - Open Me First.txt"
        zf.writestr(readme_path, README_TEXT)
        print(f"  + README - Open Me First.txt")

        # ── CONFIG INJECTION ─────────────────────────────────────────
        # We read dashboard_config.json and inject it into the HTML
        # so that it works perfectly even when the Flask bridge is offline.
        config_data = "{}"
        if os.path.exists(os.path.join(SCRIPT_DIR, "dashboard_config.json")):
            with open(os.path.join(SCRIPT_DIR, "dashboard_config.json"), "r") as f:
                config_data = f.read()
            # Note: We don't include the JSON file in the simple zip to keep it clean,
            # but its values are injected into the HTML below.
            print(f"  [Config values read from dashboard_config.json]")

        # HTML presentation — read and inject config
        sz = os.path.getsize(HTML_FILE)
        with open(HTML_FILE, "r", encoding="utf-8") as fh:
            html_content = fh.read()
        
        # Replace the hardcoded MASTER_CONFIG = null with the actual data
        import json
        try:
            cfg = json.loads(config_data)
            # Find the section to replace
            target_marker = "let MASTER_CONFIG = null;"
            replacement = f"let MASTER_CONFIG = {json.dumps(cfg, indent=4)};"
            
            # Also update the hardcoded objects if they exist
            if "GLOBAL_CONFIG" in cfg:
                html_content = html_content.replace("let GLOBAL_CONFIG = {", f"let GLOBAL_CONFIG = {json.dumps(cfg['GLOBAL_CONFIG'], indent=4)}; // {{" )
            if "CITY_CONFIG" in cfg:
                html_content = html_content.replace("let CITY_CONFIG = {", f"let CITY_CONFIG = {json.dumps(cfg['CITY_CONFIG'], indent=4)}; // {{" )
            if "DEFAULTS" in cfg:
                html_content = html_content.replace("let DEFAULTS = {", f"let DEFAULTS = {json.dumps(cfg['DEFAULTS'], indent=4)}; // {{" )
            
            html_content = html_content.replace(target_marker, replacement)
            print("  [Config Injected into HTML]")
        except Exception as e:
            print(f"  [Warning: Config injection failed: {e}]")

        arc_html = f"{ZIP_ROOT}/Inspire_Rentals_Presentation.html"
        zf.writestr(arc_html, html_content.encode("utf-8"))
        total_bytes += sz
        print(f"  + Inspire_Rentals_Presentation.html  ({sz/1024:.1f} KB)")

        # Excel files — read via shutil copy to temp to bypass Excel file locks
        import tempfile
        for xf in EXCEL_FILES:
            src = os.path.join(EXCEL_DIR, xf)
            arc = f"{ZIP_ROOT}/Inspire Inv Audit Margins/{xf}"
            sz  = os.path.getsize(src)
            try:
                # Try direct read first (works when file not open in Excel)
                with open(src, "rb") as fh:
                    data = fh.read()
            except PermissionError:
                # File locked by Excel — copy via temp file
                tmp = tempfile.mktemp(suffix=".xlsx")
                shutil.copy2(src, tmp)
                with open(tmp, "rb") as fh:
                    data = fh.read()
                os.remove(tmp)
            zf.writestr(arc, data)
            total_bytes += sz
            print(f"  + Inspire Inv Audit Margins/{xf}  ({sz/1024:.1f} KB)")

    zip_size = os.path.getsize(OUTPUT_ZIP)
    print(f"\n{'='*55}")
    print(f"Package ready:  {os.path.basename(OUTPUT_ZIP)}")
    print(f"ZIP size:       {zip_size/1024:.1f} KB  (source: {total_bytes/1024:.1f} KB)")
    print(f"Location:       {OUTPUT_ZIP}")
    print(f"{'='*55}")
    print("\nSend the ZIP file to your client.")
    print("They extract it, open the HTML, and everything works offline.")


if __name__ == "__main__":
    print("Building Inspire Rentals client package...\n")
    build_package()

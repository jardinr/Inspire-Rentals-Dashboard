import os, zipfile, shutil
from datetime import datetime

# --- CONFIG ---
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
ZIP_NAME = "Inspire_Rentals_Executive_Dashboard_FINAL.zip"
ZIP_ROOT = "Inspire Rentals Executive Dashboard"

FILES_TO_INCLUDE = [
    "Inspire_Rentals_Presentation.html",
    "dashboard_config.json",
    "lease_bridge.py",
    "lease_parser.py",
    "Refresh_Dashboard_Data.py",
    "embed_data.py",
    "Launch_Executive_Dashboard.bat"
]

DIRS_TO_INCLUDE = {
    "CSV": ["liquidation_targets_v1.csv", "liquidation_targets_v1_baseline.csv"],
    "Inspire Inv Audit Margins": [
        "Inspire_Inventory_Audit_Margins_formatted.xlsx",
        "liquidation_targets_v1_formatted.xlsx",
        "stock_analysis_full_results_formatted.xlsx",
        "inspire_optimal_soh_report_formatted.xlsx"
    ]
}

README_TEXT = f"""# Inspire Rentals: Stock Optimization Dashboard
## Executive Delivery Package
Prepared: {datetime.now().strftime('%d %B %Y')}

This package contains the fully audited, configuration-driven dashboard and the Lease Intelligence backend.

### Quick Start
1. Extract this ZIP folder to your local machine.
2. Run **Launch_Executive_Dashboard.bat**.
   - This will start the Python backend (Lease Bridge).
   - This will automatically open the Dashboard in your default browser.

### Components
- **Dashboard (HTML):** The main interactive presentation.
- **Lease Bridge (Python):** The API server handling dynamic config, PDF lease parsing, and the Hard Reset utility.
- **Config (JSON):** Centralized business logic (rent rates, waste targets, etc.).
- **Inventory (CSV):** Live and baseline data stored in the /CSV folder.
- **Audit Reports:** Formatted Excel workbooks in the /Inspire Inv Audit Margins folder.

### Requirements
- Python 3.x
- `pip install PyMuPDF Flask flask-cors` (for PDF intelligence features)

---
Confidential - For Internal Use Only.
"""

def create_zip():
    print(f"Creating {ZIP_NAME}...")
    output_path = os.path.join(ROOT_DIR, ZIP_NAME)
    
    # Remove old zip if exists
    if os.path.exists(output_path):
        os.remove(output_path)
    
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        # 1. Add individual files
        for filename in FILES_TO_INCLUDE:
            file_path = os.path.join(ROOT_DIR, filename)
            if os.path.exists(file_path):
                zf.write(file_path, os.path.join(ZIP_ROOT, filename))
                print(f"  + {filename}")
            else:
                print(f"  ! MISSING: {filename}")

        # 2. Add directories
        for dir_name, files in DIRS_TO_INCLUDE.items():
            dir_path = os.path.join(ROOT_DIR, dir_name)
            if os.path.exists(dir_path):
                for f in files:
                    f_path = os.path.join(dir_path, f)
                    if os.path.exists(f_path):
                        zf.write(f_path, os.path.join(ZIP_ROOT, dir_name, f))
                        print(f"  + {dir_name}/{f}")
                    else:
                        print(f"  ! MISSING: {dir_name}/{f}")

        # 3. Add README
        zf.writestr(os.path.join(ZIP_ROOT, "README.txt"), README_TEXT)
        print("  + README.txt")

    print(f"\nDone! Package created: {ZIP_NAME}")

if __name__ == "__main__":
    create_zip()

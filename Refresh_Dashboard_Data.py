"""
Refresh_Dashboard_Data.py
========================
The "Live Link" between Excel and the Dashboard.
1. Converts edited Excel (.xlsx) workbooks back to source CSVs.
2. Re-embeds the updated data and configs into the HTML presentation.
3. Ensures the system remains a "live work in progress".
"""
import os, pandas as pd, json, sys, subprocess

BASE = os.path.dirname(os.path.abspath(__file__))
XLS_DIR = os.path.join(BASE, "Inspire Inv Audit Margins")
CSV_DIR = os.path.join(BASE, "CSV")
HTML_FILE = os.path.join(BASE, "Inspire_Rentals_Presentation.html")
CONFIG_FILE = os.path.join(BASE, "dashboard_config.json")

# Map of Formatted Excel files to Source CSV files
SYNC_MAP = {
    "Inspire_Inventory_Audit_Margins_formatted.xlsx": "Inspire_Inventory_Audit_Margins.csv",
    "liquidation_targets_v1_formatted.xlsx":          "liquidation_targets_v1.csv",
    "stock_analysis_full_results_formatted.xlsx":     "stock_analysis_full_results.csv",
    "inspire_optimal_soh_report_formatted.xlsx":      "inspire_optimal_soh_report.csv"
}

def sync_excel_to_csv():
    print("--- SYNCING EXCEL TO LIVE DATA ---")
    for xlsx, csv_file in SYNC_MAP.items():
        src = os.path.join(XLS_DIR, xlsx)
        dst = os.path.join(CSV_DIR, csv_file)
        if os.path.exists(src):
            try:
                print(f"  Syncing {xlsx} -> {csv_file}...")
                df = pd.read_excel(src)
                df.to_csv(dst, index=False, encoding='utf-8-sig')
            except Exception as e:
                print(f"  [Error] Could not sync {xlsx}: {e}")
        else:
            print(f"  [Skip] {xlsx} not found.")

def run_embedding():
    print("\n--- RE-EMBEDDING DATA INTO DASHBOARD ---")
    if os.path.exists(os.path.join(BASE, "embed_data.py")):
        # We call the existing embed_data.py to do the heavy lifting of HTML patching
        subprocess.run([sys.executable, "embed_data.py"], check=True)
    else:
        print("  [Error] embed_data.py missing.")

def inject_latest_config():
    print("\n--- INJECTING LATEST CONFIG ---")
    if not os.path.exists(CONFIG_FILE) or not os.path.exists(HTML_FILE):
        return

    with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
        config_data = json.load(f)
    
    with open(HTML_FILE, 'r', encoding='utf-8') as f:
        html = f.read()
    
    # Update hardcoded config objects in HTML
    import re
    
    # Replace MASTER_CONFIG
    html = re.sub(r'let MASTER_CONFIG\s*=\s*.*?;', lambda m: f'let MASTER_CONFIG = {json.dumps(config_data, indent=4, ensure_ascii=False)};', html, flags=re.DOTALL)
    
    # Update GLOBAL_CONFIG if present
    if "GLOBAL_CONFIG" in config_data:
        html = re.sub(r'let GLOBAL_CONFIG\s*=\s*\{.*?\};', lambda m: f'let GLOBAL_CONFIG = {json.dumps(config_data["GLOBAL_CONFIG"], indent=4, ensure_ascii=False)};', html, flags=re.DOTALL)

    # Update CITY_CONFIG if present
    if "CITY_CONFIG" in config_data:
        html = re.sub(r'let CITY_CONFIG\s*=\s*\{.*?\};', lambda m: f'let CITY_CONFIG = {json.dumps(config_data["CITY_CONFIG"], indent=4, ensure_ascii=False)};', html, flags=re.DOTALL)

    # Update DEFAULTS if present
    if "DEFAULTS" in config_data:
        html = re.sub(r'let DEFAULTS\s*=\s*\{.*?\};', lambda m: f'let DEFAULTS = {json.dumps(config_data["DEFAULTS"], indent=4, ensure_ascii=False)};', html, flags=re.DOTALL)

    with open(HTML_FILE, 'w', encoding='utf-8') as f:
        f.write(html)
    print("  Config injection complete (MASTER_CONFIG, GLOBAL_CONFIG, CITY_CONFIG, DEFAULTS).")

if __name__ == "__main__":
    print("====================================================")
    print(" DASHBOARD LIVE SYNC: STARTING")
    print("====================================================")
    
    # 1. Excel -> CSV
    sync_excel_to_csv()
    
    # 2. CSV -> HTML (Embed tables and base64 excel files)
    run_embedding()
    
    # 3. JSON -> HTML (Financial logic)
    inject_latest_config()
    
    print("\n====================================================")
    print(" DASHBOARD IS NOW UP TO DATE")
    print("====================================================")

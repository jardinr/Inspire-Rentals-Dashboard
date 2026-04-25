import pandas as pd
import numpy as np
import sys
import os

# Set output encoding for emojis
sys.stdout.reconfigure(encoding='utf-8')

# Input configuration
EXCEL_FILE = 'Stock Revenue Utilisation JAN 23 to FEB 26[2][2].xlsx'
RENT_RATE_M2 = 50.0  # R50 per m2 per month

# Footprint Mapping (Estimated m2 per product group)
FOOTPRINT_MAP = {
    'Shade and Protection': 1.0,
    'Linen': 0.1,
    'Bar Stools': 0.5,
    'Shelving / Storage / Cupboards': 1.5,
    'Side Tables': 0.8,
    'Office Chairs': 0.6,
    'Components': 0.8,
    'Coffee Tables': 1.2,
    'Cafe Tables': 1.2,
    'Cocktail Counters': 1.5,
    'Dining Tables': 2.5,
    'Rugs and Carpets Various': 0.5, # Rolled
    'Electronic Equipment': 0.5,
    'Miscellaneous': 0.5,
    'Decorative Screens/ Backdrops': 2.0,
    'Flooring Boards': 1.0, # Stacked pallet
    'COUCH  1 DIV | SGL - Armchairs': 1.2,
    'Couch Triple / 4 Seaters or More': 3.5,
    'Table TOPS': 1.5,
    'Plants and Trees': 0.8,
    'Tables Miscellaneous': 1.5,
    'Fridges / Coolers': 1.0,
    'Cafe Chairs': 0.5,
    'Bean Bags': 1.0,
    'Seating Miscellaneous': 0.6,
    'Ottomans & Day Beds': 1.5,
    'Office Desks': 2.0,
    'Dining Chairs': 0.5,
    'Bar & Counters': 2.0,
    'LED Range': 0.5,
    'Crowd Control': 0.2,
    'Outdoor Range': 1.0,
    'Cocktail Tables': 1.0,
    'Decor Items': 0.3,
    'Climate Control': 1.0,
    'Couch Double': 2.5,
    'Couch LEATHER | 2 Division (DBL)': 2.5,
    'Couch CNR': 4.0,
    'Couch LEATHER | 1 Division (SGL)': 1.2,
    'Couch LEATHER | 3 Division (TRP)': 3.5,
    'couch 2 div fab': 2.5,
    'Legs': 0.4,
    'Occasional Chairs': 1.0,
}

# Stacking Factors (Vertical Efficiency)
# Logic: If stackable, 50% is on floor, 50% is stacked at Factor density.
# Area = (SOH * 0.5 * Footprint) + (SOH * 0.5 * Footprint / Factor)
STACKING_FACTORS = {
    'Bar Stools': 4,
    'Cafe Chairs': 4,
    'Dining Chairs': 4,
    'Office Chairs': 4,
    'Cocktail Tables': 4, # When broken down
    'Table TOPS': 10,  # "Like books"
    'Legs': 3,         # Nested
    'Components': 3,
    'Linen': 10,       # Shelved
    'Shade and Protection': 4, # Standing together
}

DEFAULT_FOOTPRINT = 1.0
DEFAULT_STACKING = 1

def analyze_stock():
    print(f"--- Loading Data from {EXCEL_FILE} ---")
    # Load data skipping the title row
    df = pd.read_excel(EXCEL_FILE, skiprows=1)
    
    # Basic Cleaning
    df['MONTH'] = pd.to_datetime(df['MONTH'], errors='coerce')
    df = df.dropna(subset=['MONTH']) # Remove 'XXX' and nan rows
    
    df['invoice_quantity'] = pd.to_numeric(df['invoice_quantity'], errors='coerce').fillna(0)
    df['revenue'] = pd.to_numeric(df['revenue'], errors='coerce').fillna(0)
    
    # Store cleaning
    df['store_name_clean'] = df['store_name'].apply(lambda x: 'Cape Town' if 'Cape Town' in str(x) else 'Johannesburg')

    print("--- Estimating Stock on Hand (SOH) by Peak Volume ---")
    # Estimate SOH by looking at the maximum units ever rented in a month
    soh_df = df.groupby(['id', 'name', 'product_group_name', 'store_name_clean']).agg({
        'invoice_quantity': 'max',
        'revenue': 'sum'
    }).reset_index()
    
    soh_df.rename(columns={'invoice_quantity': 'estimated_soh', 'revenue': 'total_revenue_period'}, inplace=True)
    
    # Annualized Revenue (3-year data Jan 23 - Feb 26 is 38 months approx)
    soh_df['annual_revenue'] = soh_df['total_revenue_period'] / 3.16 # 38 months / 12

    print("--- Calculating Spatial Footprint and Rent ---")
    def get_footprint(group):
        if pd.isna(group): return DEFAULT_FOOTPRINT
        for key in FOOTPRINT_MAP:
            if key in str(group):
                return FOOTPRINT_MAP[key]
        return DEFAULT_FOOTPRINT

    def get_stacking(name, group):
        # Specific component logic
        if 'Top' in str(name): return STACKING_FACTORS.get('Table TOPS', 10)
        if 'Leg' in str(name) or 'Base' in str(name): return STACKING_FACTORS.get('Legs', 3)
        
        # Category based logic
        if pd.isna(group): return DEFAULT_STACKING
        for key in STACKING_FACTORS:
            if key in str(group):
                return STACKING_FACTORS[key]
        return DEFAULT_STACKING

    soh_df['base_footprint'] = soh_df['product_group_name'].apply(get_footprint)
    soh_df['stacking_factor'] = soh_df.apply(lambda b: get_stacking(b['name'], b['product_group_name']), axis=1)

    # Area calculation: 50% non-stacked, 50% stacked
    soh_df['estimated_area_m2'] = (
        (soh_df['estimated_soh'] * 0.5 * soh_df['base_footprint']) + 
        (soh_df['estimated_soh'] * 0.5 * (soh_df['base_footprint'] / soh_df['stacking_factor']))
    )
    
    # Special case: if stacking factor is 1, it's just SOH * Footprint
    soh_df.loc[soh_df['stacking_factor'] == 1, 'estimated_area_m2'] = soh_df['estimated_soh'] * soh_df['base_footprint']

    # Monthly and Annual Rent
    soh_df['monthly_rent_cost'] = soh_df['estimated_area_m2'] * RENT_RATE_M2
    soh_df['annual_rent_cost'] = soh_df['monthly_rent_cost'] * 12

    # Revenue Efficiency
    soh_df['rent_to_revenue_ratio'] = (soh_df['annual_rent_cost'] / soh_df['annual_revenue']).replace(np.inf, 1.0).fillna(1.0)
    
    # Red Zone check
    soh_df['status'] = 'Healthy'
    soh_df.loc[soh_df['annual_revenue'] == 0, 'status'] = 'Dead Stock'
    soh_df.loc[(soh_df['status'] == 'Healthy') & (soh_df['rent_to_revenue_ratio'] > 0.5), 'status'] = 'Underperforming'

    print("--- Generating Report Summary ---")
    
    # Summary Table by Store
    summary = soh_df.groupby('store_name_clean').agg({
        'annual_revenue': 'sum',
        'annual_rent_cost': 'sum',
        'estimated_area_m2': 'sum'
    })
    summary['revenue_per_m2'] = summary['annual_revenue'] / summary['estimated_area_m2']
    print(summary)

    # Save to CSV
    soh_df.to_csv('stock_analysis_full_results.csv', index=False)
    
    # Write Markdown Report (Manual Formatting to avoid tabulate dependency)
    with open('stock_analysis_report.md', 'w', encoding='utf-8') as f:
        f.write("# Stock Utilization & Rent Analysis Report\n\n")
        f.write("Analyzed period: Jan 2023 - Feb 2026\n")
        f.write(f"Rent Rate: R{RENT_RATE_M2}/m2\n\n")
        
        f.write("## 1. Executive Summary\n\n")
        f.write("| Store | Annual Revenue | Annual Rent Cost | Estimated Area (m2) | Revenue / m2 |\n")
        f.write("| :--- | :---: | :---: | :---: | :---: |\n")
        for store, row in summary.iterrows():
            f.write(f"| {store} | R{row['annual_revenue']:,.2f} | R{row['annual_rent_cost']:,.2f} | {row['estimated_area_m2']:,.1f} | R{row['revenue_per_m2']:,.2f} |\n")
        
        f.write("\n## 2. Inventory Health Breakdown\n\n")
        health = soh_df.groupby('status').size()
        f.write("| Status | Item Count |\n")
        f.write("| :--- | :---: |\n")
        for status, count in health.items():
            f.write(f"| {status} | {count} |\n")
        
        f.write("\n## 3. Top 10 'Dead Stock' by Storage Cost (Annual)\n\n")
        f.write("| Name | Category | Store | Est. SOH | Annual Rent Cost |\n")
        f.write("| :--- | :--- | :--- | :---: | :---: |\n")
        dead_stock = soh_df[soh_df['status'] == 'Dead Stock'].sort_values('annual_rent_cost', ascending=False).head(10)
        for _, row in dead_stock.iterrows():
            f.write(f"| {row['name']} | {row['product_group_name']} | {row['store_name_clean']} | {row['estimated_soh']} | R{row['annual_rent_cost']:,.2f} |\n")
        
        f.write("\n## 4. Top 10 Underperforming Items (Rent > 50% Revenue)\n\n")
        f.write("| Name | Annual Revenue | Annual Rent Cost | Rent/Rev Ratio |\n")
        f.write("| :--- | :---: | :---: | :---: |\n")
        under = soh_df[soh_df['status'] == 'Underperforming'].sort_values('rent_to_revenue_ratio', ascending=False).head(10)
        for _, row in under.iterrows():
            f.write(f"| {row['name']} | R{row['annual_revenue']:,.2f} | R{row['annual_rent_cost']:,.2f} | {row['rent_to_revenue_ratio']:.1%} |\n")

    print(f"Done! Report saved to stock_analysis_report.md and CSV to stock_analysis_full_results.csv")

    print(f"Done! Report saved to stock_analysis_report.md and CSV to stock_analysis_full_results.csv")

if __name__ == "__main__":
    analyze_stock()

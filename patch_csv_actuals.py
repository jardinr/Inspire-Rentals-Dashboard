import pandas as pd

# Load actuals
df_assets = pd.read_excel(r'..\asset_listing_report_04-22-2026_05-43-28.xls')
def clean_store(s):
    s = str(s).lower()
    if 'johannesburg' in s: return 'Johannesburg'
    if 'cape town' in s: return 'Cape Town'
    return 'Other'
df_assets['store_name_clean'] = df_assets['store_name'].apply(clean_store)
df_assets['name'] = df_assets['name'].astype(str).str.strip().str.lower()
df_assets_grouped = df_assets.groupby(['name', 'store_name_clean'])['quantity_held'].sum().reset_index()

def patch_csv(filepath):
    df = pd.read_csv(filepath)
    df['name_lower'] = df['name'].astype(str).str.strip().str.lower()
    df = pd.merge(df, df_assets_grouped, left_on=['name_lower', 'store_name_clean'], right_on=['name', 'store_name_clean'], how='left', suffixes=('', '_y'))
    df['quantity_held'] = df['quantity_held'].fillna(0)
    
    # Overwrite estimated_soh
    df['estimated_soh'] = df['quantity_held']
    
    # Recalculate area and rent
    if 'base_footprint' in df.columns and 'stacking_factor' in df.columns:
        # Area calculation logic
        df['estimated_area_m2'] = (df['estimated_soh'] * 0.5 * df['base_footprint']) + (df['estimated_soh'] * 0.5 * (df['base_footprint'] / df['stacking_factor']))
        df.loc[df['stacking_factor'] == 1, 'estimated_area_m2'] = df['estimated_soh'] * df['base_footprint']
        df['monthly_rent_cost'] = df['estimated_area_m2'] * 50
        df['annual_rent_cost'] = df['monthly_rent_cost'] * 12
    
    if 'annual_revenue' in df.columns and 'annual_rent_cost' in df.columns:
        import numpy as np
        df['rent_to_revenue_ratio'] = (df['annual_rent_cost'] / df['annual_revenue']).replace(np.inf, 1.0).fillna(1.0)
    
    # Clean up
    if 'name_lower' in df.columns: del df['name_lower']
    if 'name_y' in df.columns: del df['name_y']
    if 'quantity_held' in df.columns: del df['quantity_held']
    
    df.to_csv(filepath, index=False)
    print(f"Patched {filepath}")

patch_csv('CSV/stock_analysis_full_results.csv')
patch_csv('CSV/liquidation_targets_v1.csv')
patch_csv('CSV/Inspire_Inventory_Audit_Margins.csv')
patch_csv('CSV/inspire_optimal_soh_report.csv')

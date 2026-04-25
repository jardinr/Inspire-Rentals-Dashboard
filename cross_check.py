import pandas as pd
import numpy as np

print("Loading previous analysis...")
df_targets = pd.read_csv('CSV/liquidation_targets_v1.csv')
print(f"Liquidation targets: {len(df_targets)} items")
print(f"Total estimated SOH for targets: {df_targets['estimated_soh'].sum():.0f}")

print("\nLoading new asset listing report...")
df_assets = pd.read_excel(r'..\asset_listing_report_04-22-2026_05-43-28.xls')

def clean_store(s):
    s = str(s).lower()
    if 'johannesburg' in s: return 'Johannesburg'
    if 'cape town' in s: return 'Cape Town'
    return 'Other'

df_assets['store_name_clean'] = df_assets['store_name'].apply(clean_store)
# group assets by name and store_name to get total quantity held per item per store
df_assets_grouped = df_assets.groupby(['name', 'store_name_clean'])['quantity_held'].sum().reset_index()

# Merge targets with actual assets
df_targets['name'] = df_targets['name'].astype(str).str.strip().str.lower()
df_assets_grouped['name'] = df_assets_grouped['name'].astype(str).str.strip().str.lower()

df_merged = pd.merge(df_targets, df_assets_grouped, on=['name', 'store_name_clean'], how='left')

# Fill NaN with 0
df_merged['quantity_held'] = df_merged['quantity_held'].fillna(0)

print(f"\nMatched {len(df_merged)} items")
print(f"Total ACTUAL SOH for targets: {df_merged['quantity_held'].sum():.0f}")

# Compare estimated SOH vs actual SOH
df_merged['soh_diff'] = df_merged['quantity_held'] - df_merged['estimated_soh']
df_merged['soh_diff_abs'] = df_merged['soh_diff'].abs()

print("\nDiscrepancies:")
print(f"Total items where Actual > Estimated: {len(df_merged[df_merged['soh_diff'] > 0])}")
print(f"Total items where Actual < Estimated: {len(df_merged[df_merged['soh_diff'] < 0])}")
print(f"Total items where Actual == Estimated: {len(df_merged[df_merged['soh_diff'] == 0])}")

print("\nTop 5 Over-estimated SOH:")
print(df_merged.sort_values('soh_diff', ascending=True)[['name', 'store_name_clean', 'estimated_soh', 'quantity_held', 'soh_diff']].head(5))

print("\nTop 5 Under-estimated SOH:")
print(df_merged.sort_values('soh_diff', ascending=False)[['name', 'store_name_clean', 'estimated_soh', 'quantity_held', 'soh_diff']].head(5))

# Also calculate what this means for the Annual Rent Waste
# Rent waste formula: quantity * base_footprint * stacking_factor * 50 * 12
# Let's read full stock analysis to get footprints
df_full = pd.read_csv('CSV/stock_analysis_full_results.csv')
df_full['name'] = df_full['name'].astype(str).str.strip().str.lower()

df_assets_full = pd.merge(df_assets_grouped, df_full[['name', 'store_name_clean', 'base_footprint', 'stacking_factor', 'status', 'annual_rent_cost']], on=['name', 'store_name_clean'], how='left')
df_assets_full['actual_area_m2'] = df_assets_full['quantity_held'] * df_assets_full['base_footprint'] * df_assets_full['stacking_factor']
df_assets_full['actual_annual_rent'] = df_assets_full['actual_area_m2'] * 50 * 12

print("\n--- RENT WASTE RECALCULATION WITH ACTUAL SOH ---")
dead_under = df_assets_full[df_assets_full['status'].isin(['Dead Stock', 'Underperforming'])]
print(f"Old Estimated Annual Rent Waste: {df_full[df_full['status'].isin(['Dead Stock', 'Underperforming'])]['annual_rent_cost'].sum():,.2f}")
print(f"New Actual Annual Rent Waste: {dead_under['actual_annual_rent'].sum():,.2f}")

print("\nHub Breakdown (Actual Rent Waste):")
print(dead_under.groupby('store_name_clean')['actual_annual_rent'].sum().apply(lambda x: f"R{x:,.2f}"))

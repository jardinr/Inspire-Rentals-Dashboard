import os, sys

# Add current dir to path to import config or other stuff if needed
sys.path.append(r'c:\Users\Jardin\OneDrive\Documents\Market\Copy\SMAIDM\SMAIDM\UAE\Beluga Events Platform\Inspire Rentals Stock Opt')

import embed_data
print(f"Total liq_rows: {len(embed_data.liq_rows)}")
print(f"Total liq_rows_ct: {len(embed_data.liq_rows_ct)}")
print(f"Total liq_rows_jhb: {len(embed_data.liq_rows_jhb)}")

if len(embed_data.liq_rows) > 0:
    print(f"Sample row keys: {list(embed_data.liq_rows[0].keys())}")
    print(f"Sample store value: '{embed_data.liq_rows[0].get('store_name_clean')}'")

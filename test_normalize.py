import pandas as pd

def normalize_account(val):
    if pd.isna(val) or val == '' or val is None:
        return ''
    # Convert to string and clean
    val_str = str(val).strip().replace(' ', '').replace('-', '').replace('.0', '')
    # Try to convert to int and back to string to remove leading zeros
    try:
        return str(int(val_str))
    except:
        return val_str

# Test
zip_account = '110002434386'
layerwise_account = '0000110002434386'

print(f"ZIP account: '{zip_account}' -> '{normalize_account(zip_account)}'")
print(f"Layerwise account: '{layerwise_account}' -> '{normalize_account(layerwise_account)}'")
print(f"Match: {normalize_account(zip_account) == normalize_account(layerwise_account)}")

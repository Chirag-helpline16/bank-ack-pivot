import pandas as pd
import zipfile
import io
from pathlib import Path

import pytest

layerwise_file = Path('layerwise_report17_02_2026 08_40_44.xlsx')
pending_zip_file = Path('Pending_transactions_17022026.zip')

if not layerwise_file.exists() or not pending_zip_file.exists():
    pytest.skip(
        'Local report fixtures are not available; skipping diagnostic matching script.',
        allow_module_level=True,
    )

# Load layerwise file
layerwise_df = pd.read_excel(layerwise_file)
print("Layerwise columns:", layerwise_df.columns.tolist())
print("\nLayerwise shape:", layerwise_df.shape)

# Load one file from ZIP
with zipfile.ZipFile(pending_zip_file, 'r') as zip_ref:
    files = [f for f in zip_ref.namelist() if f.endswith('.xlsx')]
    with zip_ref.open(files[0]) as excel_file:
        zip_df = pd.read_excel(io.BytesIO(excel_file.read()))

print("\nZIP file columns:", zip_df.columns.tolist())
print("ZIP file shape:", zip_df.shape)

# Normalize data like in the app
# ACK numbers
zip_df['Acknowledgement No.'] = zip_df['Acknowledgement No.'].fillna('').apply(lambda x: str(x).strip().upper() if x != '' else '')
layerwise_df['Acknowledgement No.'] = layerwise_df['Acknowledgement No.'].fillna('').apply(lambda x: str(x).strip().upper() if x != '' else '')

# Bank names
zip_df['Pending With Bank/FIs'] = zip_df['Pending With Bank/FIs'].fillna('').apply(lambda x: str(x).strip().upper() if x != '' else '')
layerwise_df['Bank/FIs'] = layerwise_df['Bank/FIs'].fillna('').apply(lambda x: str(x).strip().upper() if x != '' else '')

# Account numbers
zip_df['Account No'] = zip_df['Account No'].fillna('').apply(lambda x: str(x).strip().replace(' ', '').replace('-', '').upper() if x != '' else '')
layerwise_df['Account No.'] = layerwise_df['Account No.'].fillna('').apply(lambda x: str(x).strip().replace(' ', '').replace('-', '').upper() if x != '' else '')

# Test matching for first row
test_row = zip_df.iloc[0]
ack = test_row['Acknowledgement No.']
bank = test_row['Pending With Bank/FIs']
account = test_row['Account No']

print(f"\n=== Testing Match for First Row ===")
print(f"ACK: {ack}")
print(f"Bank: {bank}")
print(f"Account: {account}")

# Try matching
match = layerwise_df[
    (layerwise_df['Acknowledgement No.'] == ack) & 
    (layerwise_df['Bank/FIs'] == bank) &
    (layerwise_df['Account No.'] == account)
]

print(f"\nMatches found: {len(match)}")
if len(match) > 0:
    print("\nMatched rows:")
    print(match[['Acknowledgement No.', 'Bank/FIs', 'Account No.', 'Transaction Amount', 'Disputed Amount']])
else:
    print("\nNo match found. Let's check each condition:")
    
    # Check ACK only
    ack_match = layerwise_df[layerwise_df['Acknowledgement No.'] == ack]
    print(f"  ACK matches: {len(ack_match)}")
    if len(ack_match) > 0:
        print(f"    Sample banks in layerwise for this ACK: {ack_match['Bank/FIs'].unique()[:3]}")
        print(f"    Sample accounts in layerwise for this ACK: {ack_match['Account No.'].unique()[:3]}")
    
    # Check ACK + Bank
    ack_bank_match = layerwise_df[
        (layerwise_df['Acknowledgement No.'] == ack) & 
        (layerwise_df['Bank/FIs'] == bank)
    ]
    print(f"  ACK + Bank matches: {len(ack_bank_match)}")
    if len(ack_bank_match) > 0:
        print(f"    Accounts in layerwise for this ACK+Bank: {ack_bank_match['Account No.'].unique()}")

print("\n=== Sample Data Comparison ===")
print("\nFirst 3 ACKs in ZIP file:")
print(zip_df[['Acknowledgement No.', 'Pending With Bank/FIs', 'Account No']].head(3))

print("\nFirst 3 ACKs in Layerwise file:")
print(layerwise_df[['Acknowledgement No.', 'Bank/FIs', 'Account No.']].head(3))

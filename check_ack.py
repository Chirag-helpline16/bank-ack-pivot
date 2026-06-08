import pandas as pd

# Load layerwise file
layerwise_df = pd.read_excel('layerwise_report17_02_2026 08_40_44.xlsx')

# Check for ACK 31102260036668
test_ack = '31102260036668'

print(f"Looking for ACK: {test_ack}")
print(f"\nTotal rows in layerwise: {len(layerwise_df)}")

# Normalize ACK
layerwise_df['Acknowledgement No.'] = layerwise_df['Acknowledgement No.'].fillna('').apply(lambda x: str(x).strip().upper() if x != '' else '')

# Find matches
matches = layerwise_df[layerwise_df['Acknowledgement No.'] == test_ack.upper()]

print(f"\nMatches found: {len(matches)}")

if len(matches) > 0:
    print("\nMatched rows:")
    print(matches[['Acknowledgement No.', 'Account No.', 'Transaction Amount', 'Disputed Amount', 'Bank/FIs']])
else:
    print("\nNo matches found!")
    print("\nSample ACKs in layerwise file:")
    print(layerwise_df['Acknowledgement No.'].unique()[:10])

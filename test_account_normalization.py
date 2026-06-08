"""
Test script to demonstrate account number normalization and matching
"""
import pandas as pd

def normalize_account(val):
    """Normalize account number: remove spaces, hyphens, .0 suffix"""
    if pd.isna(val) or val == '' or val is None:
        return ''
    # Convert to string and clean, keep all digits
    val_str = str(val).strip().replace(' ', '').replace('-', '').replace('.0', '').upper()
    return val_str

def check_end_matching(account1, account2):
    """Test if two account numbers match using end-matching logic"""
    # Normalize both
    acc1 = normalize_account(account1)
    acc2 = normalize_account(account2)
    
    if acc1 == '' or acc2 == '':
        return False, "One or both accounts are empty"
    
    # Get shorter length
    min_len = min(len(acc1), len(acc2))
    
    # Compare last N digits
    match = acc1[-min_len:] == acc2[-min_len:]
    
    return match, f"Comparing last {min_len} digits: '{acc1[-min_len:]}' vs '{acc2[-min_len:]}'"

# ============================================
# TEST 1: Normalization
# ============================================
print("=" * 70)
print("TEST 1: ACCOUNT NUMBER NORMALIZATION")
print("=" * 70)

test_cases = [
    ('110002434386', 'Standard format'),
    ('0000110002434386', 'With leading zeros'),
    (110002434386.0, 'Float number'),
    ('1234-5678-9012', 'With hyphens'),
    ('1234 5678 9012', 'With spaces'),
    ('  12345678  ', 'With extra spaces'),
    (None, 'None value'),
    ('', 'Empty string'),
]

print(f"\n{'Input':<25} {'Normalized':<20} {'Description'}")
print("-" * 70)
for val, desc in test_cases:
    normalized = normalize_account(val)
    print(f"{str(val):<25} '{normalized}'  {desc}")

# ============================================
# TEST 2: End-Matching Logic
# ============================================
print("\n" + "=" * 70)
print("TEST 2: END-MATCHING LOGIC")
print("=" * 70)

matching_tests = [
    ('110002434386', '0000110002434386', 'Different lengths - leading zeros'),
    ('123456789012', '123456789012', 'Same length - exact match'),
    ('110002434386', '220003545497', 'Same length - different numbers'),
    ('1234-5678', '00001234-5678', 'With hyphens and leading zeros'),
    ('9876543210', '0009876543210', 'Leading zeros test'),
    ('12345', '99912345', 'Shorter vs longer - matching end'),
    ('12345', '99954321', 'Shorter vs longer - non-matching end'),
]

print(f"\n{'Account 1':<20} {'Account 2':<20} {'Match?':<8} {'Details'}")
print("-" * 100)
for acc1, acc2, desc in matching_tests:
    match, details = check_end_matching(acc1, acc2)
    match_str = "✅ YES" if match else "❌ NO"
    print(f"{acc1:<20} {acc2:<20} {match_str:<8} {details}")
    print(f"  → {desc}")
    print()

# ============================================
# TEST 3: Real-world Example
# ============================================
print("=" * 70)
print("TEST 3: REAL-WORLD EXAMPLE")
print("=" * 70)

print("\nScenario: Matching transaction with layerwise data")
print("-" * 70)

# Simulated data
main_account = '110002434386'
layerwise_accounts = [
    ('0000110002434386', 50000.00, 'Same account with leading zeros'),
    ('220003545497', 30000.00, 'Different account'),
    ('110002434386', 50000.00, 'Exact match'),
]

print(f"\nTransaction Account: {main_account}")
print(f"Normalized: '{normalize_account(main_account)}'")
print("\nSearching in Layerwise data:")
print(f"{'Layerwise Account':<25} {'Amount':<12} {'Match?':<8} {'Description'}")
print("-" * 70)

for lw_acc, amount, desc in layerwise_accounts:
    match, details = check_end_matching(main_account, lw_acc)
    match_str = "✅ MATCH" if match else "❌ NO"
    print(f"{lw_acc:<25} ₹{amount:>10,.2f} {match_str:<8} {desc}")
    if match:
        print(f"  → Would use disputed amount: ₹{amount:,.2f}")

# ============================================
# TEST 4: Edge Cases
# ============================================
print("\n" + "=" * 70)
print("TEST 4: EDGE CASES")
print("=" * 70)

edge_cases = [
    ('0000000000', '0', 'All zeros vs single zero'),
    ('123', '000000000123', 'Very short vs very long'),
    ('ABC123', 'XYZ123', 'Alphanumeric - matching end'),
    ('123.0', '123', 'Float format vs string'),
]

print(f"\n{'Account 1':<20} {'Account 2':<20} {'Match?':<8} {'Details'}")
print("-" * 100)
for acc1, acc2, desc in edge_cases:
    match, details = check_end_matching(acc1, acc2)
    match_str = "✅ YES" if match else "❌ NO"
    print(f"{acc1:<20} {acc2:<20} {match_str:<8} {details}")
    print(f"  → {desc}")
    print()

print("=" * 70)
print("TESTS COMPLETED")
print("=" * 70)

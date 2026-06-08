def match_from_end(account1, account2):
    """Match account numbers by comparing from the end"""
    min_len = min(len(account1), len(account2))
    return account1[-min_len:] == account2[-min_len:]

# Test cases
test_cases = [
    ('110002434386', '0000110002434386'),  # Leading zeros
    ('12345', '12345'),  # Exact match
    ('12345', '0012345'),  # Leading zeros
    ('12345', '99912345'),  # Different prefix
]

print("Testing account matching from end:\n")
for acc1, acc2 in test_cases:
    result = match_from_end(acc1, acc2)
    min_len = min(len(acc1), len(acc2))
    print(f"'{acc1}' vs '{acc2}'")
    print(f"  Comparing last {min_len} digits: '{acc1[-min_len:]}' vs '{acc2[-min_len:]}'")
    print(f"  Match: {result}\n")

# Account Number Handling Documentation

## Overview
The system handles account numbers with smart normalization and matching logic to handle various formats and leading zeros.

---

## 1. Account Number Normalization

### Function: `normalize_account(val)`

```python
def normalize_account(val):
    if pd.isna(val) or val == '' or val is None:
        return ''
    # Convert to string and clean, keep all digits
    val_str = str(val).strip().replace(' ', '').replace('-', '').replace('.0', '').upper()
    return val_str
```

### What It Does:
1. **Handles empty/null values**: Returns empty string for NaN, None, or empty values
2. **Converts to string**: Ensures all account numbers are strings (handles numeric input)
3. **Removes spaces**: `'1234 5678'` → `'12345678'`
4. **Removes hyphens**: `'1234-5678'` → `'12345678'`
5. **Removes .0 suffix**: `'12345678.0'` → `'12345678'` (from float conversion)
6. **Converts to uppercase**: Ensures consistency
7. **Preserves all digits**: Including leading zeros

### Examples:
```
Input                    → Output
'110002434386'          → '110002434386'
'0000110002434386'      → '0000110002434386'
110002434386.0          → '110002434386'
'1234-5678-9012'        → '123456789012'
'1234 5678 9012'        → '123456789012'
```

---

## 2. Smart Account Matching (End-Matching)

### Strategy: Match from the END of account numbers

This handles cases where one file has leading zeros and another doesn't.

### Logic:
```python
# Get the shorter length
min_len = min(len(account), len(lw_account))

# Compare last N digits
if account[-min_len:] == lw_account[-min_len:]:
    # MATCH FOUND!
```

### How It Works:

**Example 1: Different lengths**
```
Main file:     '110002434386'        (12 digits)
Layerwise:     '0000110002434386'    (16 digits)

min_len = 12
Compare last 12 digits:
  '110002434386' == '110002434386'  ✅ MATCH!
```

**Example 2: Same length**
```
Main file:     '123456789012'        (12 digits)
Layerwise:     '123456789012'        (12 digits)

min_len = 12
Compare last 12 digits:
  '123456789012' == '123456789012'  ✅ MATCH!
```

**Example 3: No match**
```
Main file:     '110002434386'        (12 digits)
Layerwise:     '220003545497'        (12 digits)

min_len = 12
Compare last 12 digits:
  '110002434386' != '220003545497'  ❌ NO MATCH
```

---

## 3. Complete Matching Flow (Bank ACK Pivot)

### Step-by-step process:

1. **Normalize all account numbers** in both files
   - Main file (ZIP): `normalize_account()`
   - Layerwise file: `normalize_account()`

2. **For each transaction**, find disputed amount:
   - Match by **ACK number** first
   - Then match by **Account number** (end-matching)

3. **Account matching logic**:
   ```python
   # Find all layerwise entries with same ACK
   layerwise_candidates = layerwise_df[layerwise_df[layer_ack_col] == ack]
   
   # For each candidate, check account number
   for lw_row in layerwise_candidates:
       lw_account = lw_row[layer_account_col]
       min_len = min(len(account), len(lw_account))
       
       # Compare from end
       if account[-min_len:] == lw_account[-min_len:]:
           # MATCH FOUND!
   ```

4. **If multiple matches found**:
   - Find the disputed amount **closest** to the transaction amount
   - This handles cases where same ACK+Account has multiple entries

5. **If no match found**:
   - Use the **transaction amount itself** as disputed amount
   - Don't leave it blank

---

## 4. Why This Approach?

### Problem:
Different systems store account numbers differently:
- Some add leading zeros: `0000110002434386`
- Some don't: `110002434386`
- Some use separators: `1234-5678-9012`

### Solution:
1. **Normalization** removes formatting differences
2. **End-matching** handles leading zero differences
3. **Preserves all digits** ensures no data loss

### Benefits:
✅ Handles leading zeros automatically  
✅ Works with different account number formats  
✅ No manual intervention needed  
✅ Accurate matching even with format differences  

---

## 5. ACK List Pivot (Different Logic)

**Note:** ACK List Pivot does NOT use account numbers for matching.

It matches by:
1. **ACK number** (from master list)
2. **Bank name** (from Status Wise file)

Account numbers are not involved in ACK List Pivot matching.

---

## 6. Testing Account Normalization

You can test with this Python code:

```python
import pandas as pd

def normalize_account(val):
    if pd.isna(val) or val == '' or val is None:
        return ''
    val_str = str(val).strip().replace(' ', '').replace('-', '').replace('.0', '').upper()
    return val_str

# Test cases
test_accounts = [
    '110002434386',
    '0000110002434386',
    110002434386.0,
    '1234-5678-9012',
    '1234 5678 9012',
    None,
    ''
]

for acc in test_accounts:
    normalized = normalize_account(acc)
    print(f"{str(acc):25} → '{normalized}'")
```

---

## 7. Current Implementation

### Files with account normalization:
- ✅ `BANK_ACK_PIVOT.PY` (lines 510-518)
- ✅ `FILTERED_BANK_ACK_PIVOT.PY` (lines 535-543)
- ✅ `FILTERED_BANK_ACK_PIVOT_TEMP.PY` (lines 490-498)

### Files with end-matching logic:
- ✅ `BANK_ACK_PIVOT.PY` (lines 583-598)

### Files WITHOUT account matching:
- ❌ `ACK_LIST_PIVOT.PY` (uses ACK + Bank name only)

---

## Summary

**Account Number Handling:**
1. Normalize: Remove spaces, hyphens, .0 suffix
2. Match: Compare from the END (handles leading zeros)
3. Fallback: Use transaction amount if no match

**This ensures accurate matching regardless of account number format differences between files.**

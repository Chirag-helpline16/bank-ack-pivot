# Disputed Amount Matching Logic - Detailed Explanation

## Overview
The disputed amount matching is designed to find the correct disputed amount from the Layerwise file for each transaction in the main data (ZIP file or ACK list).

---

## Bank ACK Pivot - Disputed Amount Logic

### Data Sources:
1. **Main Data (ZIP file)**: Contains transactions with ACK, Bank Name, Account Number, Transaction Amount
2. **Layerwise File**: Contains ACK, Account Number, Disputed Amount

### Matching Strategy:

#### Step 1: Match by ACK + Account Number (2 parameters)
```python
layerwise_match = layerwise_df[
    (layerwise_df[layer_ack_col] == ack) & 
    (layerwise_df[layer_account_col] == account)
]
```

This finds all entries in the Layerwise file where:
- ACK Number matches
- Account Number matches

#### Step 2: Handle Different Scenarios

**Scenario A: No Match Found**
```
Main Data: ACK 311001, Account 123456789, Amount ₹50,000
Layerwise: No matching entry
Result: Disputed Amount = (blank)
```

**Scenario B: Exactly One Match**
```
Main Data: ACK 311001, Account 123456789, Amount ₹50,000
Layerwise: ACK 311001, Account 123456789, Disputed ₹45,000
Result: Disputed Amount = ₹45,000
```

**Scenario C: Multiple Matches (SMART MATCHING)**
```
Main Data: ACK 311001, Account 123456789, Amount ₹50,000

Layerwise has multiple entries:
- ACK 311001, Account 123456789, Disputed ₹30,000
- ACK 311001, Account 123456789, Disputed ₹48,000
- ACK 311001, Account 123456789, Disputed ₹75,000

Logic: Find the CLOSEST disputed amount to the transaction amount
- |₹50,000 - ₹30,000| = ₹20,000
- |₹50,000 - ₹48,000| = ₹2,000  ← CLOSEST
- |₹50,000 - ₹75,000| = ₹25,000

Result: Disputed Amount = ₹48,000
```

### Why This Logic?

**Problem**: Sometimes the same ACK + Account combination appears multiple times in the Layerwise file with different disputed amounts.

**Solution**: Use "closest match" logic - the disputed amount that's numerically closest to the transaction amount is most likely the correct one.

**Example Real-World Scenario**:
- A victim made 3 transactions to the same fraudulent account
- Transaction 1: ₹10,000 → Disputed ₹9,500
- Transaction 2: ₹50,000 → Disputed ₹48,000
- Transaction 3: ₹100,000 → Disputed ₹95,000

When processing Transaction 2 (₹50,000), the system will pick ₹48,000 because it's the closest match.

---

## ACK List Pivot - Disputed Amount Logic

### Data Sources:
1. **ACK List**: Contains only ACK numbers
2. **Status Wise File**: Contains ACK, Bank Name, Pending Amount
3. **Layerwise File**: Contains ACK, Bank Name, Disputed Amount

### Matching Strategy:

#### Step 1: Match by ACK + Bank Name (2 parameters)
```python
layerwise_match = layerwise_df[
    (layerwise_df[layer_ack_col] == ack) & 
    (layerwise_df[layer_bank_col] == bank_name)
]
```

This finds all entries in the Layerwise file where:
- ACK Number matches
- Bank Name matches

#### Step 2: Handle Different Scenarios

**Scenario A: No Match Found**
```
Status: ACK 311001, Bank HDFC, Amount ₹50,000
Layerwise: No matching entry
Result: Disputed Amount = (blank), Display Amount = ₹50,000 (pending amount)
```

**Scenario B: Exactly One Match**
```
Status: ACK 311001, Bank HDFC, Amount ₹50,000
Layerwise: ACK 311001, Bank HDFC, Disputed ₹45,000
Result: Disputed Amount = ₹45,000
```

**Scenario C: Multiple Matches (SMART MATCHING)**
```
Status: ACK 311001, Bank HDFC, Amount ₹50,000

Layerwise has multiple entries:
- ACK 311001, Bank HDFC, Disputed ₹30,000
- ACK 311001, Bank HDFC, Disputed ₹48,000
- ACK 311001, Bank HDFC, Disputed ₹75,000

Logic: Find the CLOSEST disputed amount to the pending amount
Result: Disputed Amount = ₹48,000 (closest to ₹50,000)
```

---

## Key Differences Between Two Pages

| Aspect | Bank ACK Pivot | ACK List Pivot |
|--------|---------------|----------------|
| **Master Data** | ZIP file (transactions) | ACK List |
| **Matching Parameters** | ACK + Account Number | ACK + Bank Name |
| **Pending Amount Source** | Transaction Amount from ZIP | Amount from Status Wise file |
| **Disputed Amount Source** | Layerwise file | Layerwise file |
| **Fallback Display** | If no disputed amount, show blank | If no disputed amount, show pending amount |

---

## Grouping and Aggregation

After matching, transactions are grouped by Bank + ACK:

### Example:
```
Individual Transactions:
- ACK 311001, HDFC, Transaction ₹10,000, Disputed ₹9,500
- ACK 311001, HDFC, Transaction ₹20,000, Disputed ₹19,000
- ACK 311001, HDFC, Transaction ₹30,000, Disputed ₹28,500

After Grouping:
- ACK 311001, HDFC
  - Total Pending Amount: ₹60,000 (sum of all transactions)
  - Total Disputed Amount: ₹57,000 (sum of all disputed amounts)
```

---

## Data Normalization (Critical for Matching)

Before any matching, all data is normalized:

### 1. ACK Numbers
```python
# Convert to string, uppercase, trim whitespace
"311001" → "311001"
" 311001 " → "311001"
"311001.0" → "311001"
```

### 2. Account Numbers
```python
# Remove spaces, hyphens, convert to uppercase
"1234-5678-9012" → "123456789012"
"1234 5678 9012" → "123456789012"
```

### 3. Bank Names
```python
# Uppercase, trim whitespace
"HDFC Bank" → "HDFC BANK"
" icici bank " → "ICICI BANK"
```

### 4. Amounts
```python
# Remove currency symbols, commas, convert to float
"₹50,000.00" → 50000.00
"50000" → 50000.00
"50,000" → 50000.00
```

This ensures matching works correctly regardless of how the data is formatted in the source files.

---

## Why Two Matching Parameters?

### Bank ACK Pivot: ACK + Account Number
- **Reason**: Same ACK can have multiple accounts
- **Accuracy**: 100% - uniquely identifies a specific transaction
- **Example**: ACK 311001 might have transactions to 5 different accounts

### ACK List Pivot: ACK + Bank Name
- **Reason**: Same ACK can have transactions with multiple banks
- **Accuracy**: High - identifies bank-specific disputed amounts
- **Example**: ACK 311001 might have transactions with HDFC, ICICI, and Paytm

---

## Edge Cases Handled

### 1. Zero or Empty Disputed Amounts
```python
if disputed_val > 0:
    use disputed_val
else:
    use empty string (or pending amount in ACK List Pivot)
```

### 2. Multiple Valid Matches
- Uses "closest match" algorithm
- Calculates absolute difference: |pending_amount - disputed_amount|
- Selects the disputed amount with minimum difference

### 3. Data Type Mismatches
- All amounts converted to float with 2 decimal precision
- All text fields converted to uppercase strings
- Handles NaN, None, empty strings gracefully

### 4. Missing Data
- If no match found → Disputed Amount = blank
- If no complaint date → Pending Time = "Reassign case"
- If amount is 0 → Treated as blank

---

## Visual Flow Diagram

```
┌─────────────────┐
│   Main Data     │
│ (ZIP/ACK List)  │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────┐
│  For each transaction:      │
│  - ACK Number               │
│  - Account/Bank             │
│  - Transaction Amount       │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│  Search in Layerwise File:  │
│  Match by ACK + Account/Bank│
└────────┬────────────────────┘
         │
         ├─── No Match ──────────► Disputed Amount = (blank)
         │
         ├─── 1 Match ───────────► Use that disputed amount
         │
         └─── Multiple Matches ──► Find CLOSEST to transaction amount
                                    │
                                    ▼
                              ┌──────────────────┐
                              │ Calculate:       │
                              │ |Txn - Disputed| │
                              │ Pick minimum     │
                              └──────────────────┘
```

---

## Summary

The disputed amount logic is designed to:
1. **Accurately match** transactions with their disputed amounts using 2 parameters
2. **Handle multiple matches** intelligently using "closest match" algorithm
3. **Normalize data** to ensure matching works regardless of formatting
4. **Aggregate amounts** when grouping by ACK
5. **Handle edge cases** gracefully (missing data, zero amounts, etc.)

This ensures maximum accuracy for critical police data while being flexible enough to handle real-world data inconsistencies.

# Output Examples - Cyber Crime Data Pivot Tool

## Bank ACK Pivot Report - Output Examples

### Example 1: Grouped Format (Default View)

```
| bank/ (wallet /pg/pa)/ merchant / insurance | ACK & Pending Time | Total Disputed Amount |
|---------------------------------------------|-------------------|----------------------|
| HDFC BANK                                   | 311001 - Live - **₹50,000.00**                | ₹2,50,000.00 |
|                                             | 311002 - Live case pending since 44 min       |              |
|                                             | 311003 - Pending since 2 hr 30 min - **₹75,000.00** |       |
|                                             | 311004 - **Reassign case** - **₹1,25,000.00** |              |
| ICICI BANK                                  | 311005 - Live - ₹30,000.00                    | ₹1,80,000.00 |
|                                             | 311006 - Pending since 3 days 5 hr 20 min - **₹1,50,000.00** | |
| PAYTM                                       | 311007 - Live case pending since 1 hr 15 min - ₹25,000.00 | ₹25,000.00 |
```

**Formatting Rules:**
- **Bold amount only** = Disputed Amount > ₹50,000 (e.g., 311001, 311003, 311004, 311006)
- **Bold "Reassign case" only** = No complaint date found (e.g., 311004)
- Normal text = Amount ≤ ₹50,000 (e.g., 311002, 311005, 311007)

### Example 2: Detailed Format (Expandable View)

```
Bank: HDFC BANK
Summary: 4 ACKs | Pending: ₹3,50,000 | Disputed: ₹2,50,000 | Matched: 3/4

| ACK    | Total Pending Amount | Total Disputed Amount | Pending Time                          |
|--------|---------------------|----------------------|---------------------------------------|
| 311001 | ₹50,000.00          | ₹50,000.00           | Live - ₹50,000.00                     |
| 311002 | ₹75,000.00          |                      | Live case pending since 44 min        |
| 311003 | ₹1,00,000.00        | ₹75,000.00           | Pending since 2 hr 30 min             |
| 311004 | ₹1,25,000.00        | ₹1,25,000.00         | Reassign case                         |
```

---

## ACK List Pivot Report - Output Examples

### Example 1: Main Output Table

```
| Bank Name  | ACK    | Pending Amount | Disputed Amount | Pending Time                          |
|-----------|--------|----------------|-----------------|---------------------------------------|
| HDFC BANK | 311001 | ₹50,000.00     | ₹50,000.00      | Live - ₹50,000.00                     |
| HDFC BANK | 311002 | ₹75,000.00     |                 | Live case pending since 44 min        |
| HDFC BANK | 311003 | ₹1,00,000.00   | ₹75,000.00      | Pending since 2 hr 30 min             |
| HDFC BANK | 311004 | ₹1,25,000.00   | ₹1,25,000.00    | Reassign case                         |
| ICICI BANK| 311005 | ₹30,000.00     | ₹30,000.00      | Live - ₹30,000.00                     |
| ICICI BANK| 311006 | ₹1,50,000.00   | ₹1,50,000.00    | Pending since 3 days 5 hr 20 min      |
| PAYTM     | 311007 | ₹25,000.00     | ₹25,000.00      | Live case pending since 1 hr 15 min   |
```

### Example 2: Grouped Format (Bank-wise)

```
| bank/ (wallet /pg/pa)/ merchant / insurance | ACK & Pending Time | Total Disputed Amount |
|---------------------------------------------|-------------------|----------------------|
| HDFC BANK                                   | 311004 - **Reassign case** - **₹1,25,000.00** | ₹2,50,000.00 |
|                                             | 311003 - Pending since 2 hr 30 min - **₹75,000.00** |       |
|                                             | 311001 - Live - **₹50,000.00**                |              |
|                                             | 311002 - Live case pending since 44 min - ₹0.00 |           |
| ICICI BANK                                  | 311006 - Pending since 3 days 5 hr 20 min - **₹1,50,000.00** | ₹1,80,000.00 |
|                                             | 311005 - Live - ₹30,000.00                    |              |
| PAYTM                                       | 311007 - Live case pending since 1 hr 15 min - ₹25,000.00 | ₹25,000.00 |
```

**Formatting Rules:**
- **Bold amount only** = Disputed Amount > ₹50,000
- **Bold "Reassign case" only** = No complaint date found
- Normal text = Amount ≤ ₹50,000

---

## Pending Time Format Examples

### Based on Time Elapsed:

1. **≤ 15 minutes (with disputed amount)**
   - Output: `Live - ₹50,000.00`

2. **≤ 15 minutes (without disputed amount)**
   - Output: `Live - 12 min`

3. **Same day - Minutes only**
   - Input: 44 minutes ago
   - Output: `Live case pending since 44 min`

4. **Same day - Hours and minutes**
   - Input: 2 hours 30 minutes ago
   - Output: `Live case pending since 2 hr 30 min`

5. **Different day - Days, hours, minutes**
   - Input: 3 days 5 hours 20 minutes ago
   - Output: `Pending since 3 days 5 hr 20 min`

6. **No complaint date found**
   - Output: `Reassign case`

---

## Filter Examples

### Example 1: Amount Filter Applied

**Input:**
- Minimum Amount: ₹50,000

**Before Filter:** 100 rows
**After Filter:** 45 rows (removed 55 rows)

**Result:** Only shows entries where Transaction Amount ≥ ₹50,000

```
| Bank Name  | ACK    | Pending Amount | Disputed Amount | Pending Time                     |
|-----------|--------|----------------|-----------------|----------------------------------|
| HDFC BANK | 311001 | ₹50,000.00     | ₹50,000.00      | Live - ₹50,000.00                |
| HDFC BANK | 311002 | ₹75,000.00     |                 | Live case pending since 44 min   |
| HDFC BANK | 311003 | ₹1,00,000.00   | ₹75,000.00      | Pending since 2 hr 30 min        |
| HDFC BANK | 311004 | ₹1,25,000.00   | ₹1,25,000.00    | Reassign case                    |
```

### Example 2: Date Filter Applied (Bank ACK Pivot)

**Input:**
- From Date: 01/02/2026
- To Date: 04/02/2026

**Before Date Filter:** 500 rows
**After Date Range Filter:** 150 rows
**After Date Matching Filter:** 120 rows (excluded 30 rows where Complaint Date ≠ Transaction Date)

**Result:** Only shows entries where:
1. Complaint Date is between 01/02/2026 and 04/02/2026
2. Complaint Date matches Transaction Date

### Example 3: Combined Filters

**Input:**
- Minimum Amount: ₹1,00,000
- Date Range: 01/02/2026 to 04/02/2026

**Processing:**
1. Date filter: 500 → 150 rows
2. Date matching: 150 → 120 rows
3. Amount filter: 120 → 35 rows

**Result:** Only shows entries with amount ≥ ₹1,00,000 within the date range where dates match

---

## ACK Number Filtering

### Automatic Filtering Rule:
- **Only ACK numbers starting with "311" are processed**
- All other ACK numbers are automatically ignored

**Example:**

**Input ACKs:**
- 311001 ✅ (Included)
- 311002 ✅ (Included)
- 211003 ❌ (Ignored - doesn't start with 311)
- 411004 ❌ (Ignored - doesn't start with 311)
- 311005 ✅ (Included)

**Output:** Only 311001, 311002, and 311005 appear in the report

---

## Statistics Display

### Bank ACK Pivot Report Stats:

```
Total Banks: 15
Total ACKs: 234
Total Pending Amount: ₹45,67,890
Disputed Matched: 189/234
Complaint Matched: 220/234
```

### ACK List Pivot Report Stats:

```
Total Banks: 12
Total ACKs: 156
Total Pending Amount: ₹32,45,670
Total Disputed Amount: ₹28,90,450
```

---

## Download File Examples

### File 1: bank_ack_pivot_grouped_20260217_143022.xlsx
- Contains grouped format (Bank-wise with all ACKs listed)
- Text wrapping enabled for ACK & Pending Time column
- Formatted amounts with ₹ symbol

### File 2: bank_ack_pivot_detailed_20260217_143022.xlsx
- Contains detailed format (One row per ACK)
- Separate columns for each field
- Easy to sort and filter in Excel

### File 3: ack_list_pivot_grouped_20260217_143022.csv
- CSV format for easy import
- Comma-separated values
- Compatible with all spreadsheet applications

---

## Special Cases

### Case 1: Multiple Transactions for Same ACK
**Input:**
- ACK 311001 has 3 transactions: ₹10,000, ₹20,000, ₹30,000

**Output:**
- Total Pending Amount: ₹60,000 (sum of all)
- Shows as single row with combined amount
- **Bold amount** applied if total > ₹50,000
- Example: `311001 - Live - **₹60,000.00**`

### Case 2: No Disputed Amount Match
**Input:**
- ACK 311002 exists in ZIP file
- No matching entry in Layerwise file

**Output:**
- Disputed Amount column: (blank)
- Pending Amount: Shows actual amount
- Normal formatting (not bold) if ≤ ₹50,000

### Case 3: No Complaint Date Match
**Input:**
- ACK 311003 exists in ZIP file
- No matching entry in Status Wise file

**Output:**
- Pending Time: `**Reassign case**` (only this text is bold)
- Other fields: Show actual data
- If amount > ₹50,000: Amount is also bold
- Example: `311003 - **Reassign case** - **₹75,000.00**`

### Case 4: High Amount with Reassign Case
**Input:**
- ACK 311004 with disputed amount ₹1,25,000
- No complaint date found

**Output:**
- Shows: `311004 - **Reassign case** - **₹1,25,000.00**`
- Both "Reassign case" and amount are bold
- ACK number and separators remain normal text

---

## Formatting Rules Summary

### Bold Formatting Applied When:
1. **Disputed Amount > ₹50,000**: Only the amount is bold
   - Example: `311001 - Live - **₹75,000.00**`

2. **"Reassign case" text**: Only this text is bold
   - Example: `311002 - **Reassign case** - ₹30,000.00`

3. **Both conditions**: Both "Reassign case" and amount are bold
   - Example: `311003 - **Reassign case** - **₹1,25,000.00**`

### Normal Formatting When:
- Disputed Amount ≤ ₹50,000
- Has valid complaint date
- Example: `311004 - Live case pending since 44 min - ₹25,000.00`

### In Excel Downloads:
- Bold formatting is preserved for amounts > ₹50,000
- "Reassign case" text is bold
- Text wrapping enabled for multi-line cells
- Easy to identify high-value cases and reassign cases at a glance

---

## Color Coding (in Streamlit UI)

- ✅ Green: Success messages
- ⚠️ Yellow: Warnings and info
- ❌ Red: Errors
- 📊 Blue: Statistics and metrics
- 💰 Gold: Amount-related info
- 📅 Purple: Date-related info

---

## Notes:

1. All amounts are formatted with Indian numbering system (₹1,23,456.78)
2. Dates are parsed flexibly (DD-MM-YYYY, DD/MM/YYYY, etc.)
3. Time calculations are real-time (updates based on current time)
4. ACK numbers are case-insensitive and whitespace-trimmed
5. Bank names are normalized (uppercase, trimmed)
6. Zero amounts are treated as blank in disputed amount column

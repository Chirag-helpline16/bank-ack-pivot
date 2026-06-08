# Bank ACK Pivot

Streamlit tools for preparing bank acknowledgement, acknowledgement-list, and pending-status pivot reports from cyber crime transaction data.

## Features

- Bank ACK pivot workflow
- ACK list pivot workflow
- Pending status pivot workflow
- Column mapping presets stored under `cyber multiple accoun with DA and ACK/.kiro`
- Excel export support through `openpyxl`

## Setup

Install Python 3.8 or newer, then install dependencies:

```bash
pip install -r requirements.txt
```

## Run

Start the Streamlit app with:

```bash
streamlit run app.py
```

On Windows, you can also run:

```bat
run.bat
```

## Data Files

Generated reports and local input files such as CSV, XLSX, ZIP, and log files are ignored by Git because they may contain sensitive transaction data. Keep those files locally and upload only sanitized examples when needed.

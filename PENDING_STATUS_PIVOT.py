import streamlit as st
import pandas as pd
import io
from datetime import datetime
import zipfile
import os
import json


def load_pending_column_mappings():
    """Load column mappings from persistent JSON file"""
    mapping_file = "cyber multiple accoun with DA and ACK/.kiro/pending_pivot_mappings.json"
    default_mappings = {
        'main_ack': '-- Select --',
        'main_bank': '-- Select --',
        'main_date': '-- Select --',
        'main_txn_date': '-- Select --',
        'status_ack': '-- Select --',
        'status_bank': '-- Select --',
        'status_complaint': '-- Select --'
    }
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(mapping_file), exist_ok=True)
    
    if os.path.exists(mapping_file):
        try:
            with open(mapping_file, 'r') as f:
                return {**default_mappings, **json.load(f)}
        except:
            pass
    
    return default_mappings


def save_pending_column_mappings(mappings):
    """Save column mappings to persistent JSON file"""
    mapping_file = "cyber multiple accoun with DA and ACK/.kiro/pending_pivot_mappings.json"
    
    try:
        os.makedirs(os.path.dirname(mapping_file), exist_ok=True)
        with open(mapping_file, 'w') as f:
            json.dump(mappings, f, indent=2)
        return True
    except Exception as e:
        st.error(f"Could not save mappings: {e}")
        return False


def parse_complaint_date_series(values):
    """Parse uploaded report dates using day-first formats."""
    try:
        return pd.to_datetime(values, format='mixed', dayfirst=True, errors='coerce')
    except (TypeError, ValueError):
        return pd.to_datetime(values, dayfirst=True, errors='coerce')


def normalize_ack_value(val):
    """Normalize ACK values consistently across Excel/CSV imports."""
    if pd.isna(val) or val == '' or val is None:
        return ''
    ack_str = str(val).strip().upper()
    if ack_str.endswith('.0'):
        ack_str = ack_str[:-2]
    return ack_str


def normalize_bank_value(val):
    """Normalize bank names consistently for ACK + bank matching."""
    if pd.isna(val) or val == '' or val is None:
        return ''
    return str(val).strip().upper()


def build_not_found_acks_excel(not_found_acks):
    """Return an Excel file containing ACKs requested by the user but not found."""
    output = io.BytesIO()
    not_found_df = pd.DataFrame({
        'ACK Number': not_found_acks,
        'Status': ['Not Found'] * len(not_found_acks),
    })

    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        not_found_df.to_excel(writer, sheet_name='Not Found ACKs', index=False)
        worksheet = writer.sheets['Not Found ACKs']
        worksheet.column_dimensions['A'].width = 24
        worksheet.column_dimensions['B'].width = 16

        from openpyxl.styles import Font
        for header_cell in worksheet[1]:
            header_cell.font = Font(bold=True)

    output.seek(0)
    return output


def preferred_option_index(options, saved_value, preferred_names):
    """Return a safe selectbox index using saved mappings first, then known column names."""
    if saved_value in options:
        return options.index(saved_value)

    normalized_options = {str(option).strip().lower(): idx for idx, option in enumerate(options)}
    for name in preferred_names:
        idx = normalized_options.get(str(name).strip().lower())
        if idx is not None:
            return idx

    return 0


def format_pending_time_from_datetime(complaint_dt, current_time=None):
    """Format pending time from the exact timestamp available in Status Wise."""
    if complaint_dt is None or pd.isna(complaint_dt):
        return 'Pending'

    current_time = current_time or datetime.now()
    complaint_dt = pd.to_datetime(complaint_dt, errors='coerce')
    if pd.isna(complaint_dt):
        return 'Pending'

    time_diff = current_time - complaint_dt.to_pydatetime()
    if time_diff.total_seconds() < 0:
        return 'Pending'

    total_seconds = int(time_diff.total_seconds())
    days = total_seconds // 86400
    hours = (total_seconds % 86400) // 3600
    minutes = (total_seconds % 3600) // 60

    if total_seconds <= 900:
        return 'Live'

    if complaint_dt.date() == current_time.date():
        if hours > 0:
            return f"Live case pending since {hours} hr {minutes:02d} min"
        return f"Live case pending since {minutes} min"

    if days > 0:
        return f"Pending since {days} day{'s' if days > 1 else ''} {hours} hr {minutes:02d} min"
    if hours > 0:
        return f"Pending since {hours} hr {minutes:02d} min"
    return f"Pending since {minutes} min"


def build_pending_status_report(
    main_df,
    status_df,
    *,
    main_ack_col,
    main_bank_col,
    main_date_col,
    main_txn_date_col,
    status_ack_col,
    status_bank_col,
    status_complaint_col,
    from_date=None,
    to_date=None,
    ack_filter_list=None,
    current_time=None,
):
    """Build Pending Status outputs.

    Hard rule: ZIP Complaint Date and ZIP Transaction Date must match by date.
    Status Wise is used only to provide the exact timestamp for "pending since",
    matched by ACK number and bank name only.
    ACKs absent from Status Wise remain in output as "Pending".
    """
    filtered_main_df = main_df.copy()
    status_work_df = status_df.copy()
    current_time = current_time or datetime.now()

    status_date_col = "__pending_status_dt"
    zip_complaint_date_col = "__pending_zip_complaint_dt"
    zip_transaction_date_col = "__pending_zip_transaction_dt"

    filtered_main_df[main_ack_col] = filtered_main_df[main_ack_col].apply(normalize_ack_value)
    status_work_df[status_ack_col] = status_work_df[status_ack_col].apply(normalize_ack_value)
    filtered_main_df[main_bank_col] = filtered_main_df[main_bank_col].apply(normalize_bank_value)
    status_work_df[status_bank_col] = status_work_df[status_bank_col].apply(normalize_bank_value)

    main_uploaded_acks = set(filtered_main_df.loc[filtered_main_df[main_ack_col] != '', main_ack_col].astype(str))
    status_uploaded_acks = set(status_work_df.loc[status_work_df[status_ack_col] != '', status_ack_col].astype(str))
    uploaded_ack_set = main_uploaded_acks | status_uploaded_acks

    status_work_df[status_date_col] = parse_complaint_date_series(status_work_df[status_complaint_col])
    filtered_main_df[zip_complaint_date_col] = parse_complaint_date_series(filtered_main_df[main_date_col])
    filtered_main_df[zip_transaction_date_col] = parse_complaint_date_series(filtered_main_df[main_txn_date_col])

    stats = {
        'input_rows': len(filtered_main_df),
        'zip_date_matched_rows': 0,
        'zip_date_excluded_rows': 0,
        'ack_311_rows': 0,
        'date_range_rows': None,
        'ack_filter_before': None,
        'ack_filter_after': None,
        'ack_filter_requested': [],
        'ack_filter_found': [],
        'ack_filter_not_found': [],
        'ack_filter_output_found': [],
        'status_valid_ack_count': 0,
        'status_matched_ack_count': 0,
        'status_missing_ack_count': 0,
    }

    zip_date_match_mask = (
        filtered_main_df[zip_complaint_date_col].notna() &
        filtered_main_df[zip_transaction_date_col].notna() &
        (filtered_main_df[zip_complaint_date_col].dt.date == filtered_main_df[zip_transaction_date_col].dt.date)
    )
    filtered_main_df = filtered_main_df[zip_date_match_mask].copy()
    stats['zip_date_matched_rows'] = len(filtered_main_df)
    stats['zip_date_excluded_rows'] = stats['input_rows'] - len(filtered_main_df)

    filtered_main_df = filtered_main_df[
        filtered_main_df[main_ack_col].astype(str).str.startswith('311')
    ].copy()
    stats['ack_311_rows'] = len(filtered_main_df)

    if from_date is not None and to_date is not None and len(filtered_main_df) > 0:
        date_range_mask = (
            filtered_main_df[zip_complaint_date_col].dt.date >= from_date
        ) & (
            filtered_main_df[zip_complaint_date_col].dt.date <= to_date
        )
        filtered_main_df = filtered_main_df[date_range_mask].copy()
        stats['date_range_rows'] = len(filtered_main_df)

    status_valid_df = status_work_df[
        (status_work_df[status_ack_col] != '') &
        (status_work_df[status_bank_col] != '') &
        status_work_df[status_date_col].notna()
    ].copy()
    status_valid_df = status_valid_df.sort_values(status_date_col)
    status_first_df = status_valid_df.drop_duplicates(subset=[status_ack_col, status_bank_col], keep='first').copy()
    status_first_df['__pending_status_lookup_key'] = list(zip(status_first_df[status_ack_col], status_first_df[status_bank_col]))
    status_datetime_lookup = dict(zip(status_first_df['__pending_status_lookup_key'], status_first_df[status_date_col]))
    status_display_lookup = dict(zip(status_first_df['__pending_status_lookup_key'], status_first_df[status_complaint_col]))
    stats['status_valid_ack_count'] = len(status_datetime_lookup)

    result_df = filtered_main_df[[main_bank_col, main_ack_col, main_date_col]].copy()
    result_df.columns = ['Bank Name', 'ACK', 'Complaint Date (ZIP)']
    result_lookup_keys = pd.Series(list(zip(result_df['ACK'], result_df['Bank Name'])), index=result_df.index)
    result_df['Complaint Date (Status)'] = result_lookup_keys.map(status_display_lookup).fillna('')
    result_df['Pending Time'] = result_lookup_keys.apply(
        lambda lookup_key: format_pending_time_from_datetime(status_datetime_lookup.get(lookup_key), current_time)
    )

    unique_result_keys = set(zip(result_df['ACK'].astype(str), result_df['Bank Name'].astype(str)))
    status_matched_keys = unique_result_keys & set(status_datetime_lookup.keys())
    stats['status_matched_ack_count'] = len(status_matched_keys)
    stats['status_missing_ack_count'] = len(unique_result_keys - status_matched_keys)

    grouped_data = []
    for (bank, ack), group in result_df.groupby(['Bank Name', 'ACK'], sort=True):
        complaint = ''
        for val in group['Complaint Date (Status)']:
            if val != '' and pd.notna(val):
                complaint = val
                break

        pending = 'Pending'
        for val in group['Pending Time']:
            if val != '' and pd.notna(val):
                pending = val
                break

        grouped_data.append({
            'Bank Name': bank,
            'ACK': ack,
            'Complaint Date': complaint,
            'Pending Time': pending
        })

    grouped = pd.DataFrame(grouped_data, columns=['Bank Name', 'ACK', 'Complaint Date', 'Pending Time'])

    if ack_filter_list:
        normalized_filter = []
        seen_filter_acks = set()
        for ack in ack_filter_list:
            normalized_ack = normalize_ack_value(ack)
            if normalized_ack and normalized_ack not in seen_filter_acks:
                normalized_filter.append(normalized_ack)
                seen_filter_acks.add(normalized_ack)

        available_output_acks = set(grouped['ACK'].astype(str)) if not grouped.empty else set()
        stats['ack_filter_requested'] = normalized_filter
        stats['ack_filter_found'] = [ack for ack in normalized_filter if ack in uploaded_ack_set]
        stats['ack_filter_not_found'] = [ack for ack in normalized_filter if ack not in uploaded_ack_set]
        stats['ack_filter_output_found'] = [ack for ack in normalized_filter if ack in available_output_acks]
        stats['ack_filter_before'] = len(grouped)
        grouped = grouped[grouped['ACK'].isin(normalized_filter)].copy()
        stats['ack_filter_after'] = len(grouped)

    final_rows = []
    if not grouped.empty:
        grouped = grouped.sort_values(['Bank Name', 'ACK'])
        for bank_name in grouped['Bank Name'].unique():
            bank_data = grouped[grouped['Bank Name'] == bank_name].copy()
            ack_list = [
                f"{row['ACK']} - {row['Pending Time'] if row['Pending Time'] else 'Pending'}"
                for _, row in bank_data.iterrows()
            ]
            final_rows.append({
                'Bank Name': bank_name,
                'ACK Count': len(bank_data),
                'ACKs': '\n'.join(ack_list)
            })

    final_output = pd.DataFrame(final_rows, columns=['Bank Name', 'ACK Count', 'ACKs'])
    return final_output, grouped, result_df, stats


def render_pending_status_pivot_page():
    """Render the Pending Status Pivot page - simplified version without amounts."""
    
    st.title("Pending Status Pivot Report")
    st.markdown("Upload the pending ZIP and Status Wise report to prepare bank-wise pending status output.")
    
    st.info("The output groups ACK numbers by bank and calculates pending time without displaying amounts.")
    
    # Initialize session state for column mappings
    if 'pending_pivot_col_mappings' not in st.session_state:
        st.session_state.pending_pivot_col_mappings = load_pending_column_mappings()
    
    # File uploads
    st.markdown("### Step 1: Upload Files")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 1. ZIP File (Pending Transactions)")
        zip_file = st.file_uploader(
            "Bank-wise transaction files",
            type=['zip'],
            help="ZIP file with bank-wise Excel files containing ACK, Bank Name, and Complaint Date",
            key="pending_zip"
        )
    
    with col2:
        st.markdown("#### 2. Status Wise Report")
        status_file = st.file_uploader(
            "Status wise report",
            type=['xlsx', 'xls', 'csv'],
            help="Excel or CSV file with ACK, bank name, and date/time for pending time calculation",
            key="pending_status"
        )
    
    # ACK Filter - Always visible
    st.markdown("---")
    st.markdown("### ACK List Filter")
    
    enable_ack_filter = st.checkbox(
        "Enable ACK Number Filter",
        value=False,
        key="enable_ack_filter_pending",
        help="Check this to filter output by specific ACK numbers"
    )
    
    ack_filter_list = []
    if enable_ack_filter:
        st.info("Paste ACK numbers below, one per line or comma-separated.")
        
        ack_input = st.text_area(
            "ACK Numbers:",
            height=150,
            placeholder="31104260092646\n31104260092643\n31104260092650\n\nOr: 31104260092646, 31104260092643, 31104260092650",
            key="ack_filter_input_pending",
            help="Enter ACK numbers separated by newlines or commas"
        )
        
        if ack_input.strip():
            # Parse ACK numbers - handle both newline and comma separation
            ack_input_clean = ack_input.replace(',', '\n')
            seen_filter_acks = set()
            ack_filter_list = []
            for ack in ack_input_clean.split('\n'):
                normalized_ack = normalize_ack_value(ack)
                if normalized_ack and normalized_ack not in seen_filter_acks:
                    ack_filter_list.append(normalized_ack)
                    seen_filter_acks.add(normalized_ack)
            
            st.success(f"Filter enabled: {len(ack_filter_list)} ACK numbers")
            
            with st.expander("View parsed ACK numbers"):
                st.write(ack_filter_list)
        else:
            st.warning("Please enter at least one ACK number to enable filtering.")
    
    if zip_file is not None and status_file is not None:
        try:
            # Step 2: Extract and merge ZIP files
            st.markdown("---")
            
            with st.expander("Step 2: Extract and merge ZIP files", expanded=False):
                zip_data_frames = []
                
                with zipfile.ZipFile(zip_file, 'r') as zip_ref:
                    file_list = [f for f in zip_ref.namelist() if f.endswith(('.xlsx', '.xls')) and not f.startswith('__MACOSX')]
                    
                    st.info(f"Found {len(file_list)} Excel files in ZIP")
                    
                    progress_bar = st.progress(0)
                    for idx, file_name in enumerate(file_list):
                        with zip_ref.open(file_name) as excel_file:
                            df_temp = pd.read_excel(io.BytesIO(excel_file.read()))
                            zip_data_frames.append(df_temp)
                            st.text(f"Loaded: {os.path.basename(file_name)} ({len(df_temp)} rows)")
                        progress_bar.progress((idx + 1) / len(file_list))
                    
                    progress_bar.empty()
                
                if zip_data_frames:
                    main_df = pd.concat(zip_data_frames, ignore_index=True)
                    st.success(f"Merged {len(file_list)} files -> Total {len(main_df):,} rows")
                    
                    with st.expander("Preview main data"):
                        st.dataframe(main_df.head(10))
                else:
                    st.error("No valid Excel files found in ZIP")
                    return
            
            # Step 3: Load Status file
            with st.expander("Step 3: Load Status File", expanded=False):
                # Handle CSV or Excel for status file
                if status_file.name.lower().endswith('.csv'):
                    status_df = pd.read_csv(status_file)
                    st.success(f"Loaded status file (CSV): {len(status_df):,} rows")
                else:
                    status_df = pd.read_excel(status_file)
                    st.success(f"Loaded status file (Excel): {len(status_df):,} rows")
                
                with st.expander("Preview status data"):
                    st.dataframe(status_df.head(10))
            
            # Step 4: Column Selection
            st.markdown("---")
            col_header1, col_header2 = st.columns([3, 1])
            with col_header1:
                st.markdown("### Step 4: Select Columns")
            with col_header2:
                if st.button("Reset Mappings", help="Reset all column selections to default", key="reset_pending_mappings"):
                    default_mappings = {
                        'main_ack': '-- Select --',
                        'main_bank': '-- Select --',
                        'main_date': '-- Select --',
                        'main_txn_date': '-- Select --',
                        'status_ack': '-- Select --',
                        'status_bank': '-- Select --',
                        'status_complaint': '-- Select --'
                    }
                    st.session_state.pending_pivot_col_mappings = default_mappings
                    save_pending_column_mappings(default_mappings)
                    st.rerun()
            
            col_sel1, col_sel2 = st.columns(2)
            
            with col_sel1:
                st.markdown("**From Main Data (ZIP):**")
                
                main_ack_options = ["-- Select --"] + list(main_df.columns)
                main_ack_default = preferred_option_index(
                    main_ack_options,
                    st.session_state.pending_pivot_col_mappings['main_ack'],
                    ['Acknowledgement No.', 'ACK', 'ACK Number']
                )
                
                main_ack_col = st.selectbox(
                    "ACK Number:",
                    options=main_ack_options,
                    index=main_ack_default,
                    key="pending_main_ack"
                )
                
                main_bank_options = ["-- Select --"] + list(main_df.columns)
                main_bank_default = preferred_option_index(
                    main_bank_options,
                    st.session_state.pending_pivot_col_mappings['main_bank'],
                    ['Pending With Bank/FIs', 'Bank Name', 'Bank']
                )
                
                main_bank_col = st.selectbox(
                    "Bank Name:",
                    options=main_bank_options,
                    index=main_bank_default,
                    key="pending_main_bank"
                )
                
                main_date_options = ["-- Select --"] + list(main_df.columns)
                main_date_default = preferred_option_index(
                    main_date_options,
                    st.session_state.pending_pivot_col_mappings['main_date'],
                    ['Complaint Date']
                )
                
                main_date_col = st.selectbox(
                    "Complaint Date (from ZIP):",
                    options=main_date_options,
                    index=main_date_default,
                    key="pending_main_date",
                    help="Select Complaint Date column from ZIP files. Rows qualify only when this date matches Transaction Date."
                )
                
                main_txn_date_options = ["-- Select --"] + list(main_df.columns)
                main_txn_date_default = preferred_option_index(
                    main_txn_date_options,
                    st.session_state.pending_pivot_col_mappings.get('main_txn_date', '-- Select --'),
                    ['Transaction Date']
                )
                
                main_txn_date_col = st.selectbox(
                    "Transaction Date (required for ZIP date match):",
                    options=main_txn_date_options,
                    index=main_txn_date_default,
                    key="pending_main_txn_date",
                    help="Select Transaction Date column from ZIP files. Rows qualify only when Transaction Date matches ZIP Complaint Date."
                )
            
            with col_sel2:
                st.markdown("**From Status File:**")
                
                status_ack_options = ["-- Select --"] + list(status_df.columns)
                status_ack_default = preferred_option_index(
                    status_ack_options,
                    st.session_state.pending_pivot_col_mappings.get('status_ack', '-- Select --'),
                    ['Acknowledgement No.', 'ACK', 'ACK Number']
                )
                
                status_ack_col = st.selectbox(
                    "ACK Number:",
                    options=status_ack_options,
                    index=status_ack_default,
                    key="pending_status_ack"
                )

                status_bank_options = ["-- Select --"] + list(status_df.columns)
                status_bank_default = preferred_option_index(
                    status_bank_options,
                    st.session_state.pending_pivot_col_mappings.get('status_bank', '-- Select --'),
                    ['Bank', 'Bank/FIs', 'Pending With Bank/FIs', 'Bank Name']
                )

                status_bank_col = st.selectbox(
                    "Bank Name:",
                    options=status_bank_options,
                    index=status_bank_default,
                    key="pending_status_bank",
                    help="Select the Status Wise bank column. Pending time is matched by ACK number and bank name only."
                )
                
                status_complaint_options = ["-- Select --"] + list(status_df.columns)
                status_complaint_default = preferred_option_index(
                    status_complaint_options,
                    st.session_state.pending_pivot_col_mappings.get('status_complaint', '-- Select --'),
                    ['Complaint Date', 'Put ON Hold Date', 'Date of Action Taken']
                )
                
                status_complaint_col = st.selectbox(
                    "Status Wise Date/Time (for pending time calculation):",
                    options=status_complaint_options,
                    index=status_complaint_default,
                    key="pending_status_complaint",
                    help="Select the Status Wise date/time column used to calculate Pending since. ACKs missing here are still included as Pending."
                )
            
            # Validation
            if main_ack_col == "-- Select --" or main_bank_col == "-- Select --" or main_date_col == "-- Select --" or main_txn_date_col == "-- Select --":
                st.warning("Please select all required columns from Main Data, including Transaction Date.")
                return
            
            if status_ack_col == "-- Select --" or status_bank_col == "-- Select --" or status_complaint_col == "-- Select --":
                st.warning("Please select all required columns from the Status File.")
                return
            
            
            # Step 5: Date Filter (Optional)
            st.markdown("---")
            st.markdown("### Step 5: ZIP Complaint Date Range")
            st.info("Date range is taken from the ZIP Complaint Date. Output always requires ZIP Complaint Date to match ZIP Transaction Date.")
            
            # Get date range from uploaded ZIP complaint dates so Status Wise-missing ACKs are not dropped.
            try:
                zip_filter_dates = parse_complaint_date_series(main_df[main_date_col])
                valid_zip_filter_dates = zip_filter_dates.dropna()
                
                if valid_zip_filter_dates.empty:
                    raise ValueError("No valid ZIP complaint dates found")
                
                min_date = valid_zip_filter_dates.min().date()
                max_date = valid_zip_filter_dates.max().date()
                today_date = datetime.now().date()
                
                default_to_date = today_date if min_date <= today_date <= max_date else max_date
                
                for state_key, default_value in [
                    ("pending_from_date", min_date),
                    ("pending_to_date", default_to_date),
                ]:
                    state_value = st.session_state.get(state_key)
                    if state_value is not None and (state_value < min_date or state_value > max_date):
                        st.session_state[state_key] = default_value
                
                col_date1, col_date2 = st.columns(2)
                with col_date1:
                    from_date = st.date_input(
                        "From Date:",
                        value=min_date,
                        min_value=min_date,
                        max_value=max_date,
                        key="pending_from_date"
                    )
                with col_date2:
                    to_date = st.date_input(
                        "To Date:",
                        value=default_to_date,
                        min_value=min_date,
                        max_value=max_date,
                        key="pending_to_date"
                    )
                
                if from_date > to_date:
                    st.error("'From Date' cannot be after 'To Date'. Please adjust the dates.")
                    return
                
            except:
                st.warning("Could not parse complaint dates from the ZIP file. Proceeding with all data.")
                from_date = None
                to_date = None
            
            
            # Step 6: Generate Report
            st.markdown("---")
            
            if st.button("Generate Pending Status Report", type="primary", use_container_width=True, key="generate_pending_pivot"):
                # Save column mappings
                mappings_to_save = {
                    'main_ack': main_ack_col,
                    'main_bank': main_bank_col,
                    'main_date': main_date_col,
                    'main_txn_date': main_txn_date_col,
                    'status_ack': status_ack_col,
                    'status_bank': status_bank_col,
                    'status_complaint': status_complaint_col
                }
                
                st.session_state.pending_pivot_col_mappings = mappings_to_save
                
                if save_pending_column_mappings(mappings_to_save):
                    st.success("Column mappings saved.")
                
                status_placeholder = st.empty()
                status_placeholder.info("Processing report. Please wait.")
                
                final_output, grouped, result_df, stats = build_pending_status_report(
                    main_df,
                    status_df,
                    main_ack_col=main_ack_col,
                    main_bank_col=main_bank_col,
                    main_date_col=main_date_col,
                    main_txn_date_col=main_txn_date_col,
                    status_ack_col=status_ack_col,
                    status_bank_col=status_bank_col,
                    status_complaint_col=status_complaint_col,
                    from_date=from_date,
                    to_date=to_date,
                    ack_filter_list=ack_filter_list if enable_ack_filter else None,
                    current_time=datetime.now(),
                )

                with st.expander("ZIP date match applied", expanded=False):
                    st.info(
                        f"Rows where ZIP Complaint Date matches Transaction Date: "
                        f"{stats['zip_date_matched_rows']:,} of {stats['input_rows']:,}"
                    )
                    st.warning(
                        f"Excluded {stats['zip_date_excluded_rows']:,} ZIP rows where the dates are different or missing"
                    )
                    st.info(f"Rows after keeping ACKs starting with 311: {stats['ack_311_rows']:,}")
                    if stats['date_range_rows'] is not None:
                        st.info(f"Rows after ZIP Complaint Date range filter: {stats['date_range_rows']:,}")

                with st.expander("Status Wise pending time match", expanded=False):
                    st.info(f"Status Wise ACK + bank rows with usable date/time: {stats['status_valid_ack_count']:,}")
                    st.success(f"ACK + bank rows with Status Wise pending time: {stats['status_matched_ack_count']:,}")
                    st.warning(
                        f"ACK + bank rows not found with usable Status Wise date/time: {stats['status_missing_ack_count']:,}. "
                        "These are included as Pending."
                    )

                if stats['ack_filter_before'] is not None:
                    pasted_count = len(stats['ack_filter_requested'])
                    found_count = len(stats['ack_filter_found'])
                    not_found_count = len(stats['ack_filter_not_found'])

                    st.markdown("### ACK Filter Match Summary")
                    if stats['ack_filter_after'] == 0:
                        st.error("No ACKs from your filter list qualified for the generated report.")
                        st.warning(
                            f"Pasted ACKs: {pasted_count:,} | Found in uploaded files: {found_count:,} | "
                            f"Not found in either uploaded file: {not_found_count:,}"
                        )
                        if stats['ack_filter_not_found']:
                            not_found_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                            st.text_area(
                                "ACK numbers from your pasted list that were not found:",
                                value='\n'.join(stats['ack_filter_not_found']),
                                height=220,
                                key="pending_ack_filter_not_found_all"
                            )
                            st.download_button(
                                label="Download Not Found ACKs (Excel)",
                                data=build_not_found_acks_excel(stats['ack_filter_not_found']),
                                file_name=f"pending_status_not_found_acks_{not_found_timestamp}.xlsx",
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                use_container_width=True,
                                key="pending_download_not_found_acks_all"
                            )
                        return

                    st.success(
                        f"Pasted ACKs: {pasted_count:,} | Found in uploaded files: {found_count:,} | "
                        f"Not found in either uploaded file: {not_found_count:,}"
                    )
                    if stats['ack_filter_not_found']:
                        st.warning(
                            f"{not_found_count:,} ACK numbers from your pasted list were not found in the Pending ZIP or Status Wise file."
                        )
                        not_found_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        st.text_area(
                            "ACK numbers from your pasted list that were not found:",
                            value='\n'.join(stats['ack_filter_not_found']),
                            height=220,
                            key="pending_ack_filter_not_found"
                        )
                        st.download_button(
                            label="Download Not Found ACKs (Excel)",
                            data=build_not_found_acks_excel(stats['ack_filter_not_found']),
                            file_name=f"pending_status_not_found_acks_{not_found_timestamp}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            use_container_width=True,
                            key="pending_download_not_found_acks"
                        )
                    else:
                        st.success("All pasted ACK numbers were found in the generated report.")

                    with st.expander("View found ACKs", expanded=False):
                        st.info(f"Filtered: {stats['ack_filter_before']:,} ACKs -> {stats['ack_filter_after']:,} ACKs")
                        st.success(f"Showing only {stats['ack_filter_after']:,} ACKs from your filter list")
                        if stats['ack_filter_output_found']:
                            st.text_area(
                                "ACK numbers shown in this report:",
                                value='\n'.join(stats['ack_filter_output_found']),
                                height=160,
                                key="pending_ack_filter_found"
                            )

                if grouped.empty:
                    st.error("No records qualified for the Pending Status output.")
                    return
                
                status_placeholder.empty()
                
                # Display results
                st.markdown("---")
                st.markdown("### Report Generated Successfully")
                
                st.success(f"Total Banks: {len(final_output)} | Total ACKs: {len(grouped)}")
                
                # Display grouped output
                st.markdown("### Grouped Output")
                st.dataframe(final_output, use_container_width=True, height=400)
                
                # Download section
                st.markdown("---")
                st.markdown("### Download Report")
                
                col_dl1, col_dl2 = st.columns(2)
                
                with col_dl1:
                    # Download grouped format (Excel)
                    output_excel = io.BytesIO()
                    with pd.ExcelWriter(output_excel, engine='openpyxl') as writer:
                        final_output.to_excel(writer, sheet_name='Grouped Report', index=False)
                        worksheet = writer.sheets['Grouped Report']
                        from openpyxl.styles import Alignment, Font

                        worksheet.column_dimensions['A'].width = 50
                        worksheet.column_dimensions['B'].width = 12
                        worksheet.column_dimensions['C'].width = 95

                        for header_cell in worksheet[1]:
                            header_cell.font = Font(bold=True)
                            header_cell.alignment = Alignment(wrap_text=True, vertical='top')

                        for row_idx in range(2, len(final_output) + 2):
                            ack_cell = worksheet[f'C{row_idx}']
                            ack_cell.alignment = Alignment(wrap_text=True, vertical='top')
                            line_count = max(1, str(ack_cell.value or '').count('\n') + 1)
                            worksheet.row_dimensions[row_idx].height = min(409, max(24, line_count * 18))

                            worksheet[f'A{row_idx}'].alignment = Alignment(wrap_text=True, vertical='top')
                            worksheet[f'B{row_idx}'].alignment = Alignment(vertical='top')
                    output_excel.seek(0)
                    
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    
                    st.download_button(
                        label="Download Grouped Report (Excel)",
                        data=output_excel,
                        file_name=f"pending_status_grouped_{timestamp}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
                
                with col_dl2:
                    # Download detailed format (Excel)
                    detail_excel = io.BytesIO()
                    with pd.ExcelWriter(detail_excel, engine='openpyxl') as writer:
                        grouped.to_excel(writer, sheet_name='Detailed Report', index=False)
                    detail_excel.seek(0)
                    
                    st.download_button(
                        label="Download Detailed Report (Excel)",
                        data=detail_excel,
                        file_name=f"pending_status_detailed_{timestamp}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
                
                # Copy to clipboard section
                st.markdown("---")
                st.markdown("### Copy Output for WhatsApp")
                
                output_text = ""
                for _, row in final_output.iterrows():
                    output_text += f"*{row['Bank Name']}*\n"
                    output_text += f"{row['ACKs']}\n\n"
                
                st.text_area(
                    "Copy this text:",
                    value=output_text,
                    height=300,
                    key="pending_output_text"
                )
                
                st.info("Click inside the text box above, then use Ctrl+A and Ctrl+C to copy.")
                
        except Exception as e:
            st.error(f"Error processing files: {str(e)}")
            import traceback
            st.code(traceback.format_exc())

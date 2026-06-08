with open('BANK_ACK_PIVOT.PY', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace function names and keys
replacements = {
    'def render_bank_ack_pivot_page():': 'def render_filtered_bank_ack_pivot_page():',
    'def load_column_mappings():': 'def load_filtered_column_mappings():',
    'def save_column_mappings(': 'def save_filtered_column_mappings(',
    'bank_pivot_mappings.json': 'filtered_bank_pivot_mappings.json',
    'pivot_col_mappings': 'filtered_pivot_col_mappings',
    'key="pivot_': 'key="filtered_pivot_',
    'key="main_': 'key="filtered_main_',
    'key="layer_': 'key="filtered_layer_',
    'key="status_': 'key="filtered_status_',
    'key="reset_mappings"': 'key="filtered_reset_mappings"',
    'key="from_date"': 'key="filtered_from_date"',
    'key="to_date"': 'key="filtered_to_date"',
    'key="min_amount_bank"': 'key="filtered_min_amount_bank"',
    'key="generate_pivot"': 'key="filtered_generate_pivot"',
    '🏦 Bank ACK': '🎯 Filtered Bank ACK',
    'st.title("🏦 Bank ACK & Pending Time Pivot Report")': 'st.title("🎯 Filtered Bank ACK Pivot Report")',
    'Upload 3 files to generate a pivot table': 'Upload 4 files (including ACK filter) to generate a filtered pivot table',
}

for old, new in replacements.items():
    content = content.replace(old, new)

# Add filter file upload after status file
filter_upload_code = '''
    
    with col4:
        st.markdown("#### 4️⃣ ACK Filter File")
        filter_file = st.file_uploader(
            "ACK list to filter",
            type=['xlsx', 'xls', 'csv'],
            help="Excel/CSV with ACK numbers to include in report",
            key="filtered_pivot_filter"
        )'''

# Replace the 3-column layout with 4-column
content = content.replace(
    'col1, col2, col3 = st.columns(3)',
    'col1, col2, col3, col4 = st.columns(4)'
)

# Add filter upload after status upload
content = content.replace(
    '    if zip_file is not None and layerwise_file is not None and status_file is not None:',
    filter_upload_code + '\n    \n    if zip_file is not None and layerwise_file is not None and status_file is not None and filter_file is not None:'
)

# Add filter loading and ACK filtering logic after loading ZIP files
filter_logic = '''
            
            # Step 1.5: Load and process ACK filter file
            st.markdown("---")
            with st.expander("🎯 Step 1.5: Load ACK Filter File", expanded=False):
                if filter_file.name.lower().endswith('.csv'):
                    filter_df = pd.read_csv(filter_file)
                else:
                    filter_df = pd.read_excel(filter_file)
                
                st.success(f"✅ Loaded filter file: {len(filter_df):,} rows")
                
                # Select ACK column from filter file
                filter_ack_options = ["-- Select --"] + list(filter_df.columns)
                filter_ack_col = st.selectbox(
                    "Select ACK Number Column from filter file:",
                    options=filter_ack_options,
                    key="filtered_filter_ack"
                )
                
                if filter_ack_col == "-- Select --":
                    st.warning("⚠️ Please select ACK column from filter file")
                    return
                
                # Normalize and get filter ACK list
                filter_df[filter_ack_col] = filter_df[filter_ack_col].fillna('').apply(lambda x: str(x).strip().upper() if x != '' else '')
                filter_ack_list = set(filter_df[filter_ack_col].unique())
                filter_ack_list.discard('')  # Remove empty strings
                
                st.info(f"📋 Filter contains {len(filter_ack_list)} unique ACK numbers")
                
                with st.expander("👁️ Preview Filter File"):
                    st.dataframe(filter_df.head(10))
'''

# Insert filter logic after ZIP loading
content = content.replace(
    '            # Step 2: Load other files',
    filter_logic + '\n            # Step 2: Load other files'
)

# Add ACK filtering after normalization
ack_filter_code = '''
                
                # FILTER: Apply ACK filter list
                before_filter = len(filtered_main_df)
                filtered_main_df = filtered_main_df[filtered_main_df[main_ack_col].isin(filter_ack_list)].copy()
                after_filter = len(filtered_main_df)
                
                if after_filter == 0:
                    st.error("❌ No ACKs from filter list found in ZIP data!")
                    st.info("Make sure ACK numbers in filter file match those in ZIP file")
                    return
                
                with st.expander("🎯 ACK Filter Applied", expanded=False):
                    st.success(f"✅ Filtered: {before_filter:,} rows → {after_filter:,} rows")
                    st.info(f"Kept {len(filtered_main_df[main_ack_col].unique())} ACKs from filter list")
                    st.info(f"Removed {before_filter - after_filter:,} rows not in filter list")
'''

# Insert ACK filter after "Filter: Only keep ACK numbers starting with '311'"
content = content.replace(
    "                # Create base dataframe from ZIP file",
    ack_filter_code + "\n                # Create base dataframe from ZIP file"
)

with open('FILTERED_BANK_ACK_PIVOT.PY', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ FILTERED_BANK_ACK_PIVOT.PY created successfully!")

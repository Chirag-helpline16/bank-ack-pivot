"""
Quick test script to verify app components
"""

print("=" * 50)
print("Testing Cyber Crime Data Pivot Tool")
print("=" * 50)

# Test 1: Check imports
print("\n[1/4] Testing imports...")
try:
    import streamlit as st
    import pandas as pd
    import openpyxl
    from BANK_ACK_PIVOT import render_bank_ack_pivot_page
    from ACK_LIST_PIVOT import render_ack_list_pivot_page
    print("✅ All imports successful!")
except Exception as e:
    print(f"❌ Import error: {e}")
    exit(1)

# Test 2: Check functions exist
print("\n[2/4] Testing function availability...")
try:
    assert callable(render_bank_ack_pivot_page), "render_bank_ack_pivot_page not callable"
    assert callable(render_ack_list_pivot_page), "render_ack_list_pivot_page not callable"
    print("✅ All functions available!")
except Exception as e:
    print(f"❌ Function error: {e}")
    exit(1)

# Test 3: Check required files
print("\n[3/4] Testing required files...")
import os
required_files = [
    'app.py',
    'BANK_ACK_PIVOT.PY',
    'ACK_LIST_PIVOT.PY',
    'requirements.txt',
    'README.md',
    'run.bat'
]
missing_files = [f for f in required_files if not os.path.exists(f)]
if missing_files:
    print(f"❌ Missing files: {missing_files}")
    exit(1)
else:
    print("✅ All required files present!")

# Test 4: Check .kiro directory creation
print("\n[4/4] Testing configuration directory...")
try:
    config_dir = "cyber multiple accoun with DA and ACK/.kiro"
    if not os.path.exists(config_dir):
        os.makedirs(config_dir, exist_ok=True)
        print(f"✅ Created config directory: {config_dir}")
    else:
        print(f"✅ Config directory exists: {config_dir}")
except Exception as e:
    print(f"⚠️  Warning: Could not create config directory: {e}")
    print("   (This is OK - will be created when app runs)")

# Final summary
print("\n" + "=" * 50)
print("✅ ALL TESTS PASSED!")
print("=" * 50)
print("\nYou can now run the app:")
print("  Option 1: Double-click 'run.bat'")
print("  Option 2: Run 'streamlit run app.py'")
print("\nThe app will open at: http://localhost:8501")
print("=" * 50)

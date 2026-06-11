from datetime import date, datetime

import pandas as pd
from openpyxl import load_workbook

from PENDING_STATUS_PIVOT import build_not_found_acks_excel, build_pending_status_report


def test_pending_status_keeps_zip_date_matches_without_status_wise_rows():
    main_df = pd.DataFrame([
        {
            "Acknowledgement No.": "31100000000001",
            "Pending With Bank/FIs": "Bank A",
            "Complaint Date": "05-Jun-2026 10:30 AM",
            "Transaction Date": "05/06/2026",
        },
        {
            "Acknowledgement No.": "31100000000002",
            "Pending With Bank/FIs": "Bank A",
            "Complaint Date": "06-Jun-2026 10:30 AM",
            "Transaction Date": "05/06/2026",
        },
        {
            "Acknowledgement No.": "31100000000003",
            "Pending With Bank/FIs": "Bank A",
            "Complaint Date": "06-Jun-2026 08:00 AM",
            "Transaction Date": "06/06/2026",
        },
    ])
    status_df = pd.DataFrame([
        {
            "Acknowledgement No.": "31100000000001",
            "Bank": "Bank A",
            "Status Date": "05-06-2026 09:15",
        }
    ])

    final_output, grouped, _result_df, stats = build_pending_status_report(
        main_df,
        status_df,
        main_ack_col="Acknowledgement No.",
        main_bank_col="Pending With Bank/FIs",
        main_date_col="Complaint Date",
        main_txn_date_col="Transaction Date",
        status_ack_col="Acknowledgement No.",
        status_bank_col="Bank",
        status_complaint_col="Status Date",
        from_date=date(2026, 6, 5),
        to_date=date(2026, 6, 6),
        current_time=datetime(2026, 6, 8, 10, 15),
    )

    assert stats["zip_date_matched_rows"] == 2
    assert stats["zip_date_excluded_rows"] == 1
    assert stats["status_matched_ack_count"] == 1
    assert stats["status_missing_ack_count"] == 1
    assert set(grouped["ACK"]) == {"31100000000001", "31100000000003"}
    assert "31100000000001 - Pending since 3 days 1 hr 00 min" in "\n".join(final_output["ACKs"])
    assert "31100000000003 - Pending" in "\n".join(final_output["ACKs"])
    assert (
        "31100000000001 - Pending since 3 days 1 hr 00 min\n"
        "31100000000003 - Pending"
    ) in final_output.loc[0, "ACKs"]


def test_pending_status_time_requires_matching_ack_and_bank():
    main_df = pd.DataFrame([
        {
            "Acknowledgement No.": "31100000000001",
            "Pending With Bank/FIs": "Bank A",
            "Complaint Date": "05-Jun-2026 10:30 AM",
            "Transaction Date": "05/06/2026",
        },
    ])
    status_df = pd.DataFrame([
        {
            "Acknowledgement No.": "31100000000001",
            "Bank": "Bank B",
            "Status Date": "05-06-2026 09:15",
        }
    ])

    final_output, grouped, _result_df, stats = build_pending_status_report(
        main_df,
        status_df,
        main_ack_col="Acknowledgement No.",
        main_bank_col="Pending With Bank/FIs",
        main_date_col="Complaint Date",
        main_txn_date_col="Transaction Date",
        status_ack_col="Acknowledgement No.",
        status_bank_col="Bank",
        status_complaint_col="Status Date",
        current_time=datetime(2026, 6, 8, 10, 15),
    )

    assert stats["status_matched_ack_count"] == 0
    assert stats["status_missing_ack_count"] == 1
    assert grouped.loc[0, "Pending Time"] == "Pending"
    assert "31100000000001 - Pending" in final_output.loc[0, "ACKs"]


def test_pending_status_ack_filter_reports_pasted_acks_not_found():
    main_df = pd.DataFrame([
        {
            "Acknowledgement No.": "31100000000001",
            "Pending With Bank/FIs": "Bank A",
            "Complaint Date": "05-Jun-2026 10:30 AM",
            "Transaction Date": "05/06/2026",
        },
        {
            "Acknowledgement No.": "31100000000002",
            "Pending With Bank/FIs": "Bank B",
            "Complaint Date": "06-Jun-2026 10:30 AM",
            "Transaction Date": "05/06/2026",
        },
    ])
    status_df = pd.DataFrame([
        {
            "Acknowledgement No.": "31100000000001",
            "Bank": "Bank A",
            "Status Date": "05-06-2026 09:15",
        },
        {
            "Acknowledgement No.": "31100000000003",
            "Bank": "Bank C",
            "Status Date": "06-06-2026 11:00",
        },
    ])

    _final_output, grouped, _result_df, stats = build_pending_status_report(
        main_df,
        status_df,
        main_ack_col="Acknowledgement No.",
        main_bank_col="Pending With Bank/FIs",
        main_date_col="Complaint Date",
        main_txn_date_col="Transaction Date",
        status_ack_col="Acknowledgement No.",
        status_bank_col="Bank",
        status_complaint_col="Status Date",
        ack_filter_list=[
            "31100000000001",
            "31100000000002",
            "31100000000003",
            "31100000000999",
            "31100000000001.0",
        ],
        current_time=datetime(2026, 6, 8, 10, 15),
    )

    assert list(grouped["ACK"]) == ["31100000000001"]
    assert stats["ack_filter_requested"] == [
        "31100000000001",
        "31100000000002",
        "31100000000003",
        "31100000000999",
    ]
    assert stats["ack_filter_found"] == [
        "31100000000001",
        "31100000000002",
        "31100000000003",
    ]
    assert stats["ack_filter_output_found"] == ["31100000000001"]
    assert stats["ack_filter_not_found"] == ["31100000000999"]


def test_build_not_found_acks_excel_contains_missing_ack_rows():
    excel_buffer = build_not_found_acks_excel([
        "31100000000999",
        "31100000000888",
    ])
    workbook = load_workbook(excel_buffer)
    worksheet = workbook["Not Found ACKs"]

    assert worksheet["A1"].value == "ACK Number"
    assert worksheet["B1"].value == "Status"
    assert worksheet["A2"].value == "31100000000999"
    assert worksheet["B2"].value == "Not Found"
    assert worksheet["A3"].value == "31100000000888"
    assert worksheet["B3"].value == "Not Found"

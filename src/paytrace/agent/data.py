"""Fake payroll data for the PayTrace Lite demo (no real people, no client data).

Five employees, October 2026 payroll. Each one is a different support case:
  EMP-001 Ravi   -> bank rejected the payment (IFSC doesn't match the new account)
  EMP-002 Priya  -> paid fine (employee should check with her own bank)
  EMP-003 Arjun  -> exited mid-month, so he is not in the regular payroll run
  EMP-004 Anil   -> UPI payment rejected (UPI ID doesn't exist)
  EMP-005 Meera  -> payment still pending at the bank (must NOT be re-sent)
"""

EMPLOYEES = {
    "EMP-001": {
        "id": "EMP-001",
        "name": "Ravi Kumar",
        "status": "ACTIVE",
        "joining_date": "2024-06-01",
        "exit_date": None,
        "monthly_gross_inr": 62000,
        "payment_mode": "NEFT",
        "ifsc": "SBIN0005678",
        "account_number": "50100234567890",
        "upi_id": None,
        "bank_details_last_changed": "2026-10-28",
        "bank_details_change_note": "Account number updated to new HDFC account; IFSC field not changed",
    },
    "EMP-002": {
        "id": "EMP-002",
        "name": "Priya Sharma",
        "status": "ACTIVE",
        "joining_date": "2023-01-15",
        "exit_date": None,
        "monthly_gross_inr": 85000,
        "payment_mode": "NEFT",
        "ifsc": "ICIC0004321",
        "account_number": "002101556677",
        "upi_id": None,
        "bank_details_last_changed": "2023-01-15",
        "bank_details_change_note": None,
    },
    "EMP-003": {
        "id": "EMP-003",
        "name": "Arjun Rao",
        "status": "INACTIVE",
        "joining_date": "2022-03-10",
        "exit_date": "2026-10-15",
        "monthly_gross_inr": 70000,
        "payment_mode": "NEFT",
        "ifsc": "HDFC0001234",
        "account_number": "50100998877665",
        "upi_id": None,
        "bank_details_last_changed": "2022-03-10",
        "bank_details_change_note": None,
    },
    "EMP-004": {
        "id": "EMP-004",
        "name": "Anil Patil",
        "status": "ACTIVE",
        "joining_date": "2025-02-01",
        "exit_date": None,
        "monthly_gross_inr": 45000,
        "payment_mode": "UPI",
        "ifsc": "KKBK0000811",
        "account_number": "1234567890",
        "upi_id": "anil@wrongbank",
        "bank_details_last_changed": "2026-10-20",
        "bank_details_change_note": "Employee switched salary payout to UPI",
    },
    "EMP-005": {
        "id": "EMP-005",
        "name": "Meera Nair",
        "status": "ACTIVE",
        "joining_date": "2024-11-20",
        "exit_date": None,
        "monthly_gross_inr": 55000,
        "payment_mode": "NEFT",
        "ifsc": "UTIB0000123",
        "account_number": "920010045678123",
        "upi_id": None,
        "bank_details_last_changed": "2024-11-20",
        "bank_details_change_note": None,
    },
}

# PAYROLL[month][employee_id]
PAYROLL = {
    "2026-10": {
        "EMP-001": {"run_id": "PR-2026-10", "status": "CALCULATED", "gross_inr": 62000, "deductions_inr": 6200,
                    "net_pay_inr": 55800, "loss_of_pay_days": 0, "sent_to_payout": True, "run_date": "2026-10-30"},
        "EMP-002": {"run_id": "PR-2026-10", "status": "CALCULATED", "gross_inr": 85000, "deductions_inr": 9350,
                    "net_pay_inr": 75650, "loss_of_pay_days": 0, "sent_to_payout": True, "run_date": "2026-10-30"},
        "EMP-003": {"run_id": "PR-2026-10", "status": "EXCLUDED", "gross_inr": 0, "deductions_inr": 0,
                    "net_pay_inr": 0, "loss_of_pay_days": 0, "sent_to_payout": False, "run_date": "2026-10-30",
                    "exclusion_reason": "Employee exited on 2026-10-15; dues move to full and final settlement",
                    "fnf_status": "PENDING_CLEARANCE (laptop not returned)"},
        "EMP-004": {"run_id": "PR-2026-10", "status": "CALCULATED", "gross_inr": 45000, "deductions_inr": 2250,
                    "net_pay_inr": 42750, "loss_of_pay_days": 0, "sent_to_payout": True, "run_date": "2026-10-30"},
        "EMP-005": {"run_id": "PR-2026-10", "status": "CALCULATED", "gross_inr": 55000, "deductions_inr": 4400,
                    "net_pay_inr": 50600, "loss_of_pay_days": 0, "sent_to_payout": True, "run_date": "2026-10-30"},
    }
}

# PAYMENTS[month][employee_id]
PAYMENTS = {
    "2026-10": {
        "EMP-001": {"payment_id": "P-7781", "mode": "NEFT", "amount_inr": 55800, "status": "FAILED",
                    "bank_code": "IFSC_MISMATCH",
                    "bank_message": "Beneficiary account does not belong to IFSC SBIN0005678",
                    "sent_at": "2026-10-30T11:20", "bank_response_at": "2026-10-30T11:24", "utr": None,
                    "retry_count": 0},
        "EMP-002": {"payment_id": "P-7782", "mode": "NEFT", "amount_inr": 75650, "status": "SUCCESS",
                    "bank_code": "CREDITED", "bank_message": "Credited to beneficiary",
                    "sent_at": "2026-10-30T11:20", "bank_response_at": "2026-10-30T13:02",
                    "utr": "N303260012345678", "retry_count": 0},
        "EMP-004": {"payment_id": "P-7784", "mode": "UPI", "amount_inr": 42750, "status": "FAILED",
                    "bank_code": "INVALID_VPA", "bank_message": "VPA anil@wrongbank does not exist",
                    "sent_at": "2026-10-30T11:21", "bank_response_at": "2026-10-30T11:21", "utr": None,
                    "retry_count": 0},
        "EMP-005": {"payment_id": "P-7785", "mode": "NEFT", "amount_inr": 50600, "status": "PENDING",
                    "bank_code": None, "bank_message": "Awaiting final status from beneficiary bank",
                    "sent_at": "2026-10-30T17:52", "bank_response_at": None, "utr": None, "retry_count": 0},
    }
}

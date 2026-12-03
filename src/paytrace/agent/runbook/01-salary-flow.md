# How a salary reaches the bank

This runbook is for the payroll support team at Acme (a fictional company).

A salary passes through four steps:

1. HR records: employee status (ACTIVE or INACTIVE), exit date, and bank details (IFSC, account number, or UPI ID).
2. Payroll run: on the last working day, payroll calculates gross pay, deductions and net pay for every ACTIVE employee. Employees who exited during the month are EXCLUDED from the regular run.
3. Payout: each calculated salary becomes a payment (NEFT for bank accounts, UPI for UPI IDs) with a payment ID.
4. Bank: the bank either credits the account (status SUCCESS, with a UTR number), rejects it (status FAILED, with a bank code), or has not answered yet (status PENDING).

When an employee says "my salary didn't come", check these steps in order: employee record, then payroll, then payment, then the bank code. The first step that looks wrong is usually the root cause.

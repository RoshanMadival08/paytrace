# Bank reject codes

When a payment has status FAILED, the bank code explains why. The money never left the company account, so nothing needs to be recovered.

## IFSC_MISMATCH
The account number does not belong to the IFSC given. Most common after an employee changes banks and only one of the two fields is updated. Fix: confirm the new IFSC with the employee (cancelled cheque or bank letter), correct it in HR records, then re-send the payment. Needs HR approval.

## INVALID_VPA
The UPI ID (VPA) does not exist. Usually a typo or a UPI ID from an app the employee no longer uses. Fix: ask the employee to confirm the UPI ID, or switch the payout mode back to NEFT with verified bank details, then re-send. Needs HR approval.

## ACCOUNT_CLOSED
The beneficiary account is closed. Fix: collect new bank details from the employee, update HR records, then re-send. Needs HR approval.

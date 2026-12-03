# Pending payments: never re-send

A payment with status PENDING has left the company but the bank has not confirmed credit or rejection yet.

Rule: do NOT re-send a PENDING payment. If the first payment later succeeds, the employee gets paid twice, and recovering a double payment takes weeks and damages trust.

What to do:
- Tell the employee the payment was sent, with the payment ID and the time it was sent.
- Wait for the bank's final status. Most pending payments resolve within the same working day.
- If it is still PENDING after one full working day, raise a trace request with the bank using the payment ID. Do not re-send until the bank confirms a rejection or return.

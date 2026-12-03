"""The agent's tools. Four read-only lookups, plus one action that needs a human's approval."""

import json

from langchain_core.tools import tool
from langgraph.types import interrupt

from paytrace.agent.data import EMPLOYEES, PAYMENTS, PAYROLL

_retriever = None  # built once, on first use


def get_retriever():
    global _retriever
    if _retriever is None:
        from paytrace.agent.rag import build_retriever

        _retriever = build_retriever()
    return _retriever


def set_retriever(retriever):
    """Used by tests to plug in a retriever built with fake embeddings."""
    global _retriever
    _retriever = retriever


def _find_employee(employee: str) -> dict | None:
    key = employee.strip().upper()
    if key in EMPLOYEES:
        return EMPLOYEES[key]
    name = employee.strip().lower()
    for emp in EMPLOYEES.values():
        if name in emp["name"].lower():
            return emp
    return None


@tool
def get_employee(employee: str) -> str:
    """Look up an employee's HR record by employee ID (like EMP-001) or name.
    Returns status, exit date, payment mode, bank details and when bank details last changed."""
    emp = _find_employee(employee)
    if emp is None:
        return f"No employee found for '{employee}'."
    return json.dumps(emp)


@tool
def get_payroll(employee_id: str, month: str = "2026-10") -> str:
    """Get the payroll result for one employee and month (format YYYY-MM).
    Shows whether they were included in the run, net pay, loss-of-pay days, and whether it was sent to payout."""
    record = PAYROLL.get(month, {}).get(employee_id.upper())
    if record is None:
        return f"No payroll record for {employee_id} in {month}."
    return json.dumps(record)


@tool
def get_payment(employee_id: str, month: str = "2026-10") -> str:
    """Get the salary payment for one employee and month (format YYYY-MM).
    Shows payment ID, mode (NEFT/UPI), status (SUCCESS/FAILED/PENDING), bank code, bank message and UTR."""
    record = PAYMENTS.get(month, {}).get(employee_id.upper())
    if record is None:
        return f"No payment was created for {employee_id} in {month}."
    return json.dumps(record)


@tool
def search_runbook(query: str) -> str:
    """Search the payroll support runbook for what a status or bank code means and the approved fix.
    Use it after you know the status or bank code, e.g. 'IFSC_MISMATCH fix' or 'pending payment re-send'."""
    docs = get_retriever().invoke(query)
    return "\n\n".join(f"[{d.metadata['source']}]\n{d.page_content}" for d in docs)


@tool
def request_fix(employee_id: str, action: str, reason: str, payment_id: str = "") -> str:
    """Ask an HR payroll admin to approve a fix (re-send a payment, change bank details, off-cycle payment).
    The agent never performs fixes itself. Call this only when the runbook says a fix needs approval."""
    decision = interrupt(
        {"employee_id": employee_id, "payment_id": payment_id, "action": action, "reason": reason}
    )
    if decision.get("approved"):
        return f"APPROVED by HR admin. Action queued: {action}"
    return f"REJECTED by HR admin. Do not perform: {action}. Note: {decision.get('note', '')}"


TOOLS = [get_employee, get_payroll, get_payment, search_runbook, request_fix]

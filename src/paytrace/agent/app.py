"""PayTrace web demo. Run from the repo root:  uv run streamlit run src/paytrace/agent/app.py"""

import json
import uuid

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.types import Command

from paytrace.agent.graph import build_graph

st.set_page_config(page_title="PayTrace", layout="centered")

SAMPLES = {
    "Ravi (EMP-001)": "Ravi Kumar (EMP-001) says his October 2026 salary didn't come.",
    "Priya (EMP-002)": "Priya Sharma says she hasn't received her October salary.",
    "Arjun (EMP-003)": "Arjun Rao (EMP-003) is asking where his October salary is.",
    "Anil (EMP-004)": "Anil Patil says October salary not received in his account.",
    "Meera (EMP-005)": "Meera Nair (EMP-005) says her October salary is missing. Should we send it again?",
}


@st.cache_resource
def get_graph():
    return build_graph()


def new_ticket():
    st.session_state.thread_id = str(uuid.uuid4())
    st.session_state.ticket = None
    st.session_state.steps = []
    st.session_state.pending = None
    st.session_state.answer = None


def show_step(step):
    kind, name, payload = step
    if kind == "call":
        args = ", ".join(f"{k}={v}" for k, v in payload.items())
        st.markdown(f"**Checking** `{name}({args})`")
    else:
        with st.expander(f"Result from {name}"):
            try:
                st.json(json.loads(payload))
            except ValueError:
                st.text(payload)


def run(graph_input):
    """Run the agent until it finishes or pauses for approval, recording each step."""
    config = {"configurable": {"thread_id": st.session_state.thread_id}}
    with st.status("Investigating...", expanded=True):
        for chunk in get_graph().stream(graph_input, config, stream_mode="updates"):
            if "__interrupt__" in chunk:
                st.session_state.pending = chunk["__interrupt__"][0].value
                break
            for update in chunk.values():
                for msg in update["messages"]:
                    if isinstance(msg, AIMessage):
                        for tc in msg.tool_calls:
                            step = ("call", tc["name"], tc["args"])
                            st.session_state.steps.append(step)
                            show_step(step)
                        if not msg.tool_calls and msg.text:
                            st.session_state.answer = msg.text
                    elif isinstance(msg, ToolMessage):
                        step = ("result", msg.name, msg.text)
                        st.session_state.steps.append(step)
                        show_step(step)
    st.rerun()


if "thread_id" not in st.session_state:
    new_ticket()

with st.sidebar:
    st.header("Sample tickets")
    for label, text in SAMPLES.items():
        if st.button(label, width="stretch"):
            new_ticket()
            st.session_state.ticket = text
            st.session_state.start = True
    st.divider()
    st.button("Clear", on_click=new_ticket, width="stretch")
    st.caption("Demo data only. No real employees or client data.")

st.title("PayTrace")
st.caption("An AI support agent that finds out why a salary didn't reach the bank. "
           "It reads records and the runbook, and asks a human before any fix.")

typed = st.chat_input("Describe the ticket, e.g. 'Ravi says his October salary didn't come'")
if typed:
    new_ticket()
    st.session_state.ticket = typed
    st.session_state.start = True

if st.session_state.ticket:
    st.chat_message("user").write(st.session_state.ticket)

    if st.session_state.pop("start", False):
        run({"messages": [HumanMessage(st.session_state.ticket)]})

    if st.session_state.steps:
        with st.expander(f"Investigation: {sum(s[0] == 'call' for s in st.session_state.steps)} checks",
                         expanded=not st.session_state.answer):
            for step in st.session_state.steps:
                show_step(step)

    if st.session_state.pending:
        req = st.session_state.pending
        st.warning("**Approval needed.** The agent wants to make a fix. Nothing changes unless you approve.")
        st.markdown(f"- **Employee:** {req['employee_id']}\n"
                    f"- **Payment:** {req.get('payment_id') or 'n/a'}\n"
                    f"- **Action:** {req['action']}\n"
                    f"- **Reason:** {req['reason']}")
        approve, reject = st.columns(2)
        if approve.button("Approve", type="primary", width="stretch"):
            st.session_state.pending = None
            run(Command(resume={"approved": True}))
        if reject.button("Reject", width="stretch"):
            st.session_state.pending = None
            run(Command(resume={"approved": False, "note": "Rejected in PayTrace UI"}))

    if st.session_state.answer:
        st.chat_message("assistant").markdown(st.session_state.answer.replace("\n", "  \n"))

"""The PayTrace agent as a LangGraph graph.

    START -> agent --(wants a tool?)--> tools -> agent -> ... -> END
                   \\--(no tool call)--> END

The "agent" node asks the LLM what to do next. The "tools" node runs whatever tools
the LLM asked for. The loop repeats until the LLM answers without calling a tool.
request_fix pauses the graph (interrupt) until a human approves or rejects.
"""

from langchain_core.messages import SystemMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from paytrace.agent.tools import TOOLS

SYSTEM_PROMPT = """You are PayTrace, a support agent for a payroll operations team.
An employee says their salary did not arrive. Find out why, using only your tools.

Investigate in this order:
1. get_employee: status, exit date, bank details, recent bank detail changes.
2. get_payroll: was the employee in the payroll run, and what was the net pay?
3. get_payment: payment status and bank code (skip if payroll says nothing was sent).
4. search_runbook: look up what the status or bank code means and the approved fix.

Rules:
- Base every statement on tool results. Never guess values.
- Never say money was moved or records were changed unless request_fix returned APPROVED.
- If the runbook says the fix needs approval, call request_fix once with the exact action and reason.
- A PENDING payment must never be re-sent.
- If the evidence is unclear, say what is unclear and what a human should check.

Final answer format (short, for an HR person):
Status: <one line>
Root cause: <one or two lines>
Evidence: <the key facts from the records, with payment ID and dates>
Next step: <what HR should do or tell the employee; include the approval result if you requested a fix>
"""


def build_graph(llm=None, checkpointer=None):
    if llm is None:
        from paytrace.agent.config import get_llm

        llm = get_llm()
    llm_with_tools = llm.bind_tools(TOOLS)

    def agent(state: MessagesState):
        reply = llm_with_tools.invoke([SystemMessage(SYSTEM_PROMPT)] + state["messages"])
        return {"messages": [reply]}

    builder = StateGraph(MessagesState)
    builder.add_node("agent", agent)
    builder.add_node("tools", ToolNode(TOOLS))
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition)  # tool call -> "tools", else -> END
    builder.add_edge("tools", "agent")
    return builder.compile(checkpointer=checkpointer or InMemorySaver())

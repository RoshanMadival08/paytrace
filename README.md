# PayTrace

An AI support agent for payroll operations. When an employee says *"my salary didn't come"*, PayTrace investigates the records, finds the root cause, looks up the approved fix in the team's runbook, and asks a human to approve any fix before anything changes.

Built with **LangChain**, **LangGraph** and **Streamlit**. Demo data only: no real employees and no client data.

## What it does

| Ticket | What the agent finds |
|---|---|
| Ravi (EMP-001) | Bank rejected the payment: the IFSC doesn't match the new account. Suggests correcting the IFSC and re-sending, **after HR approval** |
| Priya (EMP-002) | Paid successfully. Gives the UTR so she can trace it with her own bank |
| Arjun (EMP-003) | Exited mid-month, so he's not in the regular run. His dues come through full and final settlement |
| Anil (EMP-004) | UPI payment rejected: the UPI ID doesn't exist |
| Meera (EMP-005) | Payment still pending at the bank. **Do not re-send**, because that risks paying her twice |

## How it works

```mermaid
flowchart LR
    T[Ticket] --> A[Agent: LLM decides next step]
    A -- tool call --> TL[Tools]
    TL -- result --> A
    A -- final answer --> R[Status, root cause, evidence, next step]
    TL --> E[get_employee]
    TL --> P[get_payroll]
    TL --> Y[get_payment]
    TL --> S[search_runbook: RAG]
    TL --> F[request_fix: pauses for human approval]
```

- **Agent loop (LangGraph):** an `agent` node (the LLM with tools bound) and a `tools` node, joined by a conditional edge. The loop runs until the LLM answers without calling a tool.
- **Tool calling:** four read-only lookups, plus `request_fix`, which calls LangGraph's `interrupt()` and waits for an HR admin to approve or reject. The agent never moves money itself.
- **RAG:** the payroll runbook (7 pages) is split into chunks, embedded, stored in a vector store, and searched by the `search_runbook` tool. Answers cite the runbook page.
- **Checkpointer:** saves each conversation's state by thread ID, which lets the graph pause for approval and resume.

## Run it

```
uv sync
copy .env.example .env        # add your API key (Gemini or OpenAI)
uv run streamlit run src/paytrace/agent/app.py
```

Terminal version: `uv run python -m paytrace.agent.cli "Ravi says his October salary didn't come"`

Tests (no API key needed; they use a scripted fake LLM): `uv run pytest`

## Code map

| File | What's in it |
|---|---|
| `src/paytrace/agent/graph.py` | LangGraph agent and system prompt |
| `src/paytrace/agent/tools.py` | Tools, including the human-approval step |
| `src/paytrace/agent/rag.py` | RAG pipeline over the runbook |
| `src/paytrace/agent/runbook/` | Payroll support runbook (the RAG documents) |
| `src/paytrace/agent/data.py` | Demo employees, payroll and payments |
| `src/paytrace/agent/app.py` | Streamlit demo UI |

## Next

- Expose the tools as an **MCP server**, so any MCP client can use them
- Evals: run the 5 cases on every change and check the root cause each time
- Replace the demo data with the real services (HR, payroll, payout, bank simulator) on Postgres and RabbitMQ
- Tracing with Langfuse

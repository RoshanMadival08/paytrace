"""Terminal version of the demo. Run:  uv run python -m paytrace.agent.cli "Ravi says his October salary didn't come" """

import sys
import uuid

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.types import Command

from paytrace.agent.graph import build_graph


def main():
    ticket = " ".join(sys.argv[1:]) or input("Ticket: ")
    graph = build_graph()
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    graph_input = {"messages": [HumanMessage(ticket)]}

    while True:
        pending = None
        for chunk in graph.stream(graph_input, config, stream_mode="updates"):
            if "__interrupt__" in chunk:
                pending = chunk["__interrupt__"][0].value
                break
            for update in chunk.values():
                for msg in update["messages"]:
                    if isinstance(msg, AIMessage):
                        for tc in msg.tool_calls:
                            print(f"-> {tc['name']}({tc['args']})")
                        if not msg.tool_calls and msg.text:
                            print("\n" + msg.text)
                    elif isinstance(msg, ToolMessage):
                        print(f"   {msg.text[:200]}")
        if pending is None:
            break
        print("\nAPPROVAL NEEDED")
        for key, value in pending.items():
            print(f"  {key}: {value}")
        approved = input("Approve? [y/n]: ").strip().lower().startswith("y")
        graph_input = Command(resume={"approved": approved, "note": "" if approved else "Rejected in CLI"})


if __name__ == "__main__":
    main()

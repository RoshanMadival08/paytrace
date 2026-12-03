"""Tests that run without any API key: a scripted fake LLM and a simple keyword embedding."""

import hashlib
import json
import math
import re

from langchain_core.embeddings import Embeddings
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langgraph.types import Command

from paytrace.agent import tools
from paytrace.agent.graph import build_graph
from paytrace.agent.rag import build_retriever


class KeywordEmbedding(Embeddings):
    """Toy embedding: texts that share words get similar vectors. Good enough to test retrieval."""

    size = 512

    def _embed(self, text: str) -> list[float]:
        vec = [0.0] * self.size
        for word in re.findall(r"[a-z_]+", text.lower()):
            vec[int(hashlib.md5(word.encode()).hexdigest(), 16) % self.size] += 1.0
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    def embed_documents(self, texts):
        return [self._embed(t) for t in texts]

    def embed_query(self, text):
        return self._embed(text)


class ScriptedLLM(BaseChatModel):
    """Fake LLM that replies with a fixed list of messages, one per call."""

    replies: list
    calls: int = 0

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        reply = self.replies[self.calls]
        self.calls += 1
        return ChatResult(generations=[ChatGeneration(message=reply)])


def call(name, args, i):
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": f"call_{i}"}])


def setup_module():
    tools.set_retriever(build_retriever(embeddings=KeywordEmbedding()))


def test_rag_finds_the_right_runbook_page():
    docs = tools.get_retriever().invoke("pending payment re-send twice")
    assert docs[0].metadata["source"] == "03-pending-payments.md"


def test_lookup_tools():
    assert json.loads(tools.get_employee.invoke({"employee": "ravi"}))["id"] == "EMP-001"
    assert json.loads(tools.get_payment.invoke({"employee_id": "EMP-001"}))["bank_code"] == "IFSC_MISMATCH"
    assert "No payment" in tools.get_payment.invoke({"employee_id": "EMP-003"})


def test_agent_investigates_and_waits_for_approval():
    llm = ScriptedLLM(replies=[
        call("get_employee", {"employee": "EMP-001"}, 1),
        call("get_payroll", {"employee_id": "EMP-001"}, 2),
        call("get_payment", {"employee_id": "EMP-001"}, 3),
        call("search_runbook", {"query": "IFSC_MISMATCH fix"}, 4),
        call("request_fix", {"employee_id": "EMP-001", "payment_id": "P-7781",
                             "action": "Correct IFSC, then re-send P-7781", "reason": "IFSC_MISMATCH"}, 5),
        AIMessage(content="Status: failed at bank. Root cause: IFSC mismatch."),
    ])
    graph = build_graph(llm=llm)
    config = {"configurable": {"thread_id": "t1"}}

    result = graph.invoke({"messages": [HumanMessage("Ravi's October salary didn't come")]}, config)
    assert result["__interrupt__"][0].value["payment_id"] == "P-7781"  # paused for a human

    result = graph.invoke(Command(resume={"approved": True}), config)  # HR clicks Approve
    tool_results = [m.content for m in result["messages"] if isinstance(m, ToolMessage)]
    assert "IFSC_MISMATCH" in tool_results[2]
    assert "02-bank-reject-codes.md" in tool_results[3]
    assert tool_results[4].startswith("APPROVED")
    assert result["messages"][-1].content.startswith("Status:")

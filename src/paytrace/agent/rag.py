"""RAG over the payroll runbook. This file is yours to write.

Pipeline: load -> split -> embed + store -> retrieve.
You're done when `uv run pytest` passes.
"""

from pathlib import Path

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

from paytrace.agent.config import get_embeddings

RUNBOOK_DIR = Path(__file__).parent / "runbook"


def load_runbook() -> list[Document]:
    docs = []
    for path in sorted(RUNBOOK_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        docs.append(Document(page_content=text, metadata={"source": path.name}))
    return docs

def split(docs: list[Document]) -> list[Document]:
    """Step B: cut the pages into smaller overlapping chunks."""
    splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=80)
    return splitter.split_documents(docs)
    raise NotImplementedError


def build_retriever(embeddings=None, k: int = 3):
    """Step C: embed the chunks into a vector store and return a retriever that finds the top k.
    Use `embeddings` if it is given (the tests pass a fake one); otherwise use get_embeddings()."""
    chunks = split(load_runbook())
    store = InMemoryVectorStore.from_documents(chunks, embeddings or get_embeddings())
    return store.as_retriever(search_kwargs={"k": k})
    raise NotImplementedError

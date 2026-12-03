"""Which LLM and embedding model to use. Set these in the .env file at the repo root."""

import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.embeddings import init_embeddings

load_dotenv()

# "provider:model". Examples:
#   Gemini: PAYTRACE_MODEL=google_genai:gemini-3.8-flash   PAYTRACE_EMBEDDINGS=google_genai:gemini-embedding-001
#   OpenAI: PAYTRACE_MODEL=openai:gpt-6-luna               PAYTRACE_EMBEDDINGS=openai:text-embedding-3-small
DEFAULT_MODEL = "google_genai:gemini-3.8-flash"
DEFAULT_EMBEDDINGS = "google_genai:gemini-embedding-001"


def get_llm():
    return init_chat_model(os.getenv("PAYTRACE_MODEL", DEFAULT_MODEL))


def get_embeddings():
    return init_embeddings(os.getenv("PAYTRACE_EMBEDDINGS", DEFAULT_EMBEDDINGS))

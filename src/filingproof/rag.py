"""The whole RAG in one function: search, then answer."""
from filingproof.config import TOP_K
from filingproof.generation.llm import ask_llm
from filingproof.generation.prompt import build_messages
from filingproof.retrieval.embedding import embed_question
from filingproof.retrieval.vector_store import search


def answer_question(client, question, **filters):
    """Return (answer, chunks)."""
    chunks = [chunk for _, chunk in search(client, embed_question(question), TOP_K, **filters)]
    if not chunks:
        return "Not enough evidence in the filings.", []
    return ask_llm(build_messages(question, chunks)), chunks
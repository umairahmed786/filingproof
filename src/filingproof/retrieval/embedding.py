"""Text -> vectors. The only file that knows which model we use."""
from functools import lru_cache
from pathlib import Path

from fastembed import TextEmbedding

from filingproof.config import BATCH_SIZE, EMBEDDING_MODEL


@lru_cache
def load_model():
    return TextEmbedding(EMBEDDING_MODEL, cache_dir=str(Path.home() / ".cache" / "fastembed"))


def embed_texts(texts):
    return [v.tolist() for v in load_model().embed(texts, batch_size=BATCH_SIZE)]


def embed_question(question):
    return next(iter(load_model().query_embed(question))).tolist()
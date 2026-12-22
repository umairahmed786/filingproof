"""One section -> chunks that fit in the embedding model."""
import re
from functools import lru_cache

from tokenizers import Tokenizer

from filingproof.config import EMBEDDING_MODEL, MAX_TOKENS, OVERLAP_TOKENS


@lru_cache
def load_tokenizer():
    tokenizer = Tokenizer.from_pretrained(EMBEDDING_MODEL)
    tokenizer.no_truncation()  # otherwise long texts could be counted as 512
    return tokenizer


def count_tokens(text):
    return len(load_tokenizer().encode(text).ids)


def split_sentences(text):
    return re.split(r"(?<=[.!?])\s+(?=[A-Z])", text)


def split_text(text, limit):
    """Recursive: whole paragraph -> sentences -> halves, until it fits."""
    if count_tokens(text) <= limit:
        return [text]
    parts = split_sentences(text)
    if len(parts) == 1:
        words = text.split()
        if len(words) == 1:
            return [text]
        middle = len(words) // 2
        parts = [" ".join(words[:middle]), " ".join(words[middle:])]
    return [piece for part in parts for piece in split_text(part, limit)]


def last_sentences(text, limit):
    """The end of a chunk, repeated at the start of the next one."""
    kept = []
    for sentence in reversed(split_sentences(text)):
        if count_tokens(" ".join([sentence, *kept])) > limit:
            break
        kept.insert(0, sentence)
    return " ".join(kept)


def split_table(text, caption, limit):
    """Keep a table whole. If it is too long, repeat caption and header."""
    rows = text.split("\n")
    n = 0
    while n < min(3, len(rows) - 1) and rows[n].startswith("-"):
        n += 1
    header = ([caption] if caption else []) + rows[: max(n, 1)]
    if count_tokens("\n".join(header)) > limit // 2:
        header = []
    body = rows[max(n, 1):] if header else rows

    chunks, current = [], list(header)
    for row in body:
        for piece in split_text(row, limit // 2):
            if len(current) > len(header) and count_tokens("\n".join([*current, piece])) > limit:
                chunks.append("\n".join(current))
                current = list(header)
            current.append(piece)
    return [*chunks, "\n".join(current)]


def chunk_section(blocks, limit=MAX_TOKENS, overlap=OVERLAP_TOKENS):
    """Return a list of (text, is_table)."""
    chunks, current = [], []

    for block in blocks:
        if block.is_table:
            # The line before a table usually says what it shows
            caption = current[-1] if current and count_tokens(current[-1]) <= 80 else ""
            if current and current != [caption]:
                chunks.append(("\n".join(current), False))
            chunks += [(t, True) for t in split_table(block.text, caption, limit)]
            current = []
            continue

        for piece in split_text(block.text, limit):
            if current and count_tokens("\n".join([*current, piece])) > limit:
                text = "\n".join(current)
                chunks.append((text, False))
                tail = last_sentences(text, overlap)
                fits = tail and count_tokens(f"{tail}\n{piece}") <= limit
                current = [tail] if fits else []
            current.append(piece)

    if current:
        chunks.append(("\n".join(current), False))
    return chunks
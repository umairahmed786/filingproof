"""Score the search: did we find the chunk that contains the evidence?"""


def normalize(text):
    """Ignore differences in case, spaces and curly quotes."""
    return " ".join(text.lower().replace("’", "'").replace("“", '"').replace("”", '"').split())


def find_rank(evidence, chunks):
    """Position of the first chunk containing the evidence (1 = best), or None."""
    for rank, chunk in enumerate(chunks, start=1):
        if normalize(evidence) in normalize(chunk["text"]):
            return rank
    return None


def hit_at(ranks, k):
    """Share of questions whose evidence is in the top k."""
    return sum(r is not None and r <= k for r in ranks) / len(ranks)


def mrr(ranks):
    """Average of 1/rank. Not found counts as 0."""
    return sum(1 / r for r in ranks if r) / len(ranks)
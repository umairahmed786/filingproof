from filingproof.evaluation import find_rank, hit_at, mrr


def test_find_rank():
    chunks = [{"text": "Legal text"}, {"text": "The  Company’s sales\nincreased"}]
    assert find_rank("company's sales increased", chunks) == 2
    assert find_rank("tax rate", chunks) is None


def test_scores():
    ranks = [1, 4, None, 8]
    assert hit_at(ranks, 5) == 0.5
    assert mrr(ranks) == (1 + 1 / 4 + 1 / 8) / 4
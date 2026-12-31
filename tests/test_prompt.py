from filingproof.generation.prompt import build_messages, cited_numbers

CHUNK = {"ticker": "AAPL", "form": "10-K", "period_end": "2026-09-26",
         "section": "mdna", "text": "Sales rose."}


def test_sources_are_numbered_and_named():
    user = build_messages("Why?", [CHUNK, CHUNK])[1]["content"]
    assert "[1] Apple, 10-K, period ending 2026-09-26" in user
    assert "[2] Apple" in user
    assert user.endswith("Question: Why?")


def test_cited_numbers():
    assert cited_numbers("Sales rose [1][3]. Nothing else.") == {1, 3}

def test_other_bracket_style():
    assert cited_numbers("Sales rose【1】 and【2†L3】.") == {1, 2}
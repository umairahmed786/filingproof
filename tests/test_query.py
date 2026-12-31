import pytest

from filingproof.query import QueryError, choose_filters

REPORTS = {"AAPL": {2025: "2025-09-27", 2026: "2026-09-26"},
           "NVDA": {2025: "2025-01-26", 2026: "2026-01-25"},
           "MSFT": {2026: "2026-06-30"}}


def test_company_and_year():
    filters, _ = choose_filters("Why did Apple's sales grow in 2025?", REPORTS)
    assert filters == {"ticker": "AAPL", "period_end": "2025-09-27"}


def test_no_year_uses_latest_and_says_so():
    filters, note = choose_filters("What are Apple's risks?", REPORTS)
    assert filters["period_end"] == "2026-09-26"
    assert "latest" in note


def test_two_years_use_the_latest_report():
    filters, _ = choose_filters("How did Nvidia's margin change from fiscal 2025 to FY2026?", REPORTS)
    assert filters["period_end"] == "2026-01-25"


@pytest.mark.parametrize("question", [
    "Why did sales grow?",                     # no company
    "Compare Apple and Microsoft",             # two companies
    "What were Apple's sales in 2019?",        # year we don't have
    "What were Apple's sales in Q3 2026?",     # quarter
    "Who grows pineapple?",                    # 'apple' inside another word
])
def test_questions_we_cannot_filter(question):
    with pytest.raises(QueryError):
        choose_filters(question, REPORTS)
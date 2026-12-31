"""Read the question and choose the filters, using simple rules."""
import csv
import re

from filingproof.config import COMPANY_NAMES, COMPANY_WORDS, MANIFEST


class QueryError(Exception):
    """We cannot choose the filters. The message tells the user what to do."""


def load_annual_reports(path=MANIFEST):
    """{'AAPL': {2026: '2026-09-26', 2025: '2025-09-27'}, ...}"""
    reports = {}
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["form"] == "10-K":
                year = int(row["period_end"][:4])  # fiscal year = year in which it ends
                reports.setdefault(row["ticker"], {})[year] = row["period_end"]
    return reports


def find_companies(question):
    text = question.lower()
    return [ticker for ticker, words in COMPANY_WORDS.items()
            if any(re.search(rf"\b{word}\b", text) for word in words)]


def find_years(question):
    """'between fiscal 2025 and FY2026' -> [2025, 2026]"""
    return sorted({int(y) for y in re.findall(r"(?<!\d)20\d{2}(?!\d)", question)})


def choose_filters(question, reports):
    """Return (filters, note). The note tells the user which report we chose."""
    companies = find_companies(question)
    if not companies:
        raise QueryError(f"Which company? I have: {', '.join(COMPANY_NAMES.values())}.")
    if len(companies) > 1:
        raise QueryError("I can't compare companies yet. Please ask about one at a time.")
    if re.search(r"\bquarter(ly|s)?\b|\bq[1-4]\b", question, re.IGNORECASE):
        raise QueryError("I can't choose a quarter yet. Please use --ticker and --year-end.")

    ticker = companies[0]
    available = reports[ticker]
    years = find_years(question)
    # With two years, take the latest: a 10-K also shows the years before it
    year = max(years) if years else max(available)
    if year not in available:
        raise QueryError(f"I have no {year} annual report for {COMPANY_NAMES[ticker]}. "
                         f"I have: {', '.join(map(str, sorted(available)))}.")

    note = f"{COMPANY_NAMES[ticker]} 10-K, fiscal year ending {available[year]}"
    if not years:
        note += " (no year in your question, so I used the latest)"
    return {"ticker": ticker, "period_end": available[year]}, note
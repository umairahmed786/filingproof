"""FilingProof, step 1: download 10-K and 10-Q filings for 5 companies.

For each company it saves:
  - the latest 5 annual reports (10-K)
  - the quarterly reports (10-Q) of those same 5 fiscal years
  - every reported figure as JSON (XBRL company facts)
and writes data/manifest.csv, one row per filing.

Setup:  pip install requests
Run:    python download_filings.py "Your Name your.email@example.com"
"""
import csv
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import requests

COMPANIES = {  # ticker: SEC company number (CIK), 10 digits
    "AAPL": "0000320193",
    "MSFT": "0000789019",
    "NVDA": "0001045810",
    "AMZN": "0001018724",
    "TSLA": "0001318605",
}
YEARS = 5
DATA = Path("data")

session = requests.Session()


def get(url):
    """Download one URL slowly enough for the SEC limit of 10 requests/second."""
    for attempt in range(3):
        time.sleep(0.2)
        response = session.get(url, timeout=60)
        if response.status_code in (429, 500, 502, 503) and attempt < 2:
            time.sleep(5 * (attempt + 1))
            continue
        response.raise_for_status()
        return response


def to_rows(block):
    """The SEC sends columns (one list per field). Turn them into rows."""
    keys = ["form", "accessionNumber", "filingDate", "reportDate", "primaryDocument"]
    rows = [dict(zip(keys, values)) for values in zip(*(block[k] for k in keys))]
    # Exact match on purpose: this leaves out amendments such as 10-K/A.
    return [r for r in rows if r["form"] in ("10-K", "10-Q") and r["reportDate"]]


def choose_filings(rows, years=YEARS):
    """Latest N annual reports + the quarterly reports of the same fiscal years."""
    rows = sorted(rows, key=lambda r: r["reportDate"], reverse=True)
    annual = [r for r in rows if r["form"] == "10-K"][:years]
    if len(annual) < years:
        return annual, []
    last = annual[0]["reportDate"]
    # The first quarter ends about 9 months before the fiscal year does.
    first = (date.fromisoformat(annual[-1]["reportDate"]) - timedelta(days=330)).isoformat()
    quarterly = [r for r in rows if r["form"] == "10-Q" and first < r["reportDate"] < last]
    return annual, quarterly


def list_filings(cik):
    info = get(f"https://data.sec.gov/submissions/CIK{cik}.json").json()
    rows = to_rows(info["filings"]["recent"])
    # Companies with many filings have older ones in extra files.
    for extra in info["filings"].get("files", []):
        if len(choose_filings(rows, YEARS + 1)[0]) > YEARS:
            break
        rows += to_rows(get(f"https://data.sec.gov/submissions/{extra['name']}").json())
    annual, quarterly = choose_filings(rows)
    return annual + quarterly


def main():
    if len(sys.argv) != 2 or "@" not in sys.argv[1]:
        sys.exit('Usage: python download_filings.py "Your Name your.email@example.com"')
    session.headers["User-Agent"] = sys.argv[1]  # the SEC asks who you are

    manifest = []
    for ticker, cik in COMPANIES.items():
        folder = DATA / "raw" / ticker
        folder.mkdir(parents=True, exist_ok=True)

        facts = folder / "companyfacts.json"
        facts.write_bytes(get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json").content)

        filings = list_filings(cik)
        for f in filings:
            url = (f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/"
                   f"{f['accessionNumber'].replace('-', '')}/{f['primaryDocument']}")
            path = folder / f"{f['form']}_{f['reportDate']}.htm"
            if not path.exists():
                path.write_bytes(get(url).content)
            manifest.append({"ticker": ticker, "form": f["form"], "period_end": f["reportDate"],
                             "filed": f["filingDate"], "accession": f["accessionNumber"],
                             "file": path.as_posix(), "url": url})

        k = sum(f["form"] == "10-K" for f in filings)
        q = len(filings) - k
        ok = k == YEARS and q == YEARS * 3
        print(f"{ticker}: {k} annual, {q} quarterly  {'OK' if ok else '<-- CHECK THIS ONE'}")

    with open(DATA / "manifest.csv", "w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=manifest[0].keys())
        writer.writeheader()
        writer.writerows(manifest)
    print(f"\nTotal: {len(manifest)} filings. List saved in data/manifest.csv")


if __name__ == "__main__":
    main()
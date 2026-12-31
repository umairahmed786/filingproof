"""Ask a question and get an answer with sources.

python scripts/ask.py "Why did Apple's sales in China grow in 2026?"
python scripts/ask.py "Why did sales grow?" --ticker AAPL --year-end 2026-06-27   # choose yourself
"""
import argparse

from filingproof.generation.prompt import cited_numbers
from filingproof.query import QueryError, choose_filters, load_annual_reports
from filingproof.rag import answer_question
from filingproof.retrieval.vector_store import connect


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--ticker")
    parser.add_argument("--year-end", dest="period_end")
    args = parser.parse_args()

    if args.ticker or args.period_end:
        filters = {"ticker": args.ticker, "period_end": args.period_end}
        note = "filters chosen by you"
    else:
        try:
            filters, note = choose_filters(args.question, load_annual_reports())
        except QueryError as problem:
            raise SystemExit(str(problem))

    print(f"\nSearching: {note}")
    answer, chunks = answer_question(connect(), args.question, **filters)
    print(f"\n{answer}\n")

    cited = cited_numbers(answer)
    for number, chunk in enumerate(chunks, start=1):
        if number in cited:
            print(f"[{number}] {chunk['chunk_id']}\n    {chunk['url']}")
    if invented := sorted(n for n in cited if n > len(chunks) or n < 1):
        print(f"WARNING: the answer cites sources that do not exist: {invented}")


if __name__ == "__main__":
    main()
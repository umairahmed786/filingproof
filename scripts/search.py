"""Ask a question and see which chunks come back.

python scripts/search.py "Why did sales in China grow?" --ticker AAPL --year-end 2026-09-26
"""
import argparse

from filingproof.retrieval.embedding import embed_question
from filingproof.retrieval.vector_store import connect, search


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--ticker")
    parser.add_argument("--form")
    parser.add_argument("--year-end", dest="period_end")
    parser.add_argument("--section")
    parser.add_argument("--limit", type=int, default=5)
    args = vars(parser.parse_args())

    vector = embed_question(args.pop("question"))
    for score, chunk in search(connect(), vector, **args):
        print(f"\n{score:.3f}  {chunk['chunk_id']}")
        print(chunk["text"][:300])


if __name__ == "__main__":
    main()
"""Measure the search on evaluation/questions.jsonl.

python scripts/evaluate.py --name V0
python scripts/evaluate.py --name V0_no_filter --no-filter
"""
import argparse
import json
from pathlib import Path

from filingproof.config import PROCESSED
from filingproof.evaluation import find_rank, hit_at, mrr
from filingproof.retrieval.embedding import embed_question
from filingproof.retrieval.vector_store import connect, search

QUESTIONS = Path("evaluation/questions.jsonl")
RESULTS = Path("evaluation/results")
TOP = 10


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True, help="name of this version, such as V0")
    parser.add_argument("--no-filter", action="store_true")
    args = parser.parse_args()

    questions = load_jsonl(QUESTIONS)
    all_chunks = load_jsonl(PROCESSED / "chunks.jsonl")
    client = connect()
    rows = []

    for q in questions:
        report = {"ticker": q["ticker"], "period_end": q["period_end"]}
        own = [c for c in all_chunks if all(c[k] == v for k, v in report.items())]
        if find_rank(q["evidence"], own) is None:
            raise SystemExit(f"Fix this question, its evidence is in no chunk:\n{q['question']}")

        filters = {} if args.no_filter else report
        found = [chunk for _, chunk in search(client, embed_question(q["question"]), TOP, **filters)]
        # The evidence must come from the right report, not from another year
        right = [c if all(c[k] == v for k, v in report.items()) else {"text": ""} for c in found]
        rank = find_rank(q["evidence"], right)
        rows.append({"question": q["question"], "rank": rank, "top": [c["chunk_id"] for c in found]})
        print(f"{'rank ' + str(rank) if rank else 'NOT FOUND':<10} {q['ticker']}  {q['question']}")

    ranks = [r["rank"] for r in rows]
    scores = {"questions": len(ranks), "hit@1": hit_at(ranks, 1), "hit@5": hit_at(ranks, 5),
              "hit@10": hit_at(ranks, 10), "mrr": mrr(ranks)}
    print(f"\n{args.name}: " + "  ".join(f"{k} {v:.2f}" if k != "questions" else f"{v} questions"
                                        for k, v in scores.items()))

    RESULTS.mkdir(parents=True, exist_ok=True)
    with open(RESULTS / f"{args.name}.json", "w", encoding="utf-8") as f:
        json.dump({"scores": scores, "details": rows}, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
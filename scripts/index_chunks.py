"""Embed the chunks and store them in Qdrant.

Try a few first:  python scripts/index_chunks.py --limit 200
Then all:         python scripts/index_chunks.py --recreate
"""
import argparse
import json
import time

from filingproof.config import BATCH_SIZE, COLLECTION, PROCESSED
from filingproof.retrieval.embedding import embed_texts
from filingproof.retrieval.vector_store import connect, create_collection, save_chunks


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, help="only index the first N chunks")
    parser.add_argument("--recreate", action="store_true", help="delete the old index first")
    args = parser.parse_args()

    with open(PROCESSED / "chunks.jsonl", encoding="utf-8") as f:
        chunks = [json.loads(line) for line in f][: args.limit]

    client = connect()
    create_collection(client, recreate=args.recreate)

    start = time.time()
    for i in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[i : i + BATCH_SIZE]
        save_chunks(client, batch, embed_texts([c["text"] for c in batch]))
        done = i + len(batch)
        left = (time.time() - start) / done * (len(chunks) - done)
        print(f"\r{done}/{len(chunks)} chunks, about {left / 60:.1f} min left   ", end="", flush=True)

    print(f"\nChunks in Qdrant: {client.count(COLLECTION).count}")


if __name__ == "__main__":
    main()
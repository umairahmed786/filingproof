"""Turn every downloaded report into sections, then chunks.

Run from the repo root:  python scripts/build_chunks.py
"""
import csv
import json
from dataclasses import asdict
from pathlib import Path

from filingproof.config import MANIFEST, PROCESSED, REQUIRED
from filingproof.ingestion.chunking import chunk_section, count_tokens
from filingproof.ingestion.parsing import parse_html
from filingproof.ingestion.sections import split_sections


def main():
    PROCESSED.mkdir(parents=True, exist_ok=True)
    with open(MANIFEST, encoding="utf-8") as f:
        reports = list(csv.DictReader(f))

    total, longest, warnings = 0, 0, 0
    with (open(PROCESSED / "sections.jsonl", "w", encoding="utf-8") as sections_file,
          open(PROCESSED / "chunks.jsonl", "w", encoding="utf-8") as chunks_file):
        for report in reports:
            sections = split_sections(parse_html(Path(report["file"]).read_bytes()), report["form"])
            info = {k: report[k] for k in ("ticker", "form", "period_end", "filed", "url")}
            made = 0

            for name, blocks in sections.items():
                record = {**info, "section": name, "blocks": [asdict(b) for b in blocks]}
                sections_file.write(json.dumps(record, ensure_ascii=False) + "\n")

                for n, (text, is_table) in enumerate(chunk_section(blocks)):
                    tokens = count_tokens(text)
                    longest = max(longest, tokens)
                    chunk = {
                        "chunk_id": f"{info['ticker']}_{info['form']}_{info['period_end']}_{name}_{n:03d}",
                        **info, "section": name, "is_table": is_table,
                        "tokens": tokens, "text": text,
                    }
                    chunks_file.write(json.dumps(chunk, ensure_ascii=False) + "\n")
                    made += 1

            missing = [s for s in REQUIRED[report["form"]] if s not in sections]
            warnings += bool(missing)
            total += made
            print(f"{info['ticker']} {info['form']} {info['period_end']}: {made} chunks",
                  f"  <-- MISSING {missing}" if missing else "")

    print(f"\n{len(reports)} reports, {total} chunks, longest {longest} tokens, "
          f"{warnings} reports with missing sections")


if __name__ == "__main__":
    main()
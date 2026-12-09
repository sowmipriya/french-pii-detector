"""Annotate person names in crawled sentences with an existing French NER model.

Usage:
    python scripts/annotate_crawl.py

Reads data/crawl/wikipedia_fr.jsonl, writes data/crawl/wikipedia_fr.annotated.jsonl
with {"text", "spans": [[start, end, "PERSON"], ...], "source"}.
Only confident PER predictions are kept. Sentences with an uncertain PER
prediction are dropped instead of risking a wrong label.
"""

from __future__ import annotations

import json
from pathlib import Path

import torch
from transformers import pipeline

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "data" / "crawl" / "wikipedia_fr.jsonl"
OUT = ROOT / "data" / "crawl" / "wikipedia_fr.annotated.jsonl"
KEEP, DROP_BELOW = 0.95, 0.60


def main() -> None:
    rows = [json.loads(l) for l in IN.open()]
    device = "mps" if torch.backends.mps.is_available() else -1
    ner = pipeline("token-classification", model="Jean-Baptiste/camembert-ner",
                   aggregation_strategy="simple", device=device)
    kept = dropped = n_spans = 0
    with OUT.open("w") as f:
        for i in range(0, len(rows), 64):
            batch = rows[i:i + 64]
            for row, ents in zip(batch, ner([r["text"] for r in batch], batch_size=64)):
                pers = [e for e in ents if e["entity_group"] == "PER"]
                if any(DROP_BELOW <= e["score"] < KEEP for e in pers):
                    dropped += 1
                    continue
                spans = []
                for e in pers:
                    if e["score"] < KEEP:
                        continue
                    s, t = e["start"], e["end"]
                    text = row["text"]
                    while s < t and text[s] in " ,.;:«»\"'(":
                        s += 1
                    while t > s and text[t - 1] in " ,.;:«»\"')":
                        t -= 1
                    if t - s >= 2:
                        spans.append([s, t, "PERSON"])
                n_spans += len(spans)
                f.write(json.dumps({"text": row["text"], "spans": spans, "source": row["source"]},
                                   ensure_ascii=False) + "\n")
                kept += 1
            if (i // 64) % 40 == 0:
                print(f"{i + len(batch)}/{len(rows)}", flush=True)
    print(f"kept {kept}, dropped {dropped} uncertain, {n_spans} PERSON spans -> {OUT}")


if __name__ == "__main__":
    main()

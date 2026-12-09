"""Crawl real French sentences from French Wikipedia (CC BY-SA 4.0).

Usage:
    python scripts/crawl_wikipedia.py --n 15000

Writes data/crawl/wikipedia_fr.jsonl with {"text", "source"}.
Sentences that mention a birth date or contain phone-like or ID-like numbers
are dropped, so the later automatic annotation stays consistent.
"""

from __future__ import annotations

import argparse
import json
import random
import re
from pathlib import Path

from datasets import load_dataset

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "crawl" / "wikipedia_fr.jsonl"

SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-ZÀ-Ý«\"])")
SKIP = re.compile(
    r"\b(née?s?|naissance|naît|naquit|décès|mort le|morte le)\b"  # birth/death dates of people
    r"|\d{5,}|\d{2}[ .]\d{2}[ .]\d{2}[ .]\d{2}"                    # long numbers / phone-like
    r"|@|https?://|\||==|\{|\}",                                   # markup, links, emails
    re.IGNORECASE,
)


def sentences(text: str):
    for para in text.split("\n"):
        para = para.strip()
        if len(para) < 60 or para.startswith(("Catégorie", "Portail", "Notes", "Références")):
            continue
        for s in SENT_SPLIT.split(para):
            s = s.strip()
            if 40 <= len(s) <= 320 and s[-1] in ".!?" and not SKIP.search(s):
                yield s


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=15000)
    ap.add_argument("--per-article", type=int, default=3)
    ap.add_argument("--seed", type=int, default=13)
    a = ap.parse_args()
    random.seed(a.seed)

    ds = load_dataset("wikimedia/wikipedia", "20231101.fr", split="train", streaming=True)
    ds = ds.shuffle(seed=a.seed, buffer_size=5000)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    seen, n, articles = set(), 0, 0
    with OUT.open("w") as f:
        for art in ds:
            articles += 1
            cands = list(sentences(art["text"]))
            random.shuffle(cands)
            for s in cands[: a.per_article]:
                if s in seen:
                    continue
                seen.add(s)
                f.write(json.dumps({"text": s, "source": f"wikipedia:{art['title']}"}, ensure_ascii=False) + "\n")
                n += 1
            if articles % 1000 == 0:
                print(f"{articles} articles, {n} sentences", flush=True)
            if n >= a.n:
                break
    print(f"Wrote {n} sentences from {articles} articles to {OUT}")


if __name__ == "__main__":
    main()

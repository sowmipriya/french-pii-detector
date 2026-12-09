"""Build the train/validation/test sets.

Usage:
    python scripts/build_dataset.py

Combines:
  * crawled French Wikipedia sentences with automatically annotated person names
    (data/crawl/wikipedia_fr.annotated.jsonl), split by article;
  * synthetic business messages (emails, tickets, forms, chats, LLM prompts) with
    fake PII inserted at known positions, so every label is exact.

Every 5th message fragment is held out for the test set, so test messages use
wording the model never saw in training.
Writes data/processed/{train,validation,test}.jsonl with {"text", "spans", "source"}.
"""

from __future__ import annotations

import collections
import hashlib
import json
import random
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pii import generators as g  # noqa: E402
from pii.templates import BODIES, CLOSINGS, FORMS, GREETINGS, PROMPTS  # noqa: E402

CRAWL = ROOT / "data" / "crawl" / "wikipedia_fr.annotated.jsonl"
OUT = ROOT / "data" / "processed"
SLOT = re.compile(r"\{(\w+)\}")
COMPANIES = ["Boulangerie Martin", "Groupe Leclerc", "AXA France", "SNCF", "Orange", "Crédit Agricole",
             "BNPAFRPPXXX", "SOGEFRPP", "Cabinet Durand & Associés", "TechSolutions SAS", "Mairie de Lyon",
             "La Poste", "Decathlon", "Free Mobile", "EDF", "Doctolib", "CPAM", "Pôle emploi"]


PII_SLOTS = ["PERSON", "ADDRESS", "PHONE", "EMAIL", "IBAN", "NIR", "SIREN", "SIRET", "PASSPORT", "ID_CARD", "DOB"]


def split_pool(items: list[str]) -> tuple[list[str], list[str]]:
    """Hold out every 5th fragment; the bare "{MESSAGE}" wrapper is shared by both."""
    shared = [x for x in items if x == "{MESSAGE}"]
    rest = [x for x in items if x != "{MESSAGE}"]
    train = [x for i, x in enumerate(rest) if i % 5 != 2]
    test = [x for i, x in enumerate(rest) if i % 5 == 2]
    return train + shared, test + shared


def ensure_test_coverage(train: list[str], test: list[str]) -> None:
    """Move one train body into test for any PII type the test bodies lack."""
    for slot in PII_SLOTS:
        if not any("{" + slot + "}" in t for t in test):
            cands = [t for t in train if "{" + slot + "}" in t]
            assert len(cands) > 1, slot
            test.append(cands[-1])
            train.remove(cands[-1])


class Message:
    """Pieces of text, some of them labelled spans."""

    def __init__(self) -> None:
        self.pieces: list[tuple[str, str | None]] = []

    def add(self, text: str, label: str | None = None) -> None:
        self.pieces.append((text, label))

    def extend(self, other: "Message") -> None:
        self.pieces.extend(other.pieces)

    def build(self) -> tuple[str, list[list]]:
        text, spans = "", []
        for t, lab in self.pieces:
            if lab and t:
                spans.append([len(text), len(text) + len(t), lab])
            text += t
        return text, spans


def render(template: str, ctx: dict, inner: Message | None = None) -> Message:
    m, pos = Message(), 0
    for mt in SLOT.finditer(template):
        m.add(template[pos:mt.start()])
        slot = mt.group(1)
        if slot == "MESSAGE":
            m.extend(inner)
        else:
            value, label = ctx[slot]()
            m.add(value, label)
        pos = mt.end()
    m.add(template[pos:])
    return m


def make_ctx() -> dict:
    p1, p2 = g.person(), g.person()
    first_email = random.random() < 0.6
    return {
        "PERSON": lambda: (p1[0], "PERSON"),
        "PERSON2": lambda: (p2[0], "PERSON"),
        "FIRST": lambda: (p1[1], "PERSON"),
        "LAST": lambda: (p1[2], "PERSON"),
        "LAST2": lambda: (p2[2], "PERSON"),
        "ADDRESS": lambda: (g.address(), "ADDRESS"),
        "PHONE": lambda: (g.phone(), "PHONE"),
        "EMAIL": lambda: (g.email(p1[1], p1[2]) if first_email else g.email(), "EMAIL"),
        "IBAN": lambda: (g.iban(), "IBAN"),
        "NIR": lambda: (g.nir(), "NIR"),
        "SIREN": lambda: (g.siren(), "SIREN"),
        "SIRET": lambda: (g.siret(), "SIRET"),
        "PASSPORT": lambda: (g.passport(), "PASSPORT"),
        "ID_CARD": lambda: (g.id_card(), "ID_CARD"),
        "DOB": lambda: (g.date(birth=True), "DATE_OF_BIRTH"),
        "CITY": lambda: (random.choice(g.CITIES)[1], None),
        "ORDER": lambda: (g.order_number(), None),
        "AMOUNT": lambda: (g.amount(), None),
        "DATE": lambda: (g.plain_date(), None),
        "TIME": lambda: (g.time_str(), None),
        "COMPANY": lambda: (random.choice(COMPANIES), None),
    }


def _strip_accents_same_length(text: str) -> str:
    out = []
    for ch in text:
        base = unicodedata.normalize("NFKD", ch)[0]
        out.append(base if len(base) == 1 else ch)
    return "".join(out)


def synth_message(pools: dict) -> dict:
    ctx = make_ctx()
    r = random.random()
    if r < 0.18:
        msg = render(random.choice(pools["forms"]), ctx)
    else:
        sep = "\n\n" if random.random() < 0.6 else (" " if random.random() < 0.5 else "\n")
        parts = []
        if random.random() < 0.75:
            parts.append(random.choice(pools["greetings"]))
        parts += random.sample(pools["bodies"], k=random.choice([1, 1, 2, 2, 3]))
        if random.random() < 0.7:
            parts.append(random.choice(pools["closings"]))
        msg = render(sep.join(p for p in parts if p), ctx)
    msg = render(random.choice(pools["prompts"]), ctx, inner=msg)
    text, spans = msg.build()
    if random.random() < 0.10:  # SMS style: no accents, lowercase
        text = _strip_accents_same_length(text).lower()
    return {"text": text, "spans": spans, "source": "synthetic"}


def wiki_split(source: str) -> str:
    h = int(hashlib.md5(source.encode()).hexdigest(), 16) % 100
    return "test" if h < 8 else "validation" if h < 14 else "train"


def main() -> None:
    random.seed(7)
    pools = {}
    for name, items in [("bodies", BODIES), ("forms", FORMS), ("greetings", GREETINGS),
                        ("closings", CLOSINGS), ("prompts", PROMPTS)]:
        tr, te = split_pool(items)
        if name == "bodies":
            ensure_test_coverage(tr, te)
        pools[("train", name)], pools[("test", name)] = tr, te

    def pool(split):
        k = "test" if split == "test" else "train"
        return {n: pools[(k, n)] for n in ["bodies", "forms", "greetings", "closings", "prompts"]}

    data = {"train": [], "validation": [], "test": []}
    for split, n in [("train", 22000), ("validation", 1500), ("test", 2500)]:
        p = pool(split)
        data[split] += [synth_message(p) for _ in range(n)]

    for row in map(json.loads, CRAWL.open()):
        data[wiki_split(row["source"])].append(row)

    OUT.mkdir(parents=True, exist_ok=True)
    for split, rows in data.items():
        random.shuffle(rows)
        with (OUT / f"{split}.jsonl").open("w") as f:
            for r in rows:
                for s, e, _ in r["spans"]:
                    assert r["text"][s:e].strip() == r["text"][s:e] and e > s, (r["text"][s:e], r)
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        counts = collections.Counter(lab for r in rows for _, _, lab in r["spans"])
        src = collections.Counter(r["source"].split(":")[0] for r in rows)
        print(f"{split:<10} {len(rows):>6} rows {dict(src)}\n           {dict(sorted(counts.items()))}")


if __name__ == "__main__":
    main()

"""Fine-tune a French encoder for PII token classification.

Usage:
    python scripts/train.py [--model almanach/camembert-base] [--epochs 3]

Reads data/processed/{train,validation}.jsonl, writes the best model to outputs/french-pii-detector.
Runs on CUDA, Apple Silicon (mps) or CPU.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from datasets import Dataset
from transformers import (AutoModelForTokenClassification, AutoTokenizer, DataCollatorForTokenClassification,
                          Trainer, TrainingArguments)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pii.labels import ID2LABEL, LABEL2ID, LABELS  # noqa: E402

DATA = ROOT / "data" / "processed"


def load(split: str) -> list[dict]:
    return [json.loads(l) for l in (DATA / f"{split}.jsonl").open()]


def encode(tok, rows: list[dict], max_len: int) -> Dataset:
    enc = tok([r["text"] for r in rows], truncation=True, max_length=max_len, return_offsets_mapping=True)
    all_labels = []
    for row, offsets in zip(rows, enc["offset_mapping"]):
        labels, text = [], row["text"]
        spans = sorted(row["spans"])
        seen = set()
        for s, e in offsets:
            if e <= s:
                labels.append(-100)
                continue
            while s < e and text[s].isspace():
                s += 1
            lab = "O"
            for i, (ss, se, ent) in enumerate(spans):
                if s < se and ss < e:
                    lab = f"{'I' if i in seen else 'B'}-{ent}"
                    seen.add(i)
                    break
            labels.append(LABEL2ID[lab])
        all_labels.append(labels)
    enc.pop("offset_mapping")
    enc["labels"] = all_labels
    return Dataset.from_dict(dict(enc))


def compute_metrics(p):
    preds = p.predictions.argmax(-1)
    mask = p.label_ids != -100
    y, yhat = p.label_ids[mask], preds[mask]
    pos = y != 0
    tp = int(((y == yhat) & pos).sum())
    prec = tp / max(int((yhat != 0).sum()), 1)
    rec = tp / max(int(pos.sum()), 1)
    return {"token_precision": prec, "token_recall": rec,
            "token_f1": 2 * prec * rec / max(prec + rec, 1e-9), "token_acc": float((y == yhat).mean())}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="almanach/camembert-base")
    ap.add_argument("--out", default=str(ROOT / "outputs" / "french-pii-detector"))
    ap.add_argument("--epochs", type=float, default=3)
    ap.add_argument("--lr", type=float, default=5e-5)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--max-len", type=int, default=256)
    ap.add_argument("--limit", type=int, default=None, help="use only N training rows (smoke test)")
    a = ap.parse_args()

    tok = AutoTokenizer.from_pretrained(a.model)
    train_rows = load("train")[: a.limit] if a.limit else load("train")
    train_ds, val_ds = encode(tok, train_rows, a.max_len), encode(tok, load("validation"), a.max_len)
    print(f"train {len(train_ds)} | validation {len(val_ds)} | labels {len(LABELS)}")

    model = AutoModelForTokenClassification.from_pretrained(
        a.model, num_labels=len(LABELS), id2label=ID2LABEL, label2id=LABEL2ID)
    args = TrainingArguments(
        output_dir=a.out + "-ckpt",
        num_train_epochs=a.epochs,
        learning_rate=a.lr,
        per_device_train_batch_size=a.batch,
        per_device_eval_batch_size=32,
        warmup_steps=0.06,  # a float below 1 is a fraction of total steps
        weight_decay=0.01,
        lr_scheduler_type="linear",
        eval_strategy="steps",
        eval_steps=500,
        save_strategy="steps",
        save_steps=500,
        save_total_limit=2,
        load_best_model_at_end=True,
        metric_for_best_model="token_f1",
        logging_steps=50,
        dataloader_num_workers=0,
        report_to="none",
        seed=42,
    )
    trainer = Trainer(model=model, args=args, train_dataset=train_ds, eval_dataset=val_ds,
                      data_collator=DataCollatorForTokenClassification(tok), compute_metrics=compute_metrics)
    trainer.train()
    print(trainer.evaluate())
    trainer.save_model(a.out)
    tok.save_pretrained(a.out)
    print(f"Saved to {a.out}")


if __name__ == "__main__":
    main()

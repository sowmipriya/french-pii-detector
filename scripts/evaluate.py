"""Span-level evaluation (exact start, end and label must match).

Usage:
    python scripts/evaluate.py --model outputs/french-pii-detector [--json results.json]

Scores three sets: the held-out synthetic messages, held-out Wikipedia sentences,
and the hand-written cases in eval/gold_cases.py. Each is scored with the model
alone and with the model plus the checksum-validated rule layer.
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval.gold_cases import CASES  # noqa: E402
from pii.detector import PIIDetector  # noqa: E402
from pii.labels import ENTITIES  # noqa: E402


def gold_rows() -> list[dict]:
    rows = []
    for text, ents in CASES:
        spans, pos = [], 0
        for s, lab in ents:
            i = text.find(s, pos)
            spans.append([i, i + len(s), lab])
            pos = i + len(s)
        rows.append({"text": text, "spans": spans})
    return rows


def score(det: PIIDetector, rows: list[dict], use_rules: bool) -> dict:
    det.use_rules = use_rules
    tp, fp, fn = collections.Counter(), collections.Counter(), collections.Counter()
    errors = []
    for r in rows:
        gold = {(s, e, l) for s, e, l in r["spans"]}
        pred = {(p["start"], p["end"], p["label"]) for p in det.detect(r["text"])}
        for _, _, l in gold & pred:
            tp[l] += 1
        for _, _, l in pred - gold:
            fp[l] += 1
        for _, _, l in gold - pred:
            fn[l] += 1
        if gold != pred and len(errors) < 15:
            errors.append({"text": r["text"][:200],
                           "missed": [r["text"][s:e] + f" ({l})" for s, e, l in sorted(gold - pred)],
                           "extra": [r["text"][s:e] + f" ({l})" for s, e, l in sorted(pred - gold)]})
    per = {}
    for l in ENTITIES + ["ALL"]:
        t = sum(tp.values()) if l == "ALL" else tp[l]
        p_ = t + (sum(fp.values()) if l == "ALL" else fp[l])
        g = t + (sum(fn.values()) if l == "ALL" else fn[l])
        if g == 0 and p_ == 0:
            continue
        prec, rec = t / p_ if p_ else 0.0, t / g if g else 0.0
        per[l] = {"precision": round(prec, 3), "recall": round(rec, 3),
                  "f1": round(2 * prec * rec / (prec + rec), 3) if prec + rec else 0.0, "support": g}
    return {"per_label": per, "errors": errors}


def table(name: str, res: dict) -> None:
    print(f"\n=== {name} ===\n{'label':<15}{'P':>7}{'R':>7}{'F1':>7}{'n':>7}")
    for l, m in res["per_label"].items():
        print(f"{l:<15}{m['precision']:>7.3f}{m['recall']:>7.3f}{m['f1']:>7.3f}{m['support']:>7}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=str(ROOT / "outputs" / "french-pii-detector"))
    ap.add_argument("--json")
    ap.add_argument("--show-errors", action="store_true")
    a = ap.parse_args()
    det = PIIDetector(a.model)
    test = [json.loads(l) for l in (ROOT / "data" / "processed" / "test.jsonl").open()]
    sets = {
        "synthetic (held-out templates)": [r for r in test if r["source"] == "synthetic"],
        "wikipedia (held-out articles)": [r for r in test if r["source"] != "synthetic"],
        "hand-written cases": gold_rows(),
    }
    results = {}
    for name, rows in sets.items():
        for rules in (False, True):
            key = f"{name} | {'model + rules' if rules else 'model only'}"
            results[key] = score(det, rows, rules)
            table(key, results[key])
            if a.show_errors and rules:
                for e in results[key]["errors"]:
                    print("  ", e)

    cpu = PIIDetector(a.model, device="cpu")
    sample = [r["text"] for r in sets["synthetic (held-out templates)"][:200]]
    t = time.perf_counter()
    for s in sample:
        cpu.detect(s)
    ms = (time.perf_counter() - t) / len(sample) * 1000
    print(f"\nCPU latency: {ms:.1f} ms per message (avg {sum(map(len, sample)) / len(sample):.0f} chars)")
    results["cpu_ms_per_message"] = round(ms, 1)
    if a.json:
        Path(a.json).write_text(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

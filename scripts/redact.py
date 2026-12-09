"""Redact French PII from text before sending it to an LLM.

Usage:
    python scripts/redact.py "Appelez Marie Dupont au 06 12 34 56 78."
    echo "texte..." | python scripts/redact.py --json
    python scripts/redact.py --model outputs/french-pii-detector "..."
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pii.detector import PIIDetector  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("text", nargs="?", help="text to redact (default: read stdin)")
    ap.add_argument("--model", default="Sowmipriya/french-pii-detector")
    ap.add_argument("--json", action="store_true", help="print detected entities as JSON")
    ap.add_argument("--no-rules", action="store_true", help="model only, no checksum rule layer")
    a = ap.parse_args()
    text = a.text if a.text is not None else sys.stdin.read()
    det = PIIDetector(a.model, use_rules=not a.no_rules)
    if a.json:
        print(json.dumps(det.detect(text), ensure_ascii=False, indent=2))
    else:
        print(det.redact(text))


if __name__ == "__main__":
    main()

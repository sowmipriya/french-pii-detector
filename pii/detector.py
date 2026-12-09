"""Detect and redact French PII with the fine-tuned model plus a checksum-validated rule layer.

    from pii.detector import PIIDetector
    det = PIIDetector("Sowmipriya/french-pii-detector")
    det.detect("Appelez Marie Dupont au 06 12 34 56 78.")
    det.redact("Appelez Marie Dupont au 06 12 34 56 78.")
    # 'Appelez [PERSON] au [PHONE].'
"""

from __future__ import annotations

import re

import torch
from transformers import AutoModelForTokenClassification, AutoTokenizer

from .validators import PHONE_RE, iban_ok, nir_ok, siren_ok, siret_ok

EMAIL_RE = re.compile(r"(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[a-zA-Z]{2,}")
IBAN_RE = re.compile(r"\b[A-Za-z]{2}\d{2}(?:[ \-]?[A-Za-z0-9]{4}){2,7}(?:[ \-]?[A-Za-z0-9]{1,3})?\b")
NIR_RE = re.compile(r"\b[12][ ]?\d{2}[ ]?\d{2}[ ]?(?:\d{2}|2[AB])[ ]?\d{3}[ ]?\d{3}[ ]?\d{2}\b")
SIRET_RE = re.compile(r"\b\d{3}[ ]?\d{3}[ ]?\d{3}[ ]?\d{5}\b")
SIREN_RE = re.compile(r"\b\d{3}[ ]?\d{3}[ ]?\d{3}\b")
PASSPORT_RE = re.compile(r"\b\d{2}[A-Z]{2}\d{5}\b")
ID_CARD_RE = re.compile(r"\b(?:\d{4}[ ]?\d{4}[ ]?\d{4}|[A-Z0-9]{9})\b")
TITLE_RE = re.compile(r"^(?:(?:M\.|Mme|Mlle|Mr|Monsieur|Madame|Mademoiselle|Maître|Me|Docteur|Dr|Pr|Professeur)\.?\s+)+",
                      re.IGNORECASE)
PASSPORT_KW = re.compile(r"passeport", re.I)
ID_CARD_KW = re.compile(r"\b(?:cni|carte (?:nationale )?d.identit[ée]|pi[èe]ce d.identit[ée])", re.I)
CHECKED = {"NIR": nir_ok, "IBAN": iban_ok, "SIREN": siren_ok, "SIRET": siret_ok}

RULES = [  # (label, regex, validator, keyword that must appear just before, or None)
    ("EMAIL", EMAIL_RE, None, None),
    ("IBAN", IBAN_RE, iban_ok, None),
    ("NIR", NIR_RE, nir_ok, None),
    ("PHONE", PHONE_RE, None, None),
    ("SIRET", SIRET_RE, siret_ok, re.compile(r"siret", re.I)),
    ("SIREN", SIREN_RE, siren_ok, re.compile(r"siren", re.I)),
    ("PASSPORT", PASSPORT_RE, None, PASSPORT_KW),
    ("ID_CARD", ID_CARD_RE, lambda s: any(c.isdigit() for c in s), ID_CARD_KW),
]


def _overlap(a: dict, b: dict) -> bool:
    return a["start"] < b["end"] and b["start"] < a["end"]


class PIIDetector:
    def __init__(self, model: str, device: str | None = None, use_rules: bool = True,
                 max_length: int = 512, stride: int = 64):
        self.tok = AutoTokenizer.from_pretrained(model)
        self.model = AutoModelForTokenClassification.from_pretrained(model).eval()
        self.device = device or ("cuda" if torch.cuda.is_available()
                                 else "mps" if torch.backends.mps.is_available() else "cpu")
        self.model.to(self.device)
        self.id2label = self.model.config.id2label
        self.use_rules, self.max_length, self.stride = use_rules, max_length, stride

    @torch.no_grad()
    def _token_preds(self, text: str) -> list[tuple[int, int, str, float]]:
        enc = self.tok(text, truncation=True, max_length=self.max_length, stride=self.stride,
                       return_overflowing_tokens=True, return_offsets_mapping=True, padding=True,
                       return_tensors="pt")
        offsets = enc.pop("offset_mapping")
        enc.pop("overflow_to_sample_mapping", None)
        probs = self.model(**{k: v.to(self.device) for k, v in enc.items()}).logits.softmax(-1).cpu()
        best: dict[tuple[int, int], tuple[str, float]] = {}
        for w in range(probs.shape[0]):
            conf, ids = probs[w].max(-1)
            for (s, e), i, c in zip(offsets[w].tolist(), ids.tolist(), conf.tolist()):
                if e <= s:
                    continue
                if (s, e) not in best or c > best[(s, e)][1]:
                    best[(s, e)] = (self.id2label[i], c)
        return sorted((s, e, lab, c) for (s, e), (lab, c) in best.items())

    def _model_spans(self, text: str) -> list[dict]:
        spans, cur = [], None
        for s, e, lab, c in self._token_preds(text):
            while s < e and text[s].isspace():
                s += 1
            if lab == "O":
                cur = None
                continue
            tag, ent = lab.split("-", 1)
            gap = text[cur["end"]:s] if cur else ""
            if cur and cur["label"] == ent and (tag == "I" or s == cur["end"]) and gap.strip() == "":
                cur["end"], cur["_scores"] = e, cur["_scores"] + [c]
            else:
                cur = {"start": s, "end": e, "label": ent, "_scores": [c]}
                spans.append(cur)
        out = []
        for sp in spans:
            seg = text[sp["start"]:sp["end"]]
            trimmed = seg.rstrip(" .,;:!?)»\"'\n")
            if not trimmed:
                continue
            out.append({"start": sp["start"], "end": sp["start"] + len(trimmed), "label": sp["label"],
                        "text": trimmed, "score": round(sum(sp["_scores"]) / len(sp["_scores"]), 4),
                        "source": "model"})
        return out

    @staticmethod
    def _rule_spans(text: str) -> list[dict]:
        out = []
        for label, rx, ok, kw in RULES:
            for m in rx.finditer(text):
                if ok and not ok(m.group(0)):
                    continue
                if kw and not kw.search(text[max(0, m.start() - 40):m.start()]):
                    continue
                cand = {"start": m.start(), "end": m.end(), "label": label, "text": m.group(0),
                        "score": 1.0, "source": "rule"}
                if not any(_overlap(cand, o) for o in out):
                    out.append(cand)
        return out

    @staticmethod
    def _relabel_by_format(text: str, sp: dict) -> dict | None:
        """Checksum-validated types must pass their checksum; otherwise relabel by format or drop."""
        value = sp["text"]
        before = text[max(0, sp["start"] - 40):sp["start"]]
        if sp["label"] in CHECKED and CHECKED[sp["label"]](value):
            return sp
        for label, ok in CHECKED.items():
            if label != sp["label"] and ok(value) and (label not in ("SIREN", "SIRET") or re.search(label, before, re.I)):
                return {**sp, "label": label, "source": "model+rule"}
        if PASSPORT_RE.fullmatch(value):
            return {**sp, "label": "PASSPORT", "source": "model+rule"}
        if ID_CARD_RE.fullmatch(value) and any(c.isdigit() for c in value):
            return {**sp, "label": "ID_CARD", "source": "model+rule"}
        return None

    def _clean(self, text: str, spans: list[dict]) -> list[dict]:
        out = []
        for sp in spans:
            if sp["label"] == "PERSON":
                m = TITLE_RE.match(sp["text"])
                if m and m.end() < len(sp["text"]):
                    sp = {**sp, "start": sp["start"] + m.end(), "text": sp["text"][m.end():]}
            elif sp["label"] in CHECKED or sp["label"] in ("PASSPORT", "ID_CARD"):
                if sp["label"] in ("PASSPORT", "ID_CARD") and not (
                        PASSPORT_RE.fullmatch(sp["text"]) or ID_CARD_RE.fullmatch(sp["text"])):
                    continue
                if sp["label"] in CHECKED or (sp["label"] == "ID_CARD" and PASSPORT_RE.fullmatch(sp["text"])):
                    sp = self._relabel_by_format(text, sp)
                    if sp is None:
                        continue
            elif sp["label"] == "PHONE" and len(re.sub(r"\D", "", sp["text"])) < 9:
                continue
            out.append(sp)
        return out

    def detect(self, text: str) -> list[dict]:
        spans = self._model_spans(text)
        if self.use_rules:
            spans = self._clean(text, spans)
            for r in self._rule_spans(text):
                hits = [m for m in spans if _overlap(r, m)]
                if not hits:
                    spans.append(r)
                elif all(m["label"] != r["label"] for m in hits) and r["label"] in ("IBAN", "NIR", "SIRET", "SIREN", "EMAIL"):
                    spans = [m for m in spans if m not in hits] + [r]  # checksum-validated value wins
                else:
                    for m in hits:  # same label: widen the model span to the validated value
                        if m["label"] == r["label"]:
                            m["start"], m["end"] = min(m["start"], r["start"]), max(m["end"], r["end"])
                            m["text"] = text[m["start"]:m["end"]]
        return sorted(spans, key=lambda x: x["start"])

    def redact(self, text: str, fmt: str = "[{label}]") -> str:
        out, pos = [], 0
        for sp in self.detect(text):
            if sp["start"] < pos:
                continue
            out += [text[pos:sp["start"]], fmt.format(label=sp["label"])]
            pos = sp["end"]
        return "".join(out + [text[pos:]])

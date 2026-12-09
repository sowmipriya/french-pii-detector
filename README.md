# French PII detector (GDPR / RGPD)

This project finds and redacts personal data in French text before it is sent to an LLM.
It combines a fine-tuned CamemBERT token classifier (110M parameters, about 47 ms per message on CPU) with a checksum validation layer.

**Model:** [huggingface.co/Sowmipriya/french-pii-detector](https://huggingface.co/Sowmipriya/french-pii-detector)

```bash
pip install -r requirements.txt
python scripts/redact.py "Bonjour, je suis Claire Fontaine, joignable au 06 12 34 56 78."
# Bonjour, je suis [PERSON], joignable au [PHONE].
```

It detects 11 types: `PERSON`, `ADDRESS`, `PHONE`, `EMAIL`, `IBAN`, `NIR`, `SIREN`, `SIRET`, `PASSPORT`, `ID_CARD` and `DATE_OF_BIRTH`.

## Why

- **Data protection:** companies that send French customer text to LLM APIs must keep personal data out of it under GDPR.
- **Local:** the detector is small and runs on your own servers, so the text never leaves your infrastructure to be checked.
- **French formats:** it is built for French phone numbers, IBANs, the NIR, SIREN/SIRET numbers and French addresses. Identifiers are verified with their real checksums, not just matched by pattern.

## How it was built (no real personal data)

| Step | Script |
|---|---|
| Crawl 15k real French sentences from French Wikipedia (CC BY-SA) | `scripts/crawl_wikipedia.py` |
| Auto-annotate person names with `Jean-Baptiste/camembert-ner`, keeping confident labels only | `scripts/annotate_crawl.py` |
| Generate 22k business messages with fake, checksum-valid PII at known positions, plus hard negatives. 1 in 5 message fragments is held out for testing | `scripts/build_dataset.py`, `pii/templates.py`, `pii/generators.py` |
| Fine-tune `almanach/camembert-base` (3 epochs on an Apple M1 Pro, about 40 min) | `scripts/train.py` |
| Evaluate span-level F1 on unseen phrasings, held-out Wikipedia articles and 40 hand-written messages | `scripts/evaluate.py`, `eval/gold_cases.py` |

## Results (span-level F1, model + checksum layer)

| Test set | F1 |
|---|---|
| Synthetic messages using phrasings never seen in training | 0.977 |
| Real Wikipedia sentences (person names) | 0.915 |
| Hand-written messages | 1.000 |

The model card has the per-type scores and limitations.
The checksum-layer rules were written after looking at test-set errors, so treat these scores as optimistic.

## Reproduce

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
python scripts/crawl_wikipedia.py && python scripts/annotate_crawl.py && python scripts/build_dataset.py
python scripts/train.py && python scripts/evaluate.py
```

## License

The code and the model are released under Apache-2.0.
The training sentences come from French Wikipedia (CC BY-SA 4.0).

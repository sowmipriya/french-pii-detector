"""Entity types and BIO label maps, shared by data building, training and inference."""

ENTITIES = [
    "PERSON",         # first and/or last name of a person
    "ADDRESS",        # postal address (street, postcode, city when part of an address)
    "PHONE",          # French phone number
    "EMAIL",
    "IBAN",
    "NIR",            # numéro de sécurité sociale
    "SIREN",
    "SIRET",
    "PASSPORT",
    "ID_CARD",        # carte nationale d'identité
    "DATE_OF_BIRTH",  # only dates that are someone's birth date
]

LABELS = ["O"] + [f"{p}-{e}" for e in ENTITIES for p in ("B", "I")]
LABEL2ID = {l: i for i, l in enumerate(LABELS)}
ID2LABEL = {i: l for l, i in LABEL2ID.items()}

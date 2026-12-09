"""Checksums and formats for French structured identifiers.

Used to generate valid fake values for training, and at inference time to
confirm model predictions and catch identifiers the model missed.
"""

from __future__ import annotations

import re


def _digits(s: str) -> str:
    return re.sub(r"\D", "", s)


def _compact(s: str) -> str:
    return re.sub(r"[\s.\-]", "", s).upper()


def luhn_ok(number: str) -> bool:
    d = _digits(number)
    if not d:
        return False
    total = 0
    for i, ch in enumerate(reversed(d)):
        n = int(ch)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def luhn_complete(prefix: str) -> str:
    """Append the digit that makes prefix + digit pass Luhn."""
    for c in "0123456789":
        if luhn_ok(prefix + c):
            return prefix + c
    raise AssertionError


def iban_ok(iban: str) -> bool:
    s = _compact(iban)
    if not re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{10,30}", s):
        return False
    rearranged = s[4:] + s[:4]
    return int("".join(str(int(c, 36)) for c in rearranged)) % 97 == 1


def iban_check_digits(country: str, bban: str) -> str:
    rearranged = bban + country + "00"
    n = int("".join(str(int(c, 36)) for c in rearranged.upper()))
    return f"{98 - n % 97:02d}"


def rib_key(bank: str, branch: str, account: str) -> str:
    """French RIB key (clé RIB) for numeric account numbers."""
    n = 89 * int(bank) + 15 * int(branch) + 3 * int(account)
    return f"{97 - n % 97:02d}"


def nir_ok(nir: str) -> bool:
    s = _compact(nir)
    if not re.fullmatch(r"[12]\d{2}(0[1-9]|1[0-2]|[2-9]\d)(\d{2}|2A|2B)\d{6}\d{2}", s):
        return False
    body = s[:13].replace("2A", "19").replace("2B", "18")
    return 97 - int(body) % 97 == int(s[13:])


def nir_key(body13: str) -> str:
    b = body13.replace("2A", "19").replace("2B", "18")
    return f"{97 - int(b) % 97:02d}"


def siren_ok(s: str) -> bool:
    d = _compact(s)
    return bool(re.fullmatch(r"\d{9}", d)) and luhn_ok(d)


def siret_ok(s: str) -> bool:
    d = _compact(s)
    return bool(re.fullmatch(r"\d{14}", d)) and luhn_ok(d)


PHONE_RE = re.compile(
    r"(?<![\w+])(?:(?:\+|00)33[\s.\-]?(?:\(0\)[\s.\-]?)?[1-9]|0[1-9])(?:[\s.\-]?\d{2}){4}(?!\d)"
)


def phone_ok(s: str) -> bool:
    return bool(PHONE_RE.fullmatch(s.strip()))

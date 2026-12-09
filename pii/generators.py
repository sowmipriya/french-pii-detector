"""Fake but realistic French personal data, in the many surface formats seen in real text.

Every structured value is valid: IBANs pass mod-97 with a correct RIB key,
SIREN/SIRET pass Luhn, NIR has a correct key. Nothing here is real data.
"""

from __future__ import annotations

import random
import unicodedata

from faker import Faker

from .validators import iban_check_digits, luhn_complete, nir_key, rib_key

fake = Faker("fr_FR")

EXTRA_FIRST = [
    "Mohamed", "Yasmine", "Karim", "Fatima", "Rayan", "Inès", "Nour", "Amine", "Sofiane", "Leïla",
    "Moussa", "Aïssatou", "Mamadou", "Fatoumata", "Kevin", "Jessica", "Dylan", "Océane", "Enzo",
    "Lina", "Adam", "Jade", "Liam", "Chloé", "Nguyen", "Linh", "Wei", "Mei", "Ioana", "Andrei",
    "Joao", "Ana", "Mehmet", "Elif", "Youssef", "Salomé", "Maël", "Anaïs", "Théo", "Zoé",
]
EXTRA_LAST = [
    "Benali", "Haddad", "Diallo", "Traoré", "Nguyen", "Tran", "Da Silva", "Ferreira", "Pereira",
    "Kaya", "Yilmaz", "Popescu", "Benzema", "Bouzid", "Cissé", "Koné", "Mendy", "Ouedraogo",
    "Le Gall", "Le Goff", "Kerboul", "Etcheverry", "Garcia", "Martinez", "Lopez", "Rossi",
    "Schmitt", "Muller", "Meyer", "Wagner", "Lefebvre", "Leroy", "Moreau", "Fournier", "Girard",
]
CITIES = [
    ("75001", "Paris"), ("75011", "Paris"), ("75015", "Paris"), ("75019", "Paris"), ("13001", "Marseille"),
    ("13008", "Marseille"), ("69003", "Lyon"), ("69007", "Lyon"), ("31000", "Toulouse"), ("06000", "Nice"),
    ("44000", "Nantes"), ("67000", "Strasbourg"), ("34000", "Montpellier"), ("33000", "Bordeaux"),
    ("59000", "Lille"), ("35000", "Rennes"), ("51100", "Reims"), ("83000", "Toulon"), ("38000", "Grenoble"),
    ("21000", "Dijon"), ("49000", "Angers"), ("30000", "Nîmes"), ("63000", "Clermont-Ferrand"),
    ("37000", "Tours"), ("87000", "Limoges"), ("80000", "Amiens"), ("57000", "Metz"), ("25000", "Besançon"),
    ("66000", "Perpignan"), ("45000", "Orléans"), ("76000", "Rouen"), ("14000", "Caen"), ("54000", "Nancy"),
    ("92100", "Boulogne-Billancourt"), ("93200", "Saint-Denis"), ("94300", "Vincennes"),
    ("78000", "Versailles"), ("78300", "Poissy"), ("78100", "Saint-Germain-en-Laye"), ("95000", "Cergy"),
    ("29200", "Brest"), ("64200", "Biarritz"), ("74000", "Annecy"), ("97400", "Saint-Denis"),
    ("20000", "Ajaccio"), ("17000", "La Rochelle"), ("56100", "Lorient"), ("84000", "Avignon"),
]
STREET_TYPES = ["rue", "avenue", "boulevard", "allée", "impasse", "place", "chemin", "route", "quai",
                "cours", "square", "passage", "rue", "rue", "avenue"]
STREET_NAMES = ["de la République", "Victor Hugo", "Jean Jaurès", "des Lilas", "du Général de Gaulle",
                "de la Paix", "Pasteur", "des Écoles", "de la Gare", "du Moulin", "Gambetta", "Voltaire",
                "des Acacias", "de Verdun", "Émile Zola", "du Château", "des Tilleuls", "Saint-Michel",
                "de Paris", "Foch", "du 8 Mai 1945", "des Peupliers", "de la Liberté", "Carnot",
                "Jules Ferry", "des Roses", "de l'Église", "Nationale", "du Stade", "des Vignes"]
BANKS = ["30004", "30003", "30002", "20041", "10107", "10278", "17515", "11315", "16606", "12506",
         "18206", "14445", "13335", "30066", "10096", "40618", "16958"]
EMAIL_DOMAINS = ["gmail.com", "yahoo.fr", "hotmail.fr", "orange.fr", "free.fr", "laposte.net", "sfr.fr",
                 "outlook.fr", "wanadoo.fr", "icloud.com", "protonmail.com", "live.fr"]
COMPANY_DOMAINS = ["entreprise.fr", "groupe-martin.com", "cabinet-avocats.fr", "mairie-lyon.fr",
                   "techsolutions.io", "boulangerie-dupont.fr", "sante-conseil.fr", "assurances-plus.fr"]
MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre",
          "octobre", "novembre", "décembre"]


def _ascii(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().replace(" ", "").replace("'", "")


def first_name() -> str:
    return random.choice(EXTRA_FIRST) if random.random() < 0.25 else fake.first_name()


def last_name() -> str:
    return random.choice(EXTRA_LAST) if random.random() < 0.25 else fake.last_name()


def person() -> tuple[str, str, str]:
    """Returns (surface form, first, last)."""
    f, l = first_name(), last_name()
    r = random.random()
    if r < 0.45:
        s = f"{f} {l}"
    elif r < 0.60:
        s = f"{l.upper()} {f}"
    elif r < 0.70:
        s = f"{f[0]}. {l}"
    elif r < 0.82:
        s = l
    elif r < 0.90:
        s = f
    elif r < 0.95:
        s = f"{f} {l}".lower()
    else:
        s = f"{f} {l.upper()}"
    return s, f, l


def address() -> str:
    num = str(random.choice([random.randint(1, 30), random.randint(1, 250)]))
    if random.random() < 0.1:
        num += random.choice([" bis", " ter", "B"])
    street = f"{num} {random.choice(STREET_TYPES)} {random.choice(STREET_NAMES)}"
    if random.random() < 0.3:
        street = fake.street_address()
    cp, city = random.choice(CITIES) if random.random() < 0.7 else (fake.postcode(), fake.city())
    r = random.random()
    if r < 0.45:
        s = f"{street}, {cp} {city}"
    elif r < 0.60:
        s = f"{street} {cp} {city}"
    elif r < 0.70:
        s = f"{street}, {cp} {city.upper()}"
    elif r < 0.80:
        extra = random.choice(["Bât. B", "Appt 12", "Résidence les Pins", "3e étage", "Escalier A",
                               f"Apt {random.randint(1, 80)}"])
        s = f"{extra}, {street}, {cp} {city}"
    elif r < 0.90:
        s = street
    else:
        s = f"{street}\n{cp} {city}"
    return s.lower() if random.random() < 0.05 else s


def phone() -> str:
    first = random.choice("1234567899") if random.random() < 0.35 else random.choice("67")
    groups = [f"{random.randint(0, 99):02d}" for _ in range(4)]
    r = random.random()
    if r < 0.35:
        return f"0{first} " + " ".join(groups)
    if r < 0.50:
        return f"0{first}" + "".join(groups)
    if r < 0.62:
        return f"0{first}." + ".".join(groups)
    if r < 0.70:
        return f"0{first}-" + "-".join(groups)
    if r < 0.85:
        return f"+33 {first} " + " ".join(groups)
    if r < 0.92:
        return f"+33{first}" + "".join(groups)
    if r < 0.96:
        return f"+33 (0){first} " + " ".join(groups)
    return f"0033 {first} " + " ".join(groups)


def email(f: str | None = None, l: str | None = None) -> str:
    f = _ascii(f or first_name())
    l = _ascii(l or last_name())
    user = random.choice([f"{f}.{l}", f"{f}{l}", f"{f[0]}{l}", f"{f}_{l}", f"{l}.{f}",
                          f"{f}{random.randint(1, 99)}", f"{f}.{l}{random.randint(1, 2005)}"])
    dom = random.choice(EMAIL_DOMAINS if random.random() < 0.75 else COMPANY_DOMAINS)
    return f"{user}@{dom}"


def iban() -> str:
    bank, branch = random.choice(BANKS), f"{random.randint(0, 99999):05d}"
    account = f"{random.randint(0, 10**11 - 1):011d}"
    bban = bank + branch + account + rib_key(bank, branch, account)
    s = "FR" + iban_check_digits("FR", bban) + bban
    r = random.random()
    if r < 0.6:
        return " ".join(s[i:i + 4] for i in range(0, len(s), 4))
    if r < 0.9:
        return s
    if r < 0.95:
        return s.lower()
    return "-".join(s[i:i + 4] for i in range(0, len(s), 4))


def nir() -> str:
    sex = random.choice("12")
    yy = f"{random.randint(0, 99):02d}"
    mm = f"{random.randint(1, 12):02d}"
    dept = random.choice([f"{random.randint(1, 95):02d}"] * 9 + ["2A", "2B"])
    commune, order = f"{random.randint(1, 990):03d}", f"{random.randint(1, 999):03d}"
    body = sex + yy + mm + dept + commune + order
    key = nir_key(body)
    if random.random() < 0.55:
        return f"{sex} {yy} {mm} {dept} {commune} {order} {key}"
    return body + key


def siren() -> str:
    s = luhn_complete(f"{random.randint(10**7, 10**8 - 1)}")
    return f"{s[:3]} {s[3:6]} {s[6:]}" if random.random() < 0.5 else s


def siret() -> str:
    base = luhn_complete(f"{random.randint(10**7, 10**8 - 1)}")
    s = luhn_complete(base + f"{random.randint(1, 9999):04d}")
    return f"{s[:3]} {s[3:6]} {s[6:9]} {s[9:]}" if random.random() < 0.5 else s


def passport() -> str:
    letters = "ABCDEFGHJKLMNPRSTUVWXYZ"
    return f"{random.randint(0, 99):02d}{random.choice(letters)}{random.choice(letters)}{random.randint(0, 99999):05d}"


def id_card() -> str:
    if random.random() < 0.5:  # pre-2021 CNI: 12 digits
        s = f"{random.randint(0, 10**12 - 1):012d}"
        return s if random.random() < 0.7 else f"{s[:4]} {s[4:8]} {s[8:]}"
    chars = "ABCDEFGHJKLMNPRSTUVWXYZ0123456789"  # 2021+ CNI: 9 alphanumerics
    return "".join(random.choice(chars) for _ in range(9))


def date(birth: bool = True) -> str:
    y = random.randint(1935, 2007) if birth else random.randint(2015, 2026)
    m, d = random.randint(1, 12), random.randint(1, 28)
    r = random.random()
    if r < 0.45:
        return f"{d:02d}/{m:02d}/{y}"
    if r < 0.75:
        return f"{d if d > 1 else '1er'} {MONTHS[m - 1]} {y}"
    if r < 0.85:
        return f"{d:02d}-{m:02d}-{y}"
    if r < 0.92:
        return f"{d:02d}.{m:02d}.{y}"
    return f"{y}-{m:02d}-{d:02d}"


# Non-PII look-alikes: numbers and dates the model must learn to leave alone.
def order_number() -> str:
    return random.choice([f"CMD-{random.randint(10**5, 10**7)}", f"{random.randint(10**6, 10**9)}",
                          f"FA{random.randint(2019, 2026)}-{random.randint(100, 99999):05d}",
                          f"#{random.randint(1000, 999999)}", f"REF{random.randint(10**4, 10**8)}"])


def amount() -> str:
    return random.choice([f"{random.randint(5, 5000)} €", f"{random.randint(5, 5000)},{random.randint(0, 99):02d} €",
                          f"{random.randint(1, 99)} {random.randint(100, 999)} euros", f"{random.randint(10, 900)}€"])


def plain_date() -> str:
    return date(birth=False)


def time_str() -> str:
    return random.choice([f"{random.randint(8, 19)}h{random.choice(['', '00', '15', '30', '45'])}",
                          f"{random.randint(8, 19)}:{random.choice(['00', '15', '30', '45'])}"])

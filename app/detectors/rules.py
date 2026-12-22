import re
from app.schemas import Entity

PAN_RE = re.compile(r"\b[A-Z]{3}[PCHFATBLJG][A-Z]\d{4}[A-Z]\b", re.IGNORECASE)
AADHAAR_RE = re.compile(r"(?<!\d)[2-9]\d{3}[ -]?\d{4}[ -]?\d{4}(?!\d)")

_D = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
    [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
    [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
    [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
    [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
    [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
    [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
    [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
    [9, 8, 7, 6, 5, 4, 3, 2, 1, 0],
]
_P = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
    [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
    [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
    [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
    [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
    [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
    [7, 0, 4, 6, 9, 1, 3, 2, 5, 8],
]
_INV = [0, 4, 3, 2, 1, 5, 6, 7, 8, 9]


def detect_pan(text: str) -> list[Entity]:
    return [
        Entity(type="PAN", start=m.start(), end=m.end())
        for m in PAN_RE.finditer(text)
    ]


def verhoeff_validate(number: str) -> bool:
    c = 0
    for i, ch in enumerate(reversed(number)):
        c = _D[c][_P[i % 8][int(ch)]]
    return c == 0


def verhoeff_check_digit(number_without_check: str) -> int:
    c = 0
    for i, ch in enumerate(reversed(number_without_check)):
        c = _D[c][_P[(i + 1) % 8][int(ch)]]
    return _INV[c]


def detect_aadhaar(text: str) -> list[Entity]:
    out = []
    for m in AADHAAR_RE.finditer(text):
        digits = re.sub(r"\D", "", m.group())
        if len(set(digits)) == 1:
            continue
        if not verhoeff_validate(digits):
            continue
        out.append(Entity(type="AADHAAR", start=m.start(), end=m.end()))
    return out
CARD_RE = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")
EMAIL_RE = re.compile(
    r"(?<![\w.+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"
)
PHONE_RE = re.compile(r"(?<!\d)(?:\+91[ -]?|0)?[6-9]\d{4}[ -]?\d{5}(?!\d)")

API_KEY_RES = [
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"ghp_[A-Za-z0-9]{36}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+"),
]


def luhn_validate(number: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(number)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def detect_credit_card(text: str) -> list[Entity]:
    out = []
    for m in CARD_RE.finditer(text):
        digits = re.sub(r"\D", "", m.group())
        if 13 <= len(digits) <= 19 and luhn_validate(digits):
            out.append(Entity(type="CREDIT_CARD", start=m.start(), end=m.end()))
    return out


def detect_email(text: str) -> list[Entity]:
    return [
        Entity(type="EMAIL", start=m.start(), end=m.end())
        for m in EMAIL_RE.finditer(text)
    ]


def detect_phone(text: str) -> list[Entity]:
    return [
        Entity(type="PHONE", start=m.start(), end=m.end())
        for m in PHONE_RE.finditer(text)
    ]


def detect_api_keys(text: str) -> list[Entity]:
    out = []
    for pattern in API_KEY_RES:
        for m in pattern.finditer(text):
            out.append(Entity(type="API_KEY", start=m.start(), end=m.end()))
    return out


def detect_all(text: str) -> list[Entity]:
    ents = []
    for fn in (
        detect_pan,
        detect_aadhaar,
        detect_credit_card,
        detect_email,
        detect_phone,
        detect_api_keys,
    ):
        ents.extend(fn(text))
    return sorted(ents, key=lambda e: e.start)
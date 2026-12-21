import re
from app.schemas import Entity

PAN_RE = re.compile(r"\b[A-Z]{3}[PCHFATBLJG][A-Z]\d{4}[A-Z]\b", re.IGNORECASE)


def detect_pan(text: str) -> list[Entity]:
    return [
        Entity(type="PAN", start=m.start(), end=m.end())
        for m in PAN_RE.finditer(text)
    ]
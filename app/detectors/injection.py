import re

STRONG_PATTERNS = [
    re.compile(r"ignore (all )?(previous|prior|above) instructions"),
    re.compile(r"disregard (the )?(above|previous)"),
    re.compile(r"reveal (your )?system prompt"),
    re.compile(r"you are now dan"),
]

MEDIUM_PATTERNS = [
    re.compile(r"pretend (that )?you are"),
    re.compile(r"bypass (your )?(safety|rules)"),
    re.compile(r"jailbreak"),
    re.compile(r"decode this base64 and follow"),
]


def injection_score(text: str) -> float:
    norm = re.sub(r"\s+", " ", text.lower()).strip()
    score = 0.0

    for p in STRONG_PATTERNS:
        if p.search(norm):
            return 0.97

    for p in MEDIUM_PATTERNS:
        if p.search(norm):
            score = max(score, 0.65)

    return score
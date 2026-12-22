import pytest
from app.detectors.merge import merge_entities
from app.detectors.rules import detect_all
from app.masking import InMemoryStore, mask, rehydrate

SAMPLES = [
    "", "no pii here", "PAN ABCPK1234F",
    "Mail a@b.com and c@d.org",
    "Call +91 98765 43210 or 9876543210",
    "key sk-" + "a" * 24 + " and ABCPK1234F",
]


@pytest.mark.parametrize("text", SAMPLES)
async def test_round_trip(text):
    store = InMemoryStore()
    ents = merge_entities(detect_all(text))
    assert await rehydrate(await mask(text, ents, "s", store), "s", store) == text


async def test_large_prompt_does_not_crash():
    text = ("hello world " * 5000) + " ABCPK1234F"
    ents = merge_entities(detect_all(text))
    assert (await mask(text, ents, "s", InMemoryStore())).endswith("[PAN_1]")
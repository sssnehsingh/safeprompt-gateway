from app.detectors.merge import merge_entities
from app.detectors.rules import detect_all
from app.masking import InMemoryStore, mask, rehydrate


def ents(t):
    return merge_entities(detect_all(t))


async def test_pan_and_email_masked():
    t = "PAN ABCPK1234F mail a@b.com"
    assert await mask(t, ents(t), "s1", InMemoryStore()) == "PAN [PAN_1] mail [EMAIL_1]"


async def test_same_value_reuses_placeholder():
    t = "ABCPK1234F then ABCPK1234F"
    assert await mask(t, ents(t), "s1", InMemoryStore()) == "[PAN_1] then [PAN_1]"


async def test_round_trip():
    t = "Mail a@b.com, PAN ABCPK1234F, again a@b.com"
    store = InMemoryStore()
    masked = await mask(t, ents(t), "s1", store)
    assert "a@b.com" not in masked
    assert await rehydrate(masked, "s1", store) == t


async def test_sessions_are_isolated():
    t = "ABCPK1234F"
    store = InMemoryStore()
    masked = await mask(t, ents(t), "A", store)
    assert await rehydrate(masked, "B", store) == masked     # B cannot restore A's value


async def test_unknown_placeholder_left_alone():
    assert await rehydrate("see [PAN_99]", "s1", InMemoryStore()) == "see [PAN_99]"
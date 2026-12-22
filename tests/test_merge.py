from app.schemas import Entity
from app.detectors.merge import merge_entities


def E(t, s, e):
    return Entity(type=t, start=s, end=e)


def test_longer_span_wins_over_contained_phone():
    out = merge_entities([E("PHONE", 5, 15), E("AADHAAR", 0, 14)])
    assert [e.type for e in out] == ["AADHAAR"]


def test_non_overlapping_all_kept_in_order():
    out = merge_entities([E("PAN", 20, 30), E("EMAIL", 0, 10)])
    assert [e.type for e in out] == ["EMAIL", "PAN"]


def test_same_start_longer_wins():
    out = merge_entities([E("PHONE", 0, 10), E("CREDIT_CARD", 0, 16)])
    assert [e.type for e in out] == ["CREDIT_CARD"]


def test_partial_overlap_longer_replaces_shorter():
    out = merge_entities([E("A", 0, 10), E("B", 5, 20)])
    assert [e.type for e in out] == ["B"]


def test_empty_input():
    assert merge_entities([]) == []
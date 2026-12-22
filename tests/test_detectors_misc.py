from app.detectors.rules import (
    detect_credit_card,
    detect_email,
    detect_phone,
    detect_api_keys,
    detect_all,
    luhn_validate,
)


def span(text, e):
    return text[e.start:e.end]


# ---- Credit card ----
def test_luhn_known_values():
    assert luhn_validate("4111111111111111")
    assert not luhn_validate("4111111111111112")


def test_card_plain_and_spaced():
    t = "pay 4111 1111 1111 1111 now"
    ents = detect_credit_card(t)
    assert len(ents) == 1 and span(t, ents[0]) == "4111 1111 1111 1111"
    assert len(detect_credit_card("4111111111111111")) == 1


def test_card_bad_luhn_rejected():
    assert detect_credit_card("4111111111111112") == []


def test_12_digit_number_is_not_a_card():
    assert detect_credit_card("234567890123") == []


# ---- Email ----
def test_email_found():
    t = "mail me at a.b+tag@example.co.in now"
    ents = detect_email(t)
    assert len(ents) == 1 and span(t, ents[0]) == "a.b+tag@example.co.in"


def test_no_email_without_domain():
    assert detect_email("user@ and @example.com") == []


# ---- Phone ----
def test_phone_formats():
    for p in ["+91 98765 43210", "09876543210", "9876543210"]:
        t = f"call {p} please"
        ents = detect_phone(t)
        assert len(ents) == 1 and span(t, ents[0]) == p


def test_phone_rejects_bad_start_and_long_runs():
    assert detect_phone("12345 67890") == []
    assert detect_phone("98765432101") == []
    assert detect_phone("order 123456789012") == []


# ---- API keys ----
def test_api_keys_found():
    keys = [
        "sk-" + "a" * 24,
        "AKIA" + "A" * 16,
        "ghp_" + "a" * 36,
        "xoxb-" + "1" * 12 + "-" + "a" * 12,
        "eyJ" + "a" * 10 + "." + "b" * 10 + "." + "c" * 10,
    ]
    for k in keys:
        t = f"key={k} end"
        ents = detect_api_keys(t)
        assert len(ents) == 1 and span(t, ents[0]) == k, k
        assert ents[0].type == "API_KEY"


# ---- detect_all ----
def test_detect_all_sorted_and_typed():
    t = "Email a@b.com PAN ABCPK1234F card 4111 1111 1111 1111"
    ents = detect_all(t)
    assert [e.type for e in ents] == ["EMAIL", "PAN", "CREDIT_CARD"]
    assert [e.start for e in ents] == sorted(e.start for e in ents)
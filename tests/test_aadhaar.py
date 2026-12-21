from app.detectors.rules import (
    detect_aadhaar,
    verhoeff_validate,
    verhoeff_check_digit,
)


def make_valid(first11: str) -> str:
    return first11 + str(verhoeff_check_digit(first11))


VALID = make_valid("23456789012")


def test_verhoeff_known_example():
    assert verhoeff_check_digit("236") == 3
    assert verhoeff_validate("2363")
    assert not verhoeff_validate("2364")


def test_valid_plain_number_found():
    text = f"id {VALID} end"
    ents = detect_aadhaar(text)
    assert len(ents) == 1
    assert text[ents[0].start:ents[0].end] == VALID
    assert ents[0].type == "AADHAAR"


def test_valid_with_spaces_keeps_original_offsets():
    spaced = f"{VALID[:4]} {VALID[4:8]} {VALID[8:]}"
    text = f"Aadhaar: {spaced}."
    ents = detect_aadhaar(text)
    assert len(ents) == 1
    assert text[ents[0].start:ents[0].end] == spaced


def test_valid_with_hyphens_found():
    hy = f"{VALID[:4]}-{VALID[4:8]}-{VALID[8:]}"
    assert len(detect_aadhaar(hy)) == 1


def test_bad_checksum_rejected():
    bad = VALID[:-1] + str((int(VALID[-1]) + 1) % 10)
    assert detect_aadhaar(bad) == []


def test_repeated_digits_rejected():
    assert detect_aadhaar("222222222222") == []


def test_starts_with_0_or_1_rejected():
    assert detect_aadhaar(make_valid("12345678901")) == []
    assert detect_aadhaar(make_valid("02345678901")) == []


def test_not_matched_inside_longer_digit_run():
    assert detect_aadhaar("9" + VALID) == []
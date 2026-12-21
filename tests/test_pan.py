from app.detectors.rules import detect_pan


def test_valid_pan_found_with_correct_offsets():
    text = "My PAN is ABCPK1234F ok"
    ents = detect_pan(text)
    assert len(ents) == 1
    e = ents[0]
    assert e.type == "PAN" and text[e.start:e.end] == "ABCPK1234F"


def test_wrong_last_char_rejected():
    assert detect_pan("ABCPK12345") == []


def test_invalid_holder_type_rejected():
    assert detect_pan("ABCXK1234F") == []


def test_pan_inside_longer_word_rejected():
    assert detect_pan("XABCPK1234FX") == []


def test_two_pans_in_one_sentence():
    assert len(detect_pan("ABCPK1234F and XYZCK9876Q")) == 2


def test_lowercase_pan_found():
    assert len(detect_pan("abcpk1234f")) == 1
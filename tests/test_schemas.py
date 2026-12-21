from app.schemas import ChatRequest


def test_chat_request_allows_extra_fields():
    r = ChatRequest(
        model="gpt-4o",
        messages=[{"role": "user", "content": "hi"}],
        temperature=0.2,
    )
    assert r.messages[0].content == "hi"
    assert r.model_dump()["temperature"] == 0.2
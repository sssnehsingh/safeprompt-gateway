import re
import uuid
from contextlib import asynccontextmanager

import redis.exceptions
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import Settings
from app.llm_client import UpstreamClient, UpstreamError
from app.masking import RedisStore
from app.pipeline import GuardrailBlocked, handle_chat, inspect_text
from app.policy import load_policy
from app.schemas import ChatRequest, ScanRequest, ScanResponse

SESSION_RE = re.compile(r"^[A-Za-z0-9_-]{8,64}$")


@asynccontextmanager
async def lifespan(app: FastAPI):
    s = Settings()
    app.state.policy = load_policy(s.policy_path)
    app.state.store = RedisStore(s.redis_url, s.session_ttl_seconds)
    app.state.upstream = UpstreamClient(s.upstream_base_url, s.upstream_api_key)
    yield
    await app.state.upstream.aclose()


app = FastAPI(title="SafePrompt Gateway", lifespan=lifespan)


def _error(status: int, etype: str, message: str, sid: str | None = None):
    headers = {"X-Session-ID": sid} if sid else {}
    return JSONResponse({"error": {"type": etype, "message": message}},
                        status_code=status, headers=headers)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/v1/scan", response_model=ScanResponse)
async def scan(body: ScanRequest):
    ents, score = await inspect_text(body.text)
    return ScanResponse(entities=ents, injection_score=score)


@app.post("/v1/chat/completions")
async def chat_completions(body: ChatRequest, request: Request):
    if body.stream:
        return _error(400, "streaming_not_supported", "Set stream=false.")

    sid = request.headers.get("X-Session-ID") or str(uuid.uuid4())
    if not SESSION_RE.match(sid):
        return _error(400, "invalid_session_id", "Use 8-64 chars: letters, digits, _ or -.")

    st = request.app.state
    try:
        result = await handle_chat(body.model_dump(), sid, st.store, st.upstream, st.policy)
    except GuardrailBlocked as e:
        return _error(400, e.error_type, e.detail or "Request blocked by policy.", sid)
    except UpstreamError:
        return _error(502, "upstream_error", "Upstream model failed.", sid)
    except redis.exceptions.RedisError:                 # fail closed
        return _error(503, "session_store_unavailable", "Cannot protect data right now.", sid)

    return JSONResponse(result.response, headers={"X-Session-ID": sid})
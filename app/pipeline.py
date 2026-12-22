import asyncio
import time
from collections import Counter
from dataclasses import dataclass

from app.detectors.injection import injection_score
from app.detectors.merge import merge_entities
from app.detectors.rules import detect_all
from app.masking import mask, rehydrate


class GuardrailBlocked(Exception):
    def __init__(self, error_type: str, detail: str = ""):
        super().__init__(error_type)
        self.error_type = error_type
        self.detail = detail          # entity TYPE only, never the value


@dataclass
class PipelineResult:
    response: dict
    entity_counts: dict
    max_injection_score: float
    flagged: bool
    timings_ms: dict


async def inspect_text(text: str):
    """The one place to change when ML models arrive (Phase 2)."""
    entities, score = await asyncio.gather(
        asyncio.to_thread(detect_all, text),
        asyncio.to_thread(injection_score, text),
    )
    return merge_entities(entities), score


def _ms(t0: float) -> float:
    return round((time.perf_counter() - t0) * 1000, 2)


async def handle_chat(payload: dict, sid: str, store, upstream, policy) -> PipelineResult:
    timings = {}
    messages = payload["messages"]

    t = time.perf_counter()
    inspected = await asyncio.gather(*(inspect_text(m["content"]) for m in messages))
    timings["inspect"] = _ms(t)

    counts, max_score = Counter(), 0.0
    for m, (ents, score) in zip(messages, inspected):
        if m["role"] == "user":
            max_score = max(max_score, score)
        counts.update(e.type for e in ents)

    if max_score >= policy.block_threshold:
        raise GuardrailBlocked("prompt_injection_detected")
    for ents, _ in inspected:
        for e in ents:
            if policy.action_for(e.type) == "block":
                raise GuardrailBlocked("sensitive_data_blocked", e.type)

    t = time.perf_counter()
    masked = []
    for m, (ents, _) in zip(messages, inspected):          # ALL roles, incl. history
        to_mask = [e for e in ents if policy.action_for(e.type) == "mask"]
        masked.append({**m, "content": await mask(m["content"], to_mask, sid, store)})
    timings["mask"] = _ms(t)

    t = time.perf_counter()
    response = await upstream.chat({**payload, "messages": masked, "stream": False})
    timings["upstream"] = _ms(t)

    t = time.perf_counter()
    for choice in response.get("choices", []):
        msg = choice.get("message") or {}
        if isinstance(msg.get("content"), str):
            msg["content"] = await rehydrate(msg["content"], sid, store)
    timings["rehydrate"] = _ms(t)

    return PipelineResult(
        response=response,
        entity_counts=dict(counts),
        max_injection_score=max_score,
        flagged=policy.flag_threshold <= max_score < policy.block_threshold,
        timings_ms=timings,
    )
import re
from typing import Protocol

import redis.asyncio as redis

from app.schemas import Entity


class Store(Protocol):
    async def get_placeholder(self, sid: str, original: str) -> str | None: ...
    async def new_placeholder(self, sid: str, etype: str, original: str) -> str: ...
    async def get_original(self, sid: str, placeholder: str) -> str | None: ...


class InMemoryStore:
    def __init__(self):
        self.fwd, self.rev, self.count = {}, {}, {}

    async def get_placeholder(self, sid, original):
        return self.fwd.get((sid, original))

    async def new_placeholder(self, sid, etype, original):
        n = self.count.get((sid, etype), 0) + 1
        self.count[(sid, etype)] = n
        ph = f"[{etype}_{n}]"
        self.fwd[(sid, original)] = ph
        self.rev[(sid, ph)] = original
        return ph

    async def get_original(self, sid, placeholder):
        return self.rev.get((sid, placeholder))


class RedisStore:
    def __init__(self, url: str, ttl: int = 3600):
        self.r = redis.from_url(url, decode_responses=True)
        self.ttl = ttl

    async def get_placeholder(self, sid, original):
        return await self.r.hget(f"session:{sid}:fwd", original)

    async def new_placeholder(self, sid, etype, original):
        n = await self.r.hincrby(f"session:{sid}:count", etype, 1)
        ph = f"[{etype}_{n}]"
        pipe = self.r.pipeline()
        pipe.hset(f"session:{sid}:fwd", original, ph)
        pipe.hset(f"session:{sid}:rev", ph, original)
        for k in ("fwd", "rev", "count"):
            pipe.expire(f"session:{sid}:{k}", self.ttl)
        await pipe.execute()
        return ph

    async def get_original(self, sid, placeholder):
        return await self.r.hget(f"session:{sid}:rev", placeholder)


async def mask(text: str, entities: list[Entity], sid: str, store: Store) -> str:
    """Entities must already be merged (non-overlapping)."""
    ents = sorted(entities, key=lambda e: e.start)
    phs = []
    for e in ents:                                   # forward pass: stable numbering
        original = text[e.start:e.end]
        ph = await store.get_placeholder(sid, original)
        if ph is None:
            ph = await store.new_placeholder(sid, e.type, original)
        phs.append(ph)
    out = text
    for e, ph in reversed(list(zip(ents, phs))):     # backward pass: offsets stay valid
        out = out[:e.start] + ph + out[e.end:]
    return out


_PH = re.compile(r"\[[A-Z][A-Z_]*_\d+\]")


async def rehydrate(text: str, sid: str, store: Store) -> str:
    mapping = {}
    for ph in set(_PH.findall(text)):
        original = await store.get_original(sid, ph)
        if original is not None:
            mapping[ph] = original
    # single pass, so a restored value is never re-scanned
    return _PH.sub(lambda m: mapping.get(m.group(0), m.group(0)), text)
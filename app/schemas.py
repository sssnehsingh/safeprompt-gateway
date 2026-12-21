from typing import Literal
from pydantic import BaseModel, ConfigDict


class Entity(BaseModel):
    type: str
    start: int
    end: int
    source: Literal["rule", "ner"] = "rule"
    confidence: float = 1.0


class ScanRequest(BaseModel):
    text: str


class ScanResponse(BaseModel):
    entities: list[Entity]
    injection_score: float


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="allow")
    model: str
    messages: list[ChatMessage]
    stream: bool = False
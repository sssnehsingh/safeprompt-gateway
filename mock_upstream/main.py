import asyncio
import time
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Mock Upstream LLM")


class Message(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: str = "mock-gpt"
    messages: list[Message]


@app.post("/v1/chat/completions")
async def chat_completions(req: ChatCompletionRequest):
    await asyncio.sleep(0.05)  # simulate 50ms upstream LLM latency
    last_msg = req.messages[-1].content if req.messages else ""
    
    print("UPSTREAM RECEIVED:", last_msg)
    return {
        "id": f"chatcmpl-mock-{int(time.time())}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": req.model,
        "choices": [
            {
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": f"You said: {last_msg}",
                },
                "finish_reason": "stop",
            }
        ],
    }
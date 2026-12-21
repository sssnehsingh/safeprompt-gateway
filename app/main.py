from fastapi import FastAPI

app = FastAPI(title="SafePrompt Gateway")


@app.get("/health")
def health():
    return {"status": "ok"}
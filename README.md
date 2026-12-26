# SafePrompt Gateway

An OpenAI-compatible FastAPI security proxy that sits between users and upstream LLMs to detect, mask, and rehydrate sensitive PII per session in Redis—while blocking prompt-injection attacks and failing closed if the session store goes down.

> **Status:** Phase 1 complete (rule-based guardrails, Redis masking, mock upstream, 58 passing tests) + Phase 2 Step 2.1 (200-sample benchmark & rules-only baseline). ML upgrade (NER + injection classifier) in progress.

---

## How It Works

```text
Client
  │  POST /v1/chat/completions  ("My PAN is ABCPK1234F")
  ▼
SafePrompt Gateway (FastAPI :8000)
  ├── 1. Policy & Injection Check (rule-based scoring) ──► 400 prompt_injection_detected
  ├── 2. PII Detection (PAN, Aadhaar, Card, Email, Phone, API Key)
  │      └── Non-overlapping offset merge + API key block ──► 400 sensitive_data_blocked
  ├── 3. Masking via Redis (session-scoped)
  │      └── Saves [PAN_1] -> ABCPK1234F (fail-closed 503 if Redis is down)
  ▼
Upstream LLM (:9000 mock or real OpenAI-compatible API)
  │  Receives: "My PAN is [PAN_1]"  (never sees the raw PAN)
  │  Returns:  "You said: My PAN is [PAN_1]"
  ▼
SafePrompt Gateway
  └── 4. Rehydration via Redis
         └── Restores [PAN_1] -> ABCPK1234F
  ▼
Client
  Receives: "You said: My PAN is ABCPK1234F"
```

### Live Demo (3-Terminal Proof)

**1. Mock Upstream (Port 9000) — Receives only the masked placeholder:**
![Terminal 1 output](docs/terminal1.png)

**2. SafePrompt Gateway (Port 8000) — Processes, masks, and logs the request:**
![Terminal 2 output](docs/terminal2.png)

**3. Client — Receives the rehydrated response:**
![Terminal 3 output](docs/terminal3.png)
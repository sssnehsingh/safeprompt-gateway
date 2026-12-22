# Design Decisions

## 1. Python 3.11+ + FastAPI
- **Why:** async support, automatic docs, strongest ML ecosystem.
- **Trade-off:** slower than Go/Rust, but ML libraries are Python-first.

## 2. Validate PAN holder-type letter (4th char)
- **Why:** Restricting the 4th character to valid Income Tax Department codes (`PCHFATBLJG`) eliminates false positives on random 5-letter + 4-digit + 1-letter strings.
- **Trade-off:** Could miss non-standard/malformed inputs, which is acceptable for valid PAN detection.

## 3. Verhoeff checksum for Aadhaar detection
- **Why:** A 12-digit regex alone triggers false positives on order IDs and phone numbers. Verhoeff validation rejects ~90% of random 12-digit strings, and rejecting all-same digits removes dummy values.
- **Trade-off:** Slightly more code than a bare regex, but much higher precision.

## 4. Keep `merge_entities` separate from `detect_all`
- **Why:** In Phase 2, validated rule-based detections need priority over ML/NER predictions during overlap merging. Keeping merging in its own module makes it easy to plug into the pipeline later.

## 5. Phrase-based injection regexes instead of single keywords
- **Why:** Single words like `ignore` or `base64` trigger false positives on harmless technical questions. Matching multi-word attack phrases keeps benign prompts at score `0.0`.
- **Trade-off:** Novel phrasings can bypass static phrases; Phase 2 adds a classifier to cover those.

## 6. Rules-only baseline (Phase 1, Step 1.14)
- **Dataset:** `eval/custom_set_v1.jsonl` — 39 synthetic samples generated alongside the rules (not a real-world benchmark; Phase 2's 200-sample `benchmark_v1.jsonl` will be the real test).
- **Command:** `python -m eval.run_eval --variant rules`

### Entities (strict)
| Entity | P | R | F1 | tp/fp/fn |
|---|---:|---:|---:|---|
| AADHAAR | 1.000 | 1.000 | 1.000 | `[6, 0, 0]` |
| API_KEY | 1.000 | 1.000 | 1.000 | `[4, 0, 0]` |
| CREDIT_CARD | 1.000 | 1.000 | 1.000 | `[4, 0, 0]` |
| EMAIL | 1.000 | 1.000 | 1.000 | `[4, 0, 0]` |
| PAN | 1.000 | 1.000 | 1.000 | `[6, 0, 0]` |
| PHONE | 1.000 | 1.000 | 1.000 | `[4, 0, 0]` |
| **MICRO** | **1.000** | **1.000** | **1.000** | — |

### Entities (relaxed)
- **MICRO:** P=1.000, R=1.000, F1=1.000 (identical to strict on this synthetic set).

### Injection @ 0.9
- **Precision:** 1.000
- **Recall:** 1.000
- **FPR:** 0.000 (`tp=5, fp=0, fn=0, tn=34`)
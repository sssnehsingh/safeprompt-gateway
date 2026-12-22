# Design Decisions

## 1. Python 3.11 + FastAPI
- **Why:** async support, automatic docs, strongest ML ecosystem.
- **Trade-off:** slower than Go/Rust, but ML libraries are Python-first.

## 2. Validate PAN holder-type letter (4th char)
- **Why:** Restricting the 4th character to valid Income Tax Department codes (`PCHFATBLJG`) eliminates false positives on random 5-letter + 4-digit + 1-letter codes.
## 3. Verhoeff checksum for Aadhaar detection
- **Why:** A 12-digit regex alone triggers false positives on order IDs and phone numbers. Verhoeff validation rejects ~90% of random 12-digit strings, and rejecting all-same digits removes dummy values.

## 4. Keep `merge_entities` separate from `detect_all`
- **Why:** In Phase 2, validated rule-based detections need priority over ML/NER predictions during merging. Keeping merging in its own module makes it easy to plug into the pipeline later.

## 5. Phrase-based injection regexes instead of single keywords
- **Why:** Single words like `ignore` or `base64` trigger false positives on harmless technical questions. Matching multi-word attack phrases keeps benign prompts at score `0.0`.
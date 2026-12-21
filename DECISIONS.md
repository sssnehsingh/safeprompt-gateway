# Design Decisions

## 1. Python 3.11 + FastAPI
- **Why:** async support, automatic docs, strongest ML ecosystem.
- **Trade-off:** slower than Go/Rust, but ML libraries are Python-first.

## 2. Validate PAN holder-type letter (4th char)
- **Why:** Restricting the 4th character to valid Income Tax Department codes (`PCHFATBLJG`) eliminates false positives on random 5-letter + 4-digit + 1-letter codes.
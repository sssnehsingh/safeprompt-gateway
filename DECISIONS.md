# Design Decisions

## 1. Python 3.11 + FastAPI
- **Why:** async support, automatic docs, strongest ML ecosystem.
- **Trade-off:** slower than Go/Rust, but ML libraries are Python-first.

## 2. Validate PAN holder-type letter (4th char)
- **Why:** Restricting the 4th character to valid Income Tax Department codes (`PCHFATBLJG`) eliminates false positives on random 5-letter + 4-digit + 1-letter codes.
## 3. Verhoeff checksum for Aadhaar detection
- **Why:** A 12-digit regex alone triggers false positives on order IDs and phone numbers. Verhoeff validation rejects ~90% of random 12-digit strings, and rejecting all-same digits removes dummy values.
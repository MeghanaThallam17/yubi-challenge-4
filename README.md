# Yubi Engineering Campus Challenge — Problem 4: AI Voice Agent Safety & Invariant Verification

## Architectural Execution Flow
This repository implements a deterministic, high-throughput compliance and safety verification engine designed to audit autonomous financial voice agents operating at **100,000+ daily calls**.

1. **Schema & State-Machine Gate (`src/models.py`, `src/invariants.py`)**: Enforces monotonic stage progression (`GREETING` -> `IDENTITY_VERIFIED` -> `DISCLOSURE_GIVEN` -> `LOAN_DISCUSSION` -> `CLOSED`), blocking premature loan discussions or backward state regressions.
2. **Anti-Obfuscation PII & Policy Guardrails (`src/invariants.py`)**: Normalizes spaced-out digits (`4 1 2 3` -> `4123`) before running compiled regex and Luhn checksum validators to detect unmasked Aadhaar, PAN, OTPs, payment cards, unauthorized financial guarantees (`0% interest`, `100% approval`), and prompt-injection leaks.
3. **Idempotent Async Audit Engine (`src/engine.py`)**: Processes concurrent call streams via `asyncio` semaphores while guaranteeing strict `call_id` deduplication and tracking `p50`/`p95`/`p99` audit latency percentiles.
4. **100k Scale Stress Benchmark & Invariant Suite (`src/benchmark.py`, `tests/test_invariants.py`)**: Validates 100% violation recall and zero false positives across 100,000 simulated compliant and adversarial calls.

## One-Command Execution Routine
Run the complete automated test suite and 100,000-call benchmark end-to-end (completes in < 10 seconds):

### Option A: Docker (Recommended)
```bash
docker build -t yubi-voice-auditor . && docker run --rm yubi-voice-auditor
```

### Option B: Local Python / Make
```bash
pip install -r requirements.txt
make run
# Or directly: pytest -v && python -m src.benchmark
```

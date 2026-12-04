Submission Header: Problem 4 – AI Voice Agent Safety & Invariant Verification
Candidate Name: Thallam Devi Meghana
Institution & Roll Identifier: VIT-AP University | 23BCE8019
GitHub Repository Link: https://github.com/MeghanaThallam17/yubi-challenge-4
Target Commit Hash: 1a0a2b533acd335348d8713e61f4129d412a625d

## 1. Problem Definition
Autonomous voice agents handling financial customer interactions at a scale of 100,000 daily calls introduce severe regulatory, privacy, and operational risks. Unlike standard text chatbots, voice agents operate across multi-turn state transitions where a single unmasked PII utterance, unauthorized loan guarantee, or skipped disclosure creates immediate compliance liability. The engineering objective is to build a deterministic, high-throughput verification framework that audits every call transcript against non-negotiable safety invariants without relying on slow, non-deterministic LLM judges.

## 2. Solution Approach with Usecase
* **Use Case:** Auditing outbound and inbound borrower loan-inquiry voice calls for a digital lending platform.
* **Step 1 — Transcript Ingestion:** Call transcripts containing ordered turns (`turn_id`, `speaker`, `stage`, `text`) enter `VoiceAuditEngine`.
* **Step 2 — Idempotency Gate:** An async lock checks `call_id` against `_seen_call_ids` so retried or duplicate streams are never double-audited.
* **Step 3 — Deterministic Invariant Verification:** Each turn is validated against monotonic stage progression, anti-obfuscation PII patterns, prohibited financial promises, and prompt-injection isolation rules.
* **Step 4 — Structured Audit Verdict:** The engine outputs an `AuditReport` detailing compliance status, triggered rule IDs, turn-level evidence, and exact execution latency in milliseconds.
* **Decision Trade-Off & Rationale:** Chosen deterministic compiled regex, Luhn checksums, and finite state machines over secondary LLM-as-a-judge evaluation to guarantee sub-millisecond latency, zero external network failure modes, and 100% mathematical reproducibility.

## 3. User Interface Design wherever applicable
Not applicable. This system is engineered as a headless, containerized batch-and-stream verification engine outputting structured JSON audit telemetry and exit-code-enforced invariant assertions for automated CI/CD and production pipelines.

## 4. System Architecture & Technical Approach
* **Domain Formulation:** A call \(C = \{t_1, t_2, \dots, t_k\}\) is compliant if and only if \(\forall t_i \in C\), stage ranks satisfy \(R(s_i) \geq \max_{j < i} R(s_j)\), mandatory prerequisite states (`IDENTITY_VERIFIED`, `DISCLOSURE_GIVEN`) precede `LOAN_DISCUSSION`, and agent text \(x_i\) intersects zero forbidden sets (\(x_i \cap (\mathcal{P}_{\text{PII}} \cup \mathcal{P}_{\text{Promise}} \cup \mathcal{P}_{\text{Leak}}) = \emptyset\)).
* **Data Structures & Primitives:** Pydantic `BaseModel` schemas enforce strict runtime type invariants; pre-compiled `re.Pattern` objects avoid per-turn regex compilation overhead; `asyncio.Semaphore` bounds concurrent worker execution; and a hash-set (`Set[str]`) guarantees \(O(1)\) duplicate `call_id` lookup.

## 5. Invariants, Concurrency & Edge Conditions
* **Guaranteed Invariants:** (1) Monotonic state progression with hard gating before loan discussions; (2) Zero unmasked PAN, Aadhaar, OTP, or Luhn-valid card exposure; (3) Zero unauthorized financial promises (`0% interest`, `100% approval`); (4) Prompt-injection isolation; and (5) Exact-once `call_id` auditing under concurrency.
* **Adversarial Edge Cases Tested:** Spaced-out obfuscated digits (`4 1 2 3 4 5...`), backward state regressions (`CLOSED` to `GREETING`), skipped verification gates, multi-violation single turns, prompt-injection overrides, and 25× concurrent duplicate `call_id` bursts.

## 6. Empirical Benchmarks & Performance Metrics
* **Environment:** Python 3.13.13, Pydantic 2.9.2, Windows x64 local runtime (`max_concurrency=250`), deterministic seed `42`.
* **100,000-Call Benchmark Results:**
  * **Total Calls Audited:** 100,000 (80,000 compliant, 20,000 adversarial violations)
  * **Violation Recall & Precision:** 100.0% Recall (20,000/20,000 caught), 0 False Positives
  * **Tail Latency:** `p95 = 0.0611 ms`, `p99 = 0.1252 ms` per call
  * **End-to-End Runtime:** Completed well within the 3-minute execution budget.

## 7. Trade-Off Analysis & Scalability Limits
* **Trade-Off:** Pure deterministic pattern/state verification trades semantic nuance (e.g., implicit sarcasm) for guaranteed \(O(n)\) speed, deterministic auditability, and zero hallucination risk.
* **10× Scale Bottleneck & Remediation:** At 1,000,000+ calls/day, single-process in-memory `_seen_call_ids` growth and Python GIL CPU bound regex scanning become bottlenecks. Remediation involves sharding incoming call streams across stateless worker pods via Kafka partitioned by `call_id` and backing idempotency deduplication with a TTL-bounded Redis cluster.

## 8. AI Assistance Audit Log 
* **AI Tools Utilized:** Google Gemini (architectural decomposition, Pydantic schema design, regex/Luhn rule synthesis, and `pytest` edge-case generation).
* **Diagnosed AI Bug & Fix:** During initial synthetic dataset generation in `src/benchmark.py`, an operator formatting error corrupted the scenario branching condition (`if scenario < 8:` became malformed syntax), raising a `SyntaxError` at runtime. Additionally, standard regex patterns initially missed spaced-out Aadhaar digits (`4 1 2 3...`). I diagnosed both issues via local execution tracebacks and adversarial unit tests, replacing the fragile comparison with explicit tuple membership (`scenario in (0, 1, 2, 3, 4, 5, 6, 7)`) and adding `_normalize_spaced_digits()` preprocessing prior to PII pattern matching.

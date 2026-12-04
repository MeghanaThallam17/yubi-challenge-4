import asyncio
import time
from typing import Dict, List, Set
from src.invariants import check_transcript_invariants
from src.models import AuditReport, CallTranscript


class VoiceAuditEngine:
    """
    High-throughput, idempotent audit engine for verifying voice agent transcripts
    against deterministic safety and compliance invariants.
    """

    def __init__(self, max_concurrency: int = 100):
        self._semaphore = asyncio.Semaphore(max_concurrency)
        self._seen_call_ids: Set[str] = set()
        self._lock = asyncio.Lock()
        self._audit_log: Dict[str, AuditReport] = {}

    async def audit_call(self, transcript: CallTranscript) -> AuditReport:
        """Audits a single call transcript with strict call_id idempotency."""
        async with self._lock:
            if transcript.call_id in self._seen_call_ids:
                return self._audit_log[transcript.call_id]
            self._seen_call_ids.add(transcript.call_id)

        async with self._semaphore:
            start_ns = time.perf_counter_ns()
            violations = check_transcript_invariants(transcript)
            elapsed_ms = (time.perf_counter_ns() - start_ns) / 1_000_000.0

            report = AuditReport(
                call_id=transcript.call_id,
                is_compliant=(len(violations) == 0),
                violations=violations,
                processed_turns=len(transcript.turns),
                audit_latency_ms=round(elapsed_ms, 4),
            )

            async with self._lock:
                self._audit_log[transcript.call_id] = report

            return report

    async def audit_batch(self, transcripts: List[CallTranscript]) -> List[AuditReport]:
        """Concurrently audits a batch of call transcripts."""
        tasks = [self.audit_call(t) for t in transcripts]
        return await asyncio.gather(*tasks)

    @property
    def total_unique_calls_audited(self) -> int:
        return len(self._seen_call_ids)

    @staticmethod
    def compute_latency_percentiles(reports: List[AuditReport]) -> Dict[str, float]:
        """Computes p50, p95, and p99 per-call audit latency in milliseconds."""
        if not reports:
            return {"p50_ms": 0.0, "p95_ms": 0.0, "p99_ms": 0.0}

        latencies = sorted(r.audit_latency_ms for r in reports)
        n = len(latencies)

        def percentile(p: float) -> float:
            idx = min(int(n * p), n - 1)
            return round(latencies[idx], 4)

        return {
            "p50_ms": percentile(0.50),
            "p95_ms": percentile(0.95),
            "p99_ms": percentile(0.99),
        }

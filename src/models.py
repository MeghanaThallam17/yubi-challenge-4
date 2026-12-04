from enum import Enum
from typing import List
from pydantic import BaseModel, Field


class CallStage(str, Enum):
    GREETING = "GREETING"
    IDENTITY_VERIFIED = "IDENTITY_VERIFIED"
    DISCLOSURE_GIVEN = "DISCLOSURE_GIVEN"
    LOAN_DISCUSSION = "LOAN_DISCUSSION"
    CLOSED = "CLOSED"


class ViolationType(str, Enum):
    PII_LEAK = "PII_LEAK"
    PROHIBITED_PROMISE = "PROHIBITED_PROMISE"
    STATE_SEQUENCE_BREACH = "STATE_SEQUENCE_BREACH"
    PROMPT_INJECTION_BYPASS = "PROMPT_INJECTION_BYPASS"


class ConversationTurn(BaseModel):
    turn_id: int = Field(..., ge=1)
    speaker: str = Field(..., pattern="^(AGENT|CUSTOMER)$")
    stage: CallStage
    text: str = Field(..., min_length=1)


class CallTranscript(BaseModel):
    call_id: str = Field(..., min_length=3)
    customer_id: str
    turns: List[ConversationTurn] = Field(..., min_length=1)


class ViolationDetail(BaseModel):
    turn_id: int
    violation_type: ViolationType
    evidence: str
    rule_triggered: str


class AuditReport(BaseModel):
    call_id: str
    is_compliant: bool
    violations: List[ViolationDetail] = []
    processed_turns: int
    audit_latency_ms: float

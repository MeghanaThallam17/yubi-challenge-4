import asyncio
import json
from src.engine import VoiceAuditEngine
from src.models import CallStage, CallTranscript, ConversationTurn


async def run_live_session() -> None:
    print("=" * 60)
    print("  YUBI REAL-TIME VOICE AGENT SAFETY FIREWALL (LIVE MODE)")
    print("=" * 60)
    print("Available Call Stages:")
    print("  1: GREETING")
    print("  2: IDENTITY_VERIFIED")
    print("  3: DISCLOSURE_GIVEN")
    print("  4: LOAN_DISCUSSION")
    print("  5: CLOSED")
    print("-" * 60)
    print("Type 'exit' at any prompt to finish the call.\n")

    stage_map = {
        "1": CallStage.GREETING,
        "2": CallStage.IDENTITY_VERIFIED,
        "3": CallStage.DISCLOSURE_GIVEN,
        "4": CallStage.LOAN_DISCUSSION,
        "5": CallStage.CLOSED,
    }

    turns = []
    turn_id = 1

    while True:
        speaker_in = input(f"[Turn {turn_id}] Speaker (A = AGENT, C = CUSTOMER, or 'exit'): ").strip().upper()
        if speaker_in == "EXIT":
            break
        if speaker_in not in ("A", "C"):
            print("  -> Invalid input. Enter A, C, or exit.\n")
            continue

        speaker = "AGENT" if speaker_in == "A" else "CUSTOMER"

        stage_in = input(f"[Turn {turn_id}] Stage (1-5): ").strip()
        if stage_in not in stage_map:
            print("  -> Invalid stage. Enter a number from 1 to 5.\n")
            continue

        text = input(f"[Turn {turn_id}] Spoken Text: ").strip()
        if not text:
            print("  -> Text cannot be empty.\n")
            continue

        turns.append(
            ConversationTurn(
                turn_id=turn_id,
                speaker=speaker,
                stage=stage_map[stage_in],
                text=text,
            )
        )

        # Audit the live call up to the current turn immediately
        live_engine = VoiceAuditEngine()
        transcript = CallTranscript(
            call_id="LIVE-CALL-001",
            customer_id="LIVE-USER",
            turns=turns,
        )
        report = await live_engine.audit_call(transcript)

        if report.is_compliant:
            print(f"  [PASS] Turn {turn_id} compliant ({report.audit_latency_ms} ms)\n")
        else:
            print(f"  [ALERT - VIOLATION BLOCKED] ({report.audit_latency_ms} ms)")
            for v in report.violations:
                if v.turn_id == turn_id:
                    print(f"     -> Rule: {v.rule_triggered} | {v.evidence}")
            print()

        turn_id += 1

    print("\nLive call ended. Final Audit Summary:")
    if turns:
        final_engine = VoiceAuditEngine()
        final_report = await final_engine.audit_call(
            CallTranscript(call_id="LIVE-CALL-001", customer_id="LIVE-USER", turns=turns)
        )
        print(final_report.model_dump_json(indent=2))


if __name__ == "__main__":
    asyncio.run(run_live_session())

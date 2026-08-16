import uuid
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.models import RecoveryCase, RecoveryAction, AuditLog, FlightDisruption, Traveler
from app.agents.graph import build_graph

async def process_disruption(db: Session, disruption_id: str, correlation_id: str):
    disruption = db.get(FlightDisruption, disruption_id)
    if not disruption:
        raise ValueError("Disruption not found")

    existing = db.scalar(select(RecoveryCase).where(RecoveryCase.correlation_id == correlation_id))
    if existing:
        return existing

    case = RecoveryCase(
        id=str(uuid.uuid4()),
        correlation_id=correlation_id,
        traveler_id=disruption.traveler_id,
        disruption_id=disruption.id,
        status="PROCESSING",
    )
    db.add(case)
    db.commit()

    db.add(AuditLog(
        id=str(uuid.uuid4()),
        recovery_case_id=case.id,
        event_type="RECOVERY_STARTED",
        message="Recovery workflow started.",
        metadata_json={"correlation_id": correlation_id},
    ))
    db.commit()

    state = {
        "recovery_id": case.id,
        "correlation_id": correlation_id,
        "disruption": {
            "id": disruption.id,
            "event_id": disruption.event_id,
            "traveler_id": disruption.traveler_id,
            "flight_number": disruption.flight_number,
            "origin": disruption.origin,
            "destination": disruption.destination,
            "disruption_type": disruption.disruption_type,
            "delay_minutes": disruption.delay_minutes,
            "details": disruption.details,
        },
    }

    result = await build_graph(db).ainvoke(state)
    case.selected_plan = result.get("plan")
    case.validation_result = result.get("validation")
    case.execution_result = result.get("execution")

    execution_status = result.get("execution", {}).get("status")
    case.status = "COMPLETED" if execution_status == "COMPLETED" else "MANUAL_REVIEW"

    for action in result.get("execution", {}).get("actions", []):
        db.add(RecoveryAction(
            id=str(uuid.uuid4()),
            recovery_case_id=case.id,
            action_type=action["type"],
            status=action["status"],
            provider_reference=action.get("provider_reference"),
            details=action,
        ))

    db.add(AuditLog(
        id=str(uuid.uuid4()),
        recovery_case_id=case.id,
        event_type="RECOVERY_FINISHED",
        message=f"Recovery finished with status {case.status}.",
        metadata_json={"execution": result.get("execution")},
    ))
    db.commit()
    db.refresh(case)
    return case

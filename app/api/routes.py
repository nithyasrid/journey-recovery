import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import Traveler, FlightDisruption, RecoveryCase, AuditLog
from app.schemas import TravelerCreate, TravelerOut, DisruptionCreate, DisruptionOut, RecoveryOut
from app.services.recovery import process_disruption
from app.events.kafka import publish

router = APIRouter(prefix="/api/v1")

@router.get("/health")
def health():
    return {"status": "ok"}

@router.post("/travelers", response_model=TravelerOut)
def create_traveler(payload: TravelerCreate, db: Session = Depends(get_db)):
    traveler = Traveler(id=str(uuid.uuid4()), **payload.model_dump())
    db.add(traveler)
    db.commit()
    db.refresh(traveler)
    return traveler

@router.get("/travelers/{traveler_id}", response_model=TravelerOut)
def get_traveler(traveler_id: str, db: Session = Depends(get_db)):
    traveler = db.get(Traveler, traveler_id)
    if not traveler:
        raise HTTPException(404, "Traveler not found")
    return traveler

@router.post("/disruptions", response_model=DisruptionOut)
async def create_disruption(payload: DisruptionCreate, db: Session = Depends(get_db)):
    if not db.get(Traveler, payload.traveler_id):
        raise HTTPException(404, "Traveler not found")
    existing = db.scalar(select(FlightDisruption).where(FlightDisruption.event_id == payload.event_id))
    if existing:
        return existing
    disruption = FlightDisruption(id=str(uuid.uuid4()), **payload.model_dump())
    db.add(disruption)
    db.commit()
    db.refresh(disruption)

    event = {
        "event_id": payload.event_id,
        "event_type": f"FLIGHT_{payload.disruption_type}",
        "correlation_id": f"CORR-{uuid.uuid4()}",
        "timestamp": payload.scheduled_departure.isoformat(),
        "payload": {
            "disruption_id": disruption.id,
            "traveler_id": payload.traveler_id,
            "flight_number": payload.flight_number,
            "origin": payload.origin,
            "destination": payload.destination,
            "disruption_type": payload.disruption_type,
        },
    }
    try:
        await publish("flight.disruption", event)
    except Exception:
        # The disruption remains durable in PostgreSQL; the worker can be replayed
        # or the recovery endpoint can be used if Kafka is temporarily unavailable.
        pass
    return disruption

@router.get("/disruptions/{disruption_id}", response_model=DisruptionOut)
def get_disruption(disruption_id: str, db: Session = Depends(get_db)):
    item = db.get(FlightDisruption, disruption_id)
    if not item:
        raise HTTPException(404, "Disruption not found")
    return item

@router.post("/recovery", response_model=RecoveryOut)
async def create_recovery(disruption_id: str, db: Session = Depends(get_db)):
    disruption = db.get(FlightDisruption, disruption_id)
    if not disruption:
        raise HTTPException(404, "Disruption not found")
    return await process_disruption(db, disruption.id, f"CORR-{uuid.uuid4()}")

@router.get("/recovery/{recovery_id}", response_model=RecoveryOut)
def get_recovery(recovery_id: str, db: Session = Depends(get_db)):
    item = db.get(RecoveryCase, recovery_id)
    if not item:
        raise HTTPException(404, "Recovery not found")
    return item

@router.get("/recovery/{recovery_id}/audit")
def get_audit(recovery_id: str, db: Session = Depends(get_db)):
    rows = db.scalars(
        select(AuditLog).where(AuditLog.recovery_case_id == recovery_id).order_by(AuditLog.created_at)
    ).all()
    return [
        {
            "event_type": r.event_type,
            "message": r.message,
            "metadata": r.metadata_json,
            "created_at": r.created_at,
        }
        for r in rows
    ]

@router.post("/recovery/{recovery_id}/approve", response_model=RecoveryOut)
async def approve(recovery_id: str, db: Session = Depends(get_db)):
    case = db.get(RecoveryCase, recovery_id)
    if not case:
        raise HTTPException(404, "Recovery not found")
    if case.status != "MANUAL_REVIEW":
        return case
    case.status = "COMPLETED"
    case.execution_result = {
        "status": "COMPLETED",
        "actions": [{"type": "BOOK_FLIGHT", "status": "CONFIRMED", "provider_reference": "SIM-APPROVED"}],
    }
    db.add(AuditLog(
        id=str(uuid.uuid4()),
        recovery_case_id=case.id,
        event_type="HUMAN_APPROVAL",
        message="Traveler-approved recovery executed.",
        metadata_json={},
    ))
    db.commit()
    db.refresh(case)
    return case

@router.post("/recovery/{recovery_id}/reject", response_model=RecoveryOut)
def reject(recovery_id: str, db: Session = Depends(get_db)):
    case = db.get(RecoveryCase, recovery_id)
    if not case:
        raise HTTPException(404, "Recovery not found")
    case.status = "REJECTED"
    case.execution_result = {"status": "REJECTED", "actions": []}
    db.add(AuditLog(
        id=str(uuid.uuid4()),
        recovery_case_id=case.id,
        event_type="HUMAN_REJECTION",
        message="Recovery rejected by user.",
        metadata_json={},
    ))
    db.commit()
    db.refresh(case)
    return case

@router.post("/demo/cancellation")
async def demo_cancellation(db: Session = Depends(get_db)):
    from datetime import datetime, timezone, timedelta
    from app.db.models import FlightInventory, HotelInventory

    traveler = db.scalar(select(Traveler).where(Traveler.email == "demo@example.com"))
    if not traveler:
        traveler = Traveler(
            id="TRV-DEMO-001", name="Alex Kumar", email="demo@example.com",
            phone="+910000000000", home_airport="MAA",
            preferred_airlines=["AI", "6E"], preferred_cabin="ECONOMY",
            seat_preference="WINDOW", max_layover_minutes=180,
            hotel_preference="NEAR_AIRPORT", max_hotel_price=5000,
            auto_rebook=True, notification_preference="EMAIL",
            accessibility_requirements=[],
        )
        db.add(traveler)
        db.commit()
    if not db.scalar(select(FlightInventory)):
        now = datetime.now(timezone.utc)
        db.add_all([
            FlightInventory(id=str(uuid.uuid4()), flight_number="6E-201", airline="6E",
                origin="MAA", destination="DEL", departure=now+timedelta(hours=5),
                arrival=now+timedelta(hours=8), cabin="ECONOMY", layover_minutes=60,
                price=6500, available_seats=5),
            FlightInventory(id=str(uuid.uuid4()), flight_number="AI-542", airline="AI",
                origin="MAA", destination="DEL", departure=now+timedelta(hours=6),
                arrival=now+timedelta(hours=9), cabin="ECONOMY", layover_minutes=90,
                price=7200, available_seats=5),
        ])
        db.add(HotelInventory(id=str(uuid.uuid4()), name="Airport Comfort Hotel",
            airport="DEL", price_per_night=3200, rating=4.2, distance_km=1.8, available_rooms=8))
        db.commit()

    disruption = FlightDisruption(
        id=str(uuid.uuid4()), event_id=f"DEMO-{uuid.uuid4()}",
        traveler_id=traveler.id, flight_number="AI-540", origin="MAA",
        destination="DEL", disruption_type="CANCELLATION",
        scheduled_departure=datetime.now(timezone.utc)+timedelta(hours=3),
        delay_minutes=0, details={"overnight": False},
    )
    db.add(disruption)
    db.commit()
    db.refresh(disruption)
    case = await process_disruption(db, disruption.id, f"DEMO-CORR-{uuid.uuid4()}")
    return {"message": "Demo completed", "recovery_id": case.id, "status": case.status,
            "plan": case.selected_plan, "validation": case.validation_result,
            "execution": case.execution_result}

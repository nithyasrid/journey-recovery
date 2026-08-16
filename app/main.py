from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.routes import router
from app.core.logging import configure_logging
from app.db.models import Base, Traveler, FlightInventory, HotelInventory
from app.db.session import engine, SessionLocal
from app.core.config import settings

configure_logging()

def seed_demo():
    from datetime import datetime, timedelta, timezone
    import uuid
    from sqlalchemy import select

    db = SessionLocal()
    try:
        if not db.scalar(select(Traveler).where(Traveler.id == "TRV-DEMO-001")):
            db.add(Traveler(
                id="TRV-DEMO-001", name="Alex Kumar", email="demo@example.com",
                phone="+910000000000", home_airport="MAA",
                preferred_airlines=["AI", "6E"], preferred_cabin="ECONOMY",
                seat_preference="WINDOW", max_layover_minutes=180,
                hotel_preference="NEAR_AIRPORT", max_hotel_price=5000,
                auto_rebook=True, notification_preference="EMAIL",
                accessibility_requirements=[],
            ))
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
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_demo()
    yield

app = FastAPI(
    title="Journey Recovery AI",
    version="1.0.0",
    description="Autonomous agentic travel disruption recovery platform",
    lifespan=lifespan,
)
app.include_router(router)

@app.get("/")
def root():
    return {"name": "Journey Recovery AI", "version": "1.0.0", "docs": "/docs", "status": "running"}

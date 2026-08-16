from datetime import datetime, timedelta, timezone
import uuid
from app.db.models import Base, Traveler, FlightInventory, HotelInventory
from app.db.session import engine, SessionLocal

Base.metadata.create_all(bind=engine)
db = SessionLocal()

if not db.get(Traveler, "TRV-DEMO-001"):
    db.add(Traveler(
        id="TRV-DEMO-001",
        name="Alex Kumar",
        email="demo@example.com",
        phone="+910000000000",
        home_airport="MAA",
        preferred_airlines=["AI", "6E"],
        preferred_cabin="ECONOMY",
        seat_preference="WINDOW",
        max_layover_minutes=180,
        hotel_preference="NEAR_AIRPORT",
        max_hotel_price=5000,
        auto_rebook=True,
        notification_preference="EMAIL",
        accessibility_requirements=[],
    ))

now = datetime.now(timezone.utc)
for number, airline, price, layover in [
    ("6E-201", "6E", 6500, 60),
    ("AI-542", "AI", 7200, 90),
    ("SG-401", "SG", 5800, 240),
]:
    db.add(FlightInventory(
        id=str(uuid.uuid4()), flight_number=number, airline=airline,
        origin="MAA", destination="DEL",
        departure=now + timedelta(hours=5), arrival=now + timedelta(hours=8),
        cabin="ECONOMY", layover_minutes=layover, price=price, available_seats=5,
    ))

db.add(HotelInventory(
    id=str(uuid.uuid4()), name="Airport Comfort Hotel", airport="DEL",
    price_per_night=3200, rating=4.2, distance_km=1.8, available_rooms=8,
))
db.commit()
db.close()
print("Seed data created.")

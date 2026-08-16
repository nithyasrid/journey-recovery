from datetime import datetime
from sqlalchemy import String, Integer, Float, Boolean, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class Traveler(Base):
    __tablename__ = "travelers"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(40))
    home_airport: Mapped[str] = mapped_column(String(10))
    preferred_airlines: Mapped[list] = mapped_column(JSON, default=list)
    preferred_cabin: Mapped[str] = mapped_column(String(30), default="ECONOMY")
    seat_preference: Mapped[str | None] = mapped_column(String(30))
    max_layover_minutes: Mapped[int] = mapped_column(Integer, default=180)
    hotel_preference: Mapped[str] = mapped_column(String(40), default="NEAR_AIRPORT")
    max_hotel_price: Mapped[float] = mapped_column(Float, default=5000)
    auto_rebook: Mapped[bool] = mapped_column(Boolean, default=True)
    notification_preference: Mapped[str] = mapped_column(String(30), default="EMAIL")
    accessibility_requirements: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

class FlightDisruption(Base):
    __tablename__ = "flight_disruptions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    event_id: Mapped[str] = mapped_column(String(100), unique=True)
    traveler_id: Mapped[str] = mapped_column(ForeignKey("travelers.id"))
    flight_number: Mapped[str] = mapped_column(String(30))
    origin: Mapped[str] = mapped_column(String(10))
    destination: Mapped[str] = mapped_column(String(10))
    disruption_type: Mapped[str] = mapped_column(String(40))
    scheduled_departure: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    delay_minutes: Mapped[int] = mapped_column(Integer, default=0)
    details: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

class FlightInventory(Base):
    __tablename__ = "flight_inventory"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    flight_number: Mapped[str] = mapped_column(String(30))
    airline: Mapped[str] = mapped_column(String(10))
    origin: Mapped[str] = mapped_column(String(10))
    destination: Mapped[str] = mapped_column(String(10))
    departure: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    arrival: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    cabin: Mapped[str] = mapped_column(String(30))
    layover_minutes: Mapped[int] = mapped_column(Integer)
    price: Mapped[float] = mapped_column(Float)
    available_seats: Mapped[int] = mapped_column(Integer)

class HotelInventory(Base):
    __tablename__ = "hotel_inventory"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    airport: Mapped[str] = mapped_column(String(10))
    price_per_night: Mapped[float] = mapped_column(Float)
    rating: Mapped[float] = mapped_column(Float)
    distance_km: Mapped[float] = mapped_column(Float)
    available_rooms: Mapped[int] = mapped_column(Integer)

class RecoveryCase(Base):
    __tablename__ = "recovery_cases"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    correlation_id: Mapped[str] = mapped_column(String(100), unique=True)
    traveler_id: Mapped[str] = mapped_column(ForeignKey("travelers.id"))
    disruption_id: Mapped[str] = mapped_column(ForeignKey("flight_disruptions.id"))
    status: Mapped[str] = mapped_column(String(40))
    selected_plan: Mapped[dict | None] = mapped_column(JSON)
    validation_result: Mapped[dict | None] = mapped_column(JSON)
    execution_result: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

class RecoveryAction(Base):
    __tablename__ = "recovery_actions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    recovery_case_id: Mapped[str] = mapped_column(ForeignKey("recovery_cases.id"))
    action_type: Mapped[str] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(40))
    provider_reference: Mapped[str | None] = mapped_column(String(100))
    details: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    recovery_case_id: Mapped[str | None] = mapped_column(ForeignKey("recovery_cases.id"))
    event_type: Mapped[str] = mapped_column(String(100))
    message: Mapped[str] = mapped_column(Text)
    metadata_json: Mapped[dict] = mapped_column("metadata", JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

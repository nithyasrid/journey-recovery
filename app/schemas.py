from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class TravelerCreate(BaseModel):
    name: str
    email: str
    phone: str | None = None
    home_airport: str = "MAA"
    preferred_airlines: list[str] = Field(default_factory=list)
    preferred_cabin: str = "ECONOMY"
    seat_preference: str | None = "WINDOW"
    max_layover_minutes: int = 180
    hotel_preference: str = "NEAR_AIRPORT"
    max_hotel_price: float = 5000
    auto_rebook: bool = True
    notification_preference: str = "EMAIL"
    accessibility_requirements: list[str] = Field(default_factory=list)

class TravelerOut(TravelerCreate):
    id: str
    model_config = ConfigDict(from_attributes=True)

class DisruptionCreate(BaseModel):
    event_id: str
    traveler_id: str
    flight_number: str
    origin: str
    destination: str
    disruption_type: str = "CANCELLATION"
    scheduled_departure: datetime
    delay_minutes: int = 0
    details: dict = Field(default_factory=dict)

class DisruptionOut(DisruptionCreate):
    id: str
    model_config = ConfigDict(from_attributes=True)

class RecoveryOut(BaseModel):
    id: str
    correlation_id: str
    traveler_id: str
    disruption_id: str
    status: str
    selected_plan: dict | None
    validation_result: dict | None
    execution_result: dict | None
    model_config = ConfigDict(from_attributes=True)

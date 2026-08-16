from typing import TypedDict

class RecoveryState(TypedDict, total=False):
    recovery_id: str
    correlation_id: str
    disruption: dict
    traveler: dict
    analysis: dict
    candidate_flights: list[dict]
    candidate_hotels: list[dict]
    plan: dict
    validation: dict
    execution: dict
    notification: dict
    error: str

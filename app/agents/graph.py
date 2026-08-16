from langgraph.graph import StateGraph, END
from sqlalchemy import select
from app.agents.state import RecoveryState
from app.agents.providers import get_llm
from app.db.models import Traveler, FlightInventory, HotelInventory

def build_graph(db):
    llm = get_llm()

    async def analyze(state: RecoveryState):
        state["analysis"] = await llm.structured("analysis", {"disruption": state["disruption"]})
        return state

    async def load_context(state: RecoveryState):
        traveler = db.get(Traveler, state["disruption"]["traveler_id"])
        state["traveler"] = {
            "id": traveler.id,
            "name": traveler.name,
            "preferred_airlines": traveler.preferred_airlines,
            "preferred_cabin": traveler.preferred_cabin,
            "max_layover_minutes": traveler.max_layover_minutes,
            "max_hotel_price": traveler.max_hotel_price,
            "auto_rebook": traveler.auto_rebook,
            "accessibility_requirements": traveler.accessibility_requirements,
        }
        flights = db.scalars(
            select(FlightInventory).where(
                FlightInventory.origin == state["disruption"]["origin"],
                FlightInventory.destination == state["disruption"]["destination"],
                FlightInventory.available_seats > 0,
            )
        ).all()

        candidates = []
        for f in flights:
            score = 0.0
            if f.airline in traveler.preferred_airlines:
                score += 0.35
            if f.cabin == traveler.preferred_cabin:
                score += 0.25
            if f.layover_minutes <= traveler.max_layover_minutes:
                score += 0.25
            if f.price <= 10000:
                score += 0.15
            candidates.append({
                "id": f.id,
                "flight_number": f.flight_number,
                "airline": f.airline,
                "cabin": f.cabin,
                "layover_minutes": f.layover_minutes,
                "price": f.price,
                "score": round(score, 3),
            })
        state["candidate_flights"] = candidates
        state["candidate_hotels"] = []
        if state["analysis"].get("hotel_required"):
            hotels = db.scalars(
                select(HotelInventory).where(HotelInventory.available_rooms > 0)
            ).all()
            state["candidate_hotels"] = [
                {
                    "id": h.id,
                    "name": h.name,
                    "price_per_night": h.price_per_night,
                    "rating": h.rating,
                    "distance_km": h.distance_km,
                }
                for h in hotels
                if h.price_per_night <= traveler.max_hotel_price
            ]
        return state

    async def plan(state: RecoveryState):
        if not state["candidate_flights"]:
            state["plan"] = {"selected_flight_id": None, "reason": "No candidate flight.", "confidence": 0.99}
            return state
        state["plan"] = await llm.structured(
            "plan",
            {
                "candidate_flights": state["candidate_flights"],
                "traveler": state["traveler"],
                "analysis": state["analysis"],
            },
        )
        return state

    async def validate(state: RecoveryState):
        plan = state["plan"]
        traveler = state["traveler"]
        selected = next(
            (f for f in state["candidate_flights"] if f["id"] == plan.get("selected_flight_id")),
            None,
        )
        reasons = []
        approved = True
        if not selected:
            approved = False
            reasons.append("No suitable flight candidate.")
        else:
            if selected["layover_minutes"] > traveler["max_layover_minutes"]:
                approved = False
                reasons.append("Layover exceeds traveler limit.")
            if selected["cabin"] != traveler["preferred_cabin"]:
                approved = False
                reasons.append("Cabin does not match traveler preference.")
        if plan.get("confidence", 0) < 0.75:
            approved = False
            reasons.append("AI confidence below threshold.")
        if not traveler["auto_rebook"]:
            approved = False
            reasons.append("Traveler requires human approval.")
        state["validation"] = {
            "approved": approved,
            "manual_review": not approved,
            "reasons": reasons,
            "selected_flight": selected,
        }
        return state

    async def execute(state: RecoveryState):
        validation = state["validation"]
        if not validation["approved"]:
            state["execution"] = {"status": "WAITING_FOR_APPROVAL", "actions": []}
            return state
        selected = validation["selected_flight"]
        state["execution"] = {
            "status": "COMPLETED",
            "actions": [
                {
                    "type": "BOOK_FLIGHT",
                    "status": "CONFIRMED",
                    "provider_reference": f"SIM-FLT-{selected['flight_number']}",
                    "flight": selected,
                }
            ],
        }
        return state

    async def notify(state: RecoveryState):
        state["notification"] = {
            "status": "SENT",
            "channel": "EMAIL",
            "message": (
                "Your disruption recovery plan has been processed. "
                f"Status: {state['execution']['status']}."
            ),
        }
        return state

    graph = StateGraph(RecoveryState)
    graph.add_node("analyze", analyze)
    graph.add_node("load_context", load_context)
    graph.add_node("plan", plan)
    graph.add_node("validate", validate)
    graph.add_node("execute", execute)
    graph.add_node("notify", notify)
    graph.set_entry_point("analyze")
    graph.add_edge("analyze", "load_context")
    graph.add_edge("load_context", "plan")
    graph.add_edge("plan", "validate")
    graph.add_edge("validate", "execute")
    graph.add_edge("execute", "notify")
    graph.add_edge("notify", END)
    return graph.compile()

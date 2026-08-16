import json
from app.core.config import settings

class MockLLM:
    async def structured(self, purpose: str, payload: dict) -> dict:
        if purpose == "analysis":
            disruption = payload["disruption"]
            return {
                "severity": "HIGH" if disruption["disruption_type"] == "CANCELLATION" else "MEDIUM",
                "disruption_type": disruption["disruption_type"],
                "connection_risk": disruption.get("delay_minutes", 0) >= 90,
                "hotel_required": disruption.get("details", {}).get("overnight", False),
                "urgency": "IMMEDIATE",
                "confidence": 0.95,
            }
        if purpose == "plan":
            flights = payload["candidate_flights"]
            ranked = sorted(flights, key=lambda x: x["score"], reverse=True)
            return {
                "selected_flight_id": ranked[0]["id"] if ranked else None,
                "reason": "Best match for traveler preferences and recovery constraints.",
                "confidence": 0.92,
            }
        return {}

class GeminiLLM:
    async def structured(self, purpose: str, payload: dict) -> dict:
        from google import genai
        client = genai.Client(api_key=settings.llm_api_key)
        prompt = (
            "Return ONLY valid JSON. You are a travel recovery decision engine. "
            f"Task={purpose}. Input={json.dumps(payload, default=str)}"
        )
        response = client.models.generate_content(model=settings.llm_model, contents=prompt)
        return json.loads(response.text)

def get_llm():
    if settings.llm_provider.lower() == "gemini" and settings.llm_api_key:
        return GeminiLLM()
    return MockLLM()

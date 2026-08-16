import pytest
from app.agents.providers import MockLLM

@pytest.mark.asyncio
async def test_mock_analysis():
    llm = MockLLM()
    result = await llm.structured("analysis", {
        "disruption": {"disruption_type": "CANCELLATION", "delay_minutes": 0, "details": {}}
    })
    assert result["severity"] == "HIGH"
    assert result["confidence"] >= 0.9

@pytest.mark.asyncio
async def test_mock_plan():
    llm = MockLLM()
    result = await llm.structured("plan", {
        "candidate_flights": [
            {"id": "a", "score": 0.4},
            {"id": "b", "score": 0.9},
        ],
        "traveler": {},
        "analysis": {},
    })
    assert result["selected_flight_id"] == "b"

# Journey Recovery AI

Autonomous Agentic Travel Disruption Recovery Platform.

A portfolio-grade local system demonstrating:

- LangGraph agent orchestration
- FastAPI backend
- Apache Kafka event-driven processing
- PostgreSQL persistence
- deterministic policy validation
- simulated flight/hotel booking
- human-in-the-loop approval
- idempotent disruption processing
- Docker Compose
- pytest tests

## Architecture

```text
Client / Swagger
      |
      v
 FastAPI API
      |
      +---- PostgreSQL
      |
      +---- Kafka: flight.disruption
                    |
                    v
              Recovery Worker
                    |
                    v
              LangGraph
       +------------+-------------+
       |            |             |
       v            v             v
  Disruption   Traveler       Recovery
   Analyzer    Context        Planner
       \            |             /
        +-----------+------------+
                    |
                    v
             Policy Validator
                    |
             +------+------+
             |             |
          Approved      Manual Review
             |
             v
       Action Executor
        |          |
        v          v
 Flight Simulator Hotel Simulator
        \          /
         v        v
        PostgreSQL
             |
             v
       Notification
```

## Quick start

1. Copy `.env.example` to `.env`.
2. Run:

```bash
docker compose up --build
```

3. Open Swagger:

`http://localhost:8000/docs`

4. Run the demo:

```bash
python scripts/run_demo.py
```

or:

```bash
curl -X POST http://localhost:8000/api/v1/demo/cancellation
```

The default demo works without an LLM API key because `LLM_PROVIDER=mock`.

## Optional real LLM

Set:

```env
LLM_PROVIDER=gemini
LLM_API_KEY=your_key
LLM_MODEL=gemini-2.5-flash
```

The application keeps a provider abstraction so tests and demos do not require an external API.

## Main endpoints

- `POST /api/v1/travelers`
- `GET /api/v1/travelers/{id}`
- `POST /api/v1/disruptions`
- `GET /api/v1/disruptions/{id}`
- `POST /api/v1/recovery`
- `GET /api/v1/recovery/{id}`
- `GET /api/v1/recovery/{id}/audit`
- `POST /api/v1/recovery/{id}/approve`
- `POST /api/v1/recovery/{id}/reject`
- `POST /api/v1/demo/cancellation`

## Engineering highlights

The LLM never directly books a flight or hotel. It produces structured recommendations. Pydantic validation and deterministic policy rules run before execution.

Duplicate disruption events are protected by a database uniqueness constraint on `event_id`.

If the LLM is unavailable or returns unusable output, the mock/fallback planner chooses from deterministic inventory candidates and the case can be sent to manual review.

## Test

```bash
docker compose run --rm api pytest -q
```

## Project status

This repository is intentionally designed as a local, interview-ready simulation. Airline, hotel, payment, email/SMS and identity integrations are mocked rather than connected to real providers.

# Architecture

## Design principles

1. LLM reasoning is separated from transactional execution.
2. Kafka carries disruption events.
3. PostgreSQL is the system of record.
4. Deterministic policy rules validate AI output.
5. Duplicate event IDs are rejected/ignored.
6. Human approval is available for non-autonomous cases.

## LangGraph

```mermaid
flowchart TD
    A[Disruption Analyzer] --> B[Load Traveler Context]
    B --> C[Recovery Planner]
    C --> D[Policy Validator]
    D --> E[Action Executor]
    E --> F[Notification]
```

## Kafka

```mermaid
sequenceDiagram
    participant API
    participant Kafka
    participant Worker
    participant Graph
    API->>Kafka: flight.disruption
    Kafka->>Worker: consume event
    Worker->>Graph: invoke recovery workflow
    Graph->>Graph: analyze
    Graph->>Graph: plan
    Graph->>Graph: validate
    Graph->>Graph: execute
```

## Production extensions

- replace simulators with airline/hotel APIs
- use managed Kafka
- add distributed tracing
- use a dedicated workflow persistence/checkpoint store
- add authentication/authorization
- add secrets management
- add rate limiting

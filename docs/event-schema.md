# Event schema

Example disruption event:

```json
{
  "event_id": "evt-123",
  "event_type": "FLIGHT_CANCELLED",
  "timestamp": "2026-08-16T10:00:00Z",
  "correlation_id": "corr-123",
  "payload": {
    "traveler_id": "TRV-DEMO-001",
    "flight_number": "AI-540",
    "origin": "MAA",
    "destination": "DEL"
  }
}
```

The database also keeps the original event ID for idempotency.

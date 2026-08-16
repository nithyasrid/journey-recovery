# Database

Core tables:

- travelers
- flight_disruptions
- flight_inventory
- hotel_inventory
- recovery_cases
- recovery_actions
- audit_logs

`flight_disruptions.event_id` is unique. This provides a simple database-level guard against duplicate disruption ingestion.

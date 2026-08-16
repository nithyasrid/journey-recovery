# Agent design

## Disruption Analyzer

Produces severity, disruption type, urgency, connection risk and hotel requirement.

## Traveler Context

Loads durable preferences from PostgreSQL and computes candidate-flight scores.

## Recovery Planner

Uses structured LLM output to select the best candidate.

## Policy Validator

Deterministically checks layover, cabin, confidence, inventory and autonomous-rebooking policy.

## Action Executor

Only executes validated actions. It never executes arbitrary LLM instructions.

## Fallback

The mock provider makes the project demonstrable without credentials. A production deployment should additionally implement provider retries, circuit breaking and stronger human-review policies.

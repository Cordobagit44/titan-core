# CORE-149 — Add Latest Assessment Use Case

## Context

CORE-148 made the investigation aggregate authoritative for resolving the
latest assessment of an owned thesis. Application consumers still need to load
an investigation themselves before they can use that domain query.

## Goal

Expose latest-assessment lookup as a read-only application use case.

## Acceptance Criteria

- `GetLatestAssessment` loads an investigation by identity.
- It returns the result of `Investigation.latest_assessment_for(thesis_id)`.
- It returns `None` when the owned thesis has no assessments.
- It rejects an unknown investigation reference.
- It preserves the domain rejection for an unknown thesis reference.
- The use case does not save state, emit events, or require a Unit of Work.
- The composition root exposes the use case through `TitanApplication`.
- SQLite-backed application lookup preserves chronological selection.
- No score, verdict, confidence value, or automatic decision is introduced.
- The complete quality gates pass.

## Out of Scope

- Persistence query optimization.
- Assessment editing, deletion, or supersession.
- HTTP, CLI, UI, or AI integration.

## Architectural Notes

The application layer coordinates repository lookup while the aggregate keeps
ownership of assessment chronology and tie-breaking rules.

## Validation

- Latest-assessment application behavior — passed
- SQLite-backed composition coverage — passed
- pytest — 340 passed
- Ruff lint — passed
- Ruff format — passed
- mypy — passed

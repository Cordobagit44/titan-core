# CORE-150 — Define TITAN Preview v0.1

## Context

TITAN Core now supports a complete persisted reasoning workflow, but users can
only exercise it through Python application calls. A visible preview needs a
deliberately limited product scope and an explicit architectural boundary before
web delivery begins.

## Goal

Define the user-visible scope, architecture, delivery sequence, and completion
criteria for TITAN Preview v0.1.

## Acceptance Criteria

- Preview v0.1 has a documented primary user and purpose.
- Its supported end-to-end workflow is explicit.
- Included screens and capabilities are bounded.
- Non-goals prevent accidental expansion into authentication, collaboration,
  deployment, AI integration, or investment recommendations.
- The web layer depends on the public application surface rather than domain or
  SQLite internals.
- Local-only operation and data ownership expectations are explicit.
- Accessibility, empty-state, error-state, and responsive-layout expectations
  are documented.
- The delivery sequence from CORE-151 through CORE-157 is defined.
- Preview completion has objective verification criteria.
- The architectural decision is recorded in an ADR.
- No production behavior, schema, API, or runtime dependency changes.
- The complete quality gates pass.

## Out of Scope

- Implementing the web server or user interface.
- Selecting a web framework or adding dependencies.
- Changing domain behavior or persistence schemas.
- Remote hosting, authentication, authorization, or multi-user collaboration.
- AI-generated analysis, scoring, confidence values, or investment advice.

## Validation

- Preview scope and workflow review — passed
- Architecture-boundary ADR review — passed
- pytest — 340 passed
- Ruff lint — passed
- Ruff format — passed
- mypy — passed

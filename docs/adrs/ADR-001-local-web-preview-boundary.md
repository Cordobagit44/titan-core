# ADR-001 — Local Web Preview Boundary

## Status

Accepted

## Context

TITAN Core has a tested domain, application layer, and SQLite infrastructure,
but no user interface. The first visible product increment must enable browser
use without coupling the domain to delivery technology or bypassing application
use cases.

## Decision

TITAN Preview v0.1 will be implemented as a local web adapter outside the core
domain and application packages.

The adapter will:

- serve a browser interface on the local machine;
- call only the public `TitanApplication` surface for business operations;
- translate web input into application-use-case arguments;
- translate application results and expected errors into user-facing views;
- use the SQLite lifecycle owned by the existing composition root.

The adapter will not:

- import SQLite repository implementations directly;
- mutate domain entities outside application use cases;
- place HTTP, template, or framework concerns in the domain;
- claim production hosting, authentication, or multi-user readiness.

Framework selection is deferred to CORE-151 so it can be evaluated against the
accepted boundary and the smallest viable runtime footprint.

## Consequences

- The preview can evolve or be replaced without redesigning the domain.
- Missing public operations must be added as focused application stories rather
  than bypassed from the web layer.
- Local startup and shutdown must own the `TitanApplication` resource lifecycle.
- Browser tests and architecture guards become necessary at the adapter boundary.
- Production deployment concerns remain intentionally unresolved after v0.1.

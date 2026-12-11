# TITAN Preview v0.1

## Purpose

TITAN Preview v0.1 is the first browser-visible demonstration of the TITAN
investigation workflow. It is intended for one local user who wants to create,
inspect, and continue a traceable investigation without writing Python code.

The preview demonstrates the existing engine. It does not introduce automated
conclusions, investment recommendations, or AI-generated reasoning.

## Experience

The preview opens in a local browser and stores its data in a local SQLite file.
The first screen lists saved investigations and offers a clear action to create
one. Selecting an investigation opens a workspace that shows its lifecycle and
reasoning chain.

The supported workflow is:

1. Create an investigation with a title and purpose.
2. Activate the investigation.
3. Add a hypothesis.
4. Attach sourced evidence and classify its relationship.
5. Record a claim grounded in evidence.
6. Add an interpretation linked to a claim.
7. Add a provisional thesis.
8. Add narrative assessments and identify the latest assessment.
9. Close or reopen the investigation.
10. Close and restart the preview without losing saved work.

## Screens

### Investigation List

- Saved investigation title, purpose, and status.
- Empty state explaining how to begin.
- Create-investigation action.
- Navigation to an existing investigation.

### Investigation Workspace

- Investigation title, purpose, and lifecycle status.
- Lifecycle actions allowed by the current state.
- Sections for hypotheses, evidence, claims, interpretations, theses, and
  assessments.
- Forms for currently supported mutations.
- Latest assessment highlighted by thesis.
- Clear empty states and validation errors.

## Product Boundaries

Preview v0.1 is:

- local-only;
- single-user;
- backed by one SQLite database;
- intended for demonstration and iterative product learning;
- based exclusively on implemented TITAN application capabilities.

Preview v0.1 does not include:

- accounts, authentication, authorization, or permissions;
- remote hosting, cloud synchronization, or multi-user collaboration;
- import, export, attachments, notifications, or background jobs;
- AI providers, generated analysis, or conversational interfaces;
- scores, numeric confidence, verdicts, recommendations, or portfolio actions;
- editing or deleting immutable reasoning records;
- production security, availability, or scalability guarantees.

## Architecture Boundary

The preview is an outer adapter. It may call the public `TitanApplication`
surface and translate browser input and output, but it must not query SQLite or
mutate domain objects directly.

```mermaid
flowchart TD
    B["Local browser"] --> W["Preview web adapter"]
    W --> A["TitanApplication"]
    A --> C["TITAN domain"]
    A --> S["SQLite infrastructure"]
```

The domain remains independent of HTTP, templates, CSS, JavaScript, and any web
framework. Framework selection belongs to the first implementation story and
must preserve this dependency direction.

## Experience Quality

- The primary workflow must be usable with a keyboard.
- Every form control must have a visible label.
- Status and validation must not rely on color alone.
- Pages must remain usable on common laptop and tablet widths.
- Every collection must have a meaningful empty state.
- Expected validation failures must be shown as user-facing messages rather
  than raw tracebacks.
- Destructive-looking actions must not be presented when the domain does not
  support them.

## Delivery Plan

| Story | Outcome |
| --- | --- |
| CORE-151 | Establish the local web adapter and framework boundary |
| CORE-152 | Deliver investigation list and creation |
| CORE-153 | Deliver investigation workspace and lifecycle actions |
| CORE-154 | Deliver hypothesis and evidence workflow |
| CORE-155 | Deliver claims, interpretations, and theses |
| CORE-156 | Deliver narrative assessments and latest-assessment display |
| CORE-157 | Validate, document, and package TITAN Preview v0.1 |

Each story must preserve the existing architecture gates and leave the complete
test suite green.

## Completion Criteria

Preview v0.1 is complete when:

- a new user can complete the supported workflow from the browser;
- saved work survives application restart;
- lifecycle restrictions and validation errors are understandable;
- the preview uses only public application capabilities;
- automated tests cover the main browser-visible workflow and adapter boundary;
- setup and launch instructions work from a clean checkout;
- all project quality gates and CI pass.

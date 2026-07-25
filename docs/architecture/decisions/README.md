# Architecture Decision Records (ADRs)

## Purpose

This directory contains the **Architecture Decision Records (ADRs)** for the ManualAI project.

An ADR documents an important architectural decision, the reasoning behind it, the alternatives that were considered, and the consequences of that decision.

Unlike code, which shows **what** the system does, ADRs explain **why** the system was designed that way.

The goal is to preserve architectural knowledge over the lifetime of the project.

---

# Why ADRs?

As a project grows, it becomes increasingly difficult to remember why certain decisions were made.

Questions like:

- Why do we use protocols instead of concrete classes?
- Why are processing artifacts immutable?
- Why does the `DocumentProcessor` orchestrate instead of process?
- Why is persistence separated from processing?

are difficult to answer by reading code alone.

An ADR records those answers.

Months or years later, future contributors (or future versions of ourselves) can understand the reasoning behind important decisions without having to reconstruct them from commit history.

---

# What Should Be Recorded?

Create an ADR whenever a decision significantly affects the architecture of the project.

Examples include:

- Architectural patterns
- System boundaries
- Dependency management
- Processing pipeline design
- Persistence strategy
- Public API design
- Technology selection
- Communication between subsystems

Do **not** create ADRs for:

- Bug fixes
- Small refactorings
- Variable naming
- Formatting changes
- Minor implementation details

A good rule of thumb is:

> If someone might reasonably ask "Why was this designed this way?" then the answer probably belongs in an ADR.

---

# ADR Lifecycle

Each ADR has one of the following statuses.

## Proposed

The decision is under discussion.

It has not yet been adopted.

---

## Accepted

The decision has been agreed upon and represents the current architecture.

Most ADRs should eventually reach this state.

---

## Superseded

The decision was once accepted but has been replaced by a newer ADR.

Superseded ADRs remain in the repository to preserve project history.

They should not be deleted.

---

## Deprecated

The decision is no longer recommended but has not yet been fully replaced.

This status is uncommon.

---

# ADR Numbering

ADRs are numbered sequentially.

Examples:

```
ADR-001-protocol-based-architecture.md

ADR-002-immutable-domain-models.md

ADR-003-test-driven-subsystems.md
```

Numbers are never reused.

If an ADR becomes obsolete, it keeps its original number.

---

# Recommended ADR Structure

Every ADR should follow the same template.

```markdown
# ADR-XXX: Title

## Status

Accepted

## Date

YYYY-MM-DD

## Context

What problem are we trying to solve?

## Decision

What was decided?

## Alternatives Considered

### Option A

Pros

Cons

### Option B

Pros

Cons

## Consequences

Positive consequences

Negative consequences

## Related Documents

- processing_architecture.md
- coding_standards.md
```

Keeping every ADR consistent makes them easier to read and maintain.

---

# Writing Good ADRs

A good ADR should:

- Explain the problem.
- Explain the decision.
- Explain why the decision was chosen.
- Explain what alternatives were considered.
- Explain the trade-offs.
- Be concise.
- Focus on architecture rather than implementation.

Avoid describing implementation details unless they are necessary to understand the architectural decision.

---

# Updating ADRs

Accepted ADRs should generally not be edited to change history.

If a decision changes:

1. Create a new ADR.
2. Mark the previous ADR as **Superseded**.
3. Reference the new ADR from the old one.
4. Reference the old ADR from the new one.

This preserves the architectural history of the project.

---

# Relationship to Other Documentation

The documentation in `docs/architecture/` serves different purposes.

| Document | Purpose |
|----------|---------|
| `processing_architecture.md` | Describes the overall architecture of the processing pipeline. |
| `coding_standards.md` | Defines coding conventions and best practices. |
| `testing_strategy.md` | Defines the project's testing philosophy and testing standards. |
| `decisions/*.md` | Explains why important architectural decisions were made. |

These documents complement one another.

Architecture describes **how** the system is organized.

Coding standards describe **how** code should be written.

Testing strategy describes **how** the system should be verified.

ADRs explain **why** architectural decisions were made.

---

# Current ADR Index

| ADR | Title | Status |
|-----|-------|--------|
| ADR-001 | Protocol-Based Architecture | Accepted |
| ADR-002 | Immutable Domain Models | Accepted |
| ADR-003 | Test-Driven Subsystems | Accepted |
| ADR-004 | Processing Pipeline Artifacts | Accepted |
| ADR-005 | Dependency Injection | Accepted |
| ADR-006 | Composition Root | Accepted |
| ADR-007 | Exception Hierarchy | Accepted |
| ADR-008 | Configuration Objects | Accepted |
| ADR-009 | Public API Boundaries | Accepted |
| ADR-010 | Processing Pipeline Orchestration | Accepted |
| ADR-011 | Persistence Separation | Proposed |
| ADR-012 | Vector Storage Architecture | Proposed |
| ADR-013 | Retrieval Architecture | Proposed |
| ADR-014 | Reranking Architecture | Proposed |
| ADR-015 | LLM Integration Architecture | Proposed |

Future ADRs should continue the numbering sequence.

---

# Guiding Principle

Architecture is one of the project's most valuable assets.

Code explains **what** the system does.

Documentation explains **how** it is organized.

Architecture Decision Records explain **why** it was designed that way.

Together, they create a shared understanding that helps the project remain maintainable, consistent, and adaptable as it grows.
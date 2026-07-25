# ADR-003: Test-Driven Subsystems

## Status

Accepted

## Date

2026-07-25

---

# Context

ManualAI is composed of multiple independent processing subsystems, including rendering, OCR, extraction, chunking, and embedding.

Although each subsystem performs a different task, they all share a common architectural structure.

Without a consistent development process, subsystems could evolve with different layouts, inconsistent testing strategies, and varying design quality. This would increase maintenance costs and make the project more difficult to understand.

A standardized implementation lifecycle ensures that every subsystem is designed, implemented, and tested in the same way.

---

# Decision

Every processing subsystem shall follow the same implementation lifecycle.

The recommended order is:

1. Define the immutable domain model.
2. Define the subsystem protocol.
3. Define the immutable configuration object.
4. Define subsystem-specific exceptions.
5. Export the public API.
6. Create a fake implementation.
7. Write contract tests.
8. Write implementation tests.
9. Implement the production implementation.
10. Integrate the subsystem into the processing pipeline.
11. Update the composition root.
12. Write integration tests.
13. Perform cleanup and documentation.

This lifecycle applies to every processing subsystem regardless of its specific functionality.

---

# Rationale

Following a consistent lifecycle ensures that every subsystem begins with a stable architectural foundation before implementation details are introduced.

The process encourages designing interfaces first, validating behaviour through tests, and only then implementing production code.

This keeps the architecture consistent across the project and significantly reduces the effort required to understand or extend existing subsystems.

---

# Lifecycle Overview

```text
Domain Model
      │
      ▼
Protocol
      │
      ▼
Configuration
      │
      ▼
Exceptions
      │
      ▼
Public API
      │
      ▼
Fake Implementation
      │
      ▼
Contract Tests
      │
      ▼
Implementation Tests
      │
      ▼
Production Implementation
      │
      ▼
Integration
      │
      ▼
Cleanup
```

Each stage builds upon the previous one while keeping responsibilities clearly separated.

---

# Alternatives Considered

## Option 1: Implement Production Code First

Implementation begins immediately with the production class.

### Advantages

- Fast initial progress.
- Less upfront planning.

### Disadvantages

- Interfaces evolve unpredictably.
- Testing often becomes an afterthought.
- Difficult to replace implementations.
- Increased likelihood of refactoring later.
- Inconsistent subsystem structure.

This option was rejected.

---

## Option 2: Flexible Development Process

Allow each subsystem to define its own implementation process.

### Advantages

- Maximum flexibility.
- Developers choose their preferred workflow.

### Disadvantages

- Inconsistent project structure.
- Different testing approaches.
- Harder onboarding.
- Increased maintenance burden.

This option was rejected.

---

## Option 3: Standardized Subsystem Lifecycle

Every subsystem follows the same development process.

### Advantages

- Consistent architecture.
- Predictable project structure.
- Easier onboarding.
- High testability.
- Reusable development workflow.
- Easier code reviews.
- Reduced architectural drift.

### Disadvantages

- Slightly more upfront design work.
- Small subsystems may require more files than strictly necessary.

The long-term benefits outweigh these costs.

This option was accepted.

---

# Consequences

## Positive

### Consistency

Every subsystem looks and behaves similarly.

Developers quickly know where to find models, protocols, configurations, implementations, and tests.

---

### Better Testability

Fake implementations and contract tests are designed before production code.

This encourages testing behaviour rather than implementation details.

---

### Stable Public Interfaces

Protocols and domain models are defined before production implementations.

This reduces unnecessary interface changes later.

---

### Easier Refactoring

Production implementations can be replaced without affecting the overall subsystem structure.

---

### Improved Code Reviews

Reviewers can evaluate each subsystem against the same architectural checklist.

This simplifies reviews and improves consistency.

---

### Reduced Technical Debt

Architectural decisions are made before implementation grows.

This prevents many forms of architectural drift.

---

## Negative

Creating a new subsystem requires more initial planning than writing production code immediately.

For very small features, the complete lifecycle may feel excessive.

These costs are considered acceptable because ManualAI prioritizes maintainability and long-term consistency.

---

# Scope

This decision applies to every processing subsystem within ManualAI.

Current examples include:

- Rendering
- OCR
- Extraction
- Chunking
- Embedding

Future subsystems should follow the same lifecycle, including:

- Persistence
- Vector Storage
- Retrieval
- Reranking
- LLM Integration

---

# Related Documents

- `docs/architecture/processing_architecture.md`
- `docs/architecture/coding_standards.md`
- `docs/architecture/testing_strategy.md`

---

# Related ADRs

- ADR-001: Protocol-Based Architecture
- ADR-002: Immutable Domain Models
- ADR-004: Processing Pipeline Artifacts
- ADR-005: Dependency Injection
- ADR-006: Composition Root

---

# Decision Drivers

- Consistency
- Testability
- Maintainability
- Predictability
- Simplicity
- Long-term scalability

---

# Notes

This ADR establishes a repeatable engineering process for developing processing subsystems.

Rather than treating rendering, OCR, extraction, chunking, embedding, and future stages as unique implementations, they are all developed using the same architectural lifecycle. This consistency reduces cognitive load, improves code quality, and ensures that new subsystems integrate naturally into the existing architecture.

The lifecycle itself is considered part of the project's architecture and should evolve only through deliberate architectural decisions.
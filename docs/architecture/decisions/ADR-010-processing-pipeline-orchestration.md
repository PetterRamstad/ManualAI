# ADR-010: Processing Pipeline Orchestration

## Status

Accepted

## Date

2026-07-25

---

# Context

ManualAI processes documents through a sequence of independent processing stages.

Examples include:

- Rendering
- OCR
- Extraction
- Chunking
- Embedding

Each stage performs a single transformation and produces its own processing artifact.

A coordinating component is required to execute these stages in the correct order.

Without a clear separation of responsibilities, the coordinating component can gradually accumulate processing logic from individual subsystems, becoming difficult to understand, test, and maintain.

The project requires a component responsible for coordinating the pipeline while keeping processing logic within the appropriate subsystems.

---

# Decision

`DocumentProcessor` shall act as the orchestration layer for the processing pipeline.

Its responsibilities are to:

- Coordinate the processing stages.
- Invoke each subsystem in the correct order.
- Pass artifacts from one stage to the next.
- Handle pipeline-level failures.
- Produce the final processing result.

`DocumentProcessor` shall **not** implement rendering, OCR, extraction, chunking, embedding, or any other stage-specific processing logic.

All processing logic remains the responsibility of the corresponding subsystem.

---

# Rationale

Pipeline orchestration and document processing are separate responsibilities.

Individual subsystems are responsible for transforming data.

The orchestrator is responsible for determining **when** each transformation occurs.

Separating orchestration from implementation keeps the pipeline modular and allows processing stages to evolve independently.

The orchestrator becomes responsible for workflow rather than behaviour.

---

# Responsibilities

`DocumentProcessor` is responsible for:

- Coordinating processing stages.
- Passing artifacts between stages.
- Managing the processing workflow.
- Reporting pipeline failures.
- Returning the completed processing result.

Processing subsystems are responsible for:

- Performing transformations.
- Producing artifacts.
- Raising subsystem-specific exceptions.
- Managing implementation-specific configuration.

---

# Delegation

The orchestrator delegates work to processing subsystems.

Example:

```text
Manual

    │

    ▼

DocumentProcessor

    │
    ├────────► Extractor
    │
    ├────────► Chunker
    │
    ├────────► EmbeddingEngine
    │
    ▼

ProcessedDocument
```

The orchestrator performs no document processing itself.

Each subsystem owns its own behaviour.

---

# Separation of Concerns

The architecture separates:

```text
Workflow

↓

DocumentProcessor
```

from

```text
Behaviour

↓

Processing Subsystems
```

This allows each concern to evolve independently.

Adding or replacing a processing stage should require little or no change to the existing subsystems.

---

# Alternatives Considered

## Option 1: Fat Document Processor

`DocumentProcessor` performs rendering, OCR, extraction, chunking, and embedding directly.

### Advantages

- Fewer classes.
- Simpler initial implementation.

### Disadvantages

- Violates Single Responsibility Principle.
- Difficult testing.
- Difficult maintenance.
- Tight coupling between stages.
- Large and complex class.

This option was rejected.

---

## Option 2: Distributed Coordination

Each subsystem invokes the next subsystem.

Example:

```text
Extractor

↓

Chunker

↓

Embedding
```

### Advantages

- No dedicated orchestrator.

### Disadvantages

- Strong coupling between stages.
- Difficult to modify pipeline order.
- Difficult reuse of individual subsystems.
- Hidden workflow.

This option was rejected.

---

## Option 3: Dedicated Orchestrator

`DocumentProcessor` coordinates the pipeline while delegating all processing work.

### Advantages

- Clear responsibilities.
- Loose coupling.
- Easy testing.
- Flexible pipeline composition.
- Independent subsystems.
- Readable workflow.

### Disadvantages

- Additional orchestration class.
- Slightly more indirection.

These costs are considered acceptable.

This option was accepted.

---

# Consequences

## Positive

### Clear Workflow

The complete processing pipeline is defined in one place.

Developers can understand the overall document flow without examining each subsystem.

---

### Loose Coupling

Processing stages remain independent.

Substituting one implementation does not affect the others.

---

### Better Testability

Subsystems can be tested independently.

The orchestrator can be tested using fake implementations.

---

### Easier Evolution

New processing stages can be inserted into the pipeline without redesigning existing subsystems.

---

### Better Separation of Concerns

The orchestrator manages workflow.

Subsystems manage behaviour.

Each component has one responsibility.

---

## Negative

Pipeline changes may require updating the orchestrator.

This is intentional because workflow belongs to the orchestration layer.

---

# Scope

This decision applies to all document processing workflows.

Current examples include:

- Extraction
- Chunking

Future workflows include:

- Embedding generation
- Metadata extraction
- Language detection
- Image analysis
- Retrieval preprocessing

Any future processing stage should integrate through the orchestrator rather than invoking other stages directly.

---

# Related Documents

- `docs/architecture/processing_architecture.md`
- `docs/architecture/coding_standards.md`

---

# Related ADRs

- ADR-001: Protocol-Based Architecture
- ADR-003: Test-Driven Subsystems
- ADR-004: Processing Pipeline Artifacts
- ADR-005: Dependency Injection
- ADR-006: Composition Root
- ADR-007: Exception Hierarchy

---

# Decision Drivers

- Separation of Concerns
- Single Responsibility
- Maintainability
- Testability
- Loose Coupling
- Extensibility
- Readability

---

# Notes

`DocumentProcessor` is the orchestration layer of the ManualAI processing pipeline.

Its responsibility is to coordinate processing stages, not to implement them.

By delegating all stage-specific behaviour to independent subsystems, the architecture maintains clear separation of concerns, enables independent testing, and allows the processing pipeline to evolve without increasing coupling between its components.
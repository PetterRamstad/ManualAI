# ADR-006: Composition Root

## Status

Accepted

## Date

2026-07-25

---

# Context

ManualAI consists of multiple processing subsystems that collaborate to transform documents through a processing pipeline.

Examples include:

- Rendering
- OCR
- Extraction
- Chunking
- Embedding

Each subsystem depends on abstractions rather than concrete implementations, as established in ADR-001 and ADR-005.

While dependency injection defines **how** dependencies are provided, another architectural question remains:

**Where should concrete implementations be created?**

Without a clear answer, object construction can become scattered throughout the application, leading to duplicated wiring logic, hidden dependencies, and tighter coupling between infrastructure and domain code.

The project requires a consistent strategy for constructing the application's object graph.

---

# Decision

Concrete implementations shall be created only in the application's **Composition Root**.

The Composition Root is responsible for:

- Creating concrete implementations.
- Constructing the application's object graph.
- Wiring dependencies together.
- Providing fully configured objects to the rest of the application.

Business logic shall never instantiate concrete implementations directly.

Instead, business logic depends only on abstractions that have already been constructed.

Object construction is an infrastructure concern, not a domain concern.

---

# Rationale

Separating object construction from object behaviour keeps business logic independent of infrastructure.

Each class focuses solely on its own responsibility.

The Composition Root becomes the single place where implementation choices are made.

Changing an implementation therefore affects only one location rather than the entire application.

This approach complements constructor injection and protocol-based architecture.

---

# Example

The Composition Root creates concrete implementations:

```python
renderer = PyMuPDFRenderer()

ocr_engine = TesseractEngine()

extractor = TesseractOCRExtractor(
    renderer=renderer,
    engine=ocr_engine,
)

chunker = SimpleChunker()

embedding_engine = SentenceTransformerEmbeddingEngine()

processor = DefaultDocumentProcessor(
    extractor=extractor,
    chunker=chunker,
    embedding_engine=embedding_engine,
)
```

The `DefaultDocumentProcessor` knows nothing about how these objects were created.

It simply receives the dependencies it requires.

---

# Alternatives Considered

## Option 1: Distributed Object Construction

Each class creates the objects it requires.

Example:

```python
class DefaultDocumentProcessor:

    def __init__(self):
        self.chunker = SimpleChunker()
```

### Advantages

- Simple.
- Less initial wiring.

### Disadvantages

- Tight coupling.
- Hidden dependencies.
- Difficult testing.
- Difficult replacement of implementations.
- Object creation duplicated throughout the application.

This option was rejected.

---

## Option 2: Multiple Composition Roots

Each subsystem manages its own object graph.

### Advantages

- Localized construction.
- Smaller setup code.

### Disadvantages

- Multiple locations responsible for wiring.
- Inconsistent dependency management.
- Difficult to understand the complete application graph.
- Increased maintenance.

This option was rejected.

---

## Option 3: Central Composition Root

All concrete implementations are created in one place.

### Advantages

- Single location for object construction.
- Clear dependency graph.
- Loose coupling.
- Excellent support for testing.
- Easy replacement of implementations.
- Keeps business logic independent of infrastructure.

### Disadvantages

- One module contains more wiring code.
- Constructor chains become more visible.

The benefits significantly outweigh these costs.

This option was accepted.

---

# Consequences

## Positive

### Centralized Object Graph

The complete dependency graph exists in one location.

Developers can understand how the application is assembled without searching the entire codebase.

---

### Easier Replacement

Changing an implementation requires modifying only the Composition Root.

Example:

```text
SimpleChunker

↓

AdvancedChunker
```

Only the Composition Root changes.

Consumers remain unchanged.

---

### Better Testability

Tests can construct their own object graphs using fake implementations.

Example:

```python
processor = DefaultDocumentProcessor(
    extractor=FakeExtractor(),
    chunker=FakeChunker(),
    embedding_engine=FakeEmbeddingEngine(),
)
```

Production code requires no modification.

---

### Infrastructure Isolation

The domain layer remains unaware of infrastructure concerns.

Business logic does not know:

- which OCR engine is used
- which embedding model is used
- which database is used

Those choices belong exclusively to the Composition Root.

---

### Cleaner Responsibilities

Each class performs one responsibility.

The Composition Root constructs objects.

Subsystems perform work.

---

## Negative

The Composition Root grows as the application grows.

This is intentional.

The complexity of object construction is centralized instead of being distributed throughout the codebase.

---

# Scope

This decision applies to the entire application.

Examples include:

- FastAPI startup
- CLI entry points
- Background workers
- Scheduled jobs
- Test application setup

Each application entry point should construct its object graph through an appropriate Composition Root.

---

# Relationship to Dependency Injection

Dependency Injection answers:

> How are dependencies provided?

Answer:

Constructor injection.

---

Composition Root answers:

> Where are dependencies created?

Answer:

In one centralized location responsible for object construction.

Together these decisions form the dependency management strategy of ManualAI.

---

# Related Documents

- `docs/architecture/processing_architecture.md`
- `docs/architecture/coding_standards.md`

---

# Related ADRs

- ADR-001: Protocol-Based Architecture
- ADR-005: Dependency Injection
- ADR-008: Configuration Objects
- ADR-010: Processing Pipeline Orchestration

---

# Decision Drivers

- Separation of Concerns
- Maintainability
- Testability
- Loose Coupling
- Explicitness
- Simplicity

---

# Notes

The Composition Root is the only part of the application responsible for constructing concrete implementations.

By centralizing object creation, ManualAI keeps its domain layer independent of infrastructure, simplifies testing, and makes implementation choices easy to change.

This decision complements protocol-based architecture and constructor injection, completing the project's dependency management strategy.
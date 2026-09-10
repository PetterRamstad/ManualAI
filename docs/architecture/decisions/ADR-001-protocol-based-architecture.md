# ADR-001: Protocol-Based Architecture

## Status

Accepted

## Date

2026-07-25

---

# Context

ManualAI is built as a pipeline of independent processing subsystems. Each subsystem performs a single responsibility, such as rendering, OCR, extraction, chunking, or embedding.

A key architectural decision is how these subsystems communicate with one another.

One option is for consumers to depend directly on concrete implementations. For example, a `DocumentProcessor` could instantiate and use a `SimpleChunker` or a `SentenceTransformerEmbeddingEngine` directly.

While this approach is simple initially, it tightly couples the application to specific implementations, making testing, maintenance, and future extensions more difficult.

As the project grows, it should be possible to:

- Replace implementations without modifying consumers.
- Test subsystems independently.
- Introduce alternative implementations.
- Keep orchestration code independent of implementation details.

This requires a stable abstraction between components.

---

# Decision

Every processing subsystem shall expose a **protocol** that defines its public behaviour.

Consumers shall depend only on the protocol, never on a concrete implementation.

Concrete implementations satisfy the protocol and may be replaced without affecting the rest of the application.

For example:

```text
DocumentProcessor
        │
        ▼
Chunker (Protocol)
        ▲
        │
 ┌──────┴──────────┐
 │                 │
 ▼                 ▼
SimpleChunker   FutureChunker
```

The same pattern applies to all processing subsystems.

Examples include:

- PDFRenderer
- OCREngine
- Extractor
- Chunker
- EmbeddingEngine

Concrete implementations are created by the application's composition root and injected into consumers through their constructors.

---

# Rationale

Using protocols provides a clear separation between behaviour and implementation.

Consumers describe **what** they require rather than **how** the work is performed.

This keeps subsystems independent and allows implementations to evolve over time.

The architecture follows the Dependency Inversion Principle:

> High-level modules should not depend on low-level modules. Both should depend on abstractions.

Protocols become the stable contracts of the processing pipeline.

---

# Alternatives Considered

## Option 1: Direct Concrete Dependencies

Example:

```python
processor = DocumentProcessor(
    SimpleChunker(),
    SentenceTransformerEmbeddingEngine(),
)
```

### Advantages

- Simple to understand.
- Less initial code.
- Fewer files.

### Disadvantages

- Tight coupling.
- Difficult to replace implementations.
- Difficult to test.
- Violates the Dependency Inversion Principle.
- Consumers become responsible for implementation choices.

This option was rejected.

---

## Option 2: Abstract Base Classes (ABCs)

Example:

```python
class Chunker(ABC):
    @abstractmethod
    def chunk(...):
        ...
```

### Advantages

- Familiar object-oriented pattern.
- Explicit inheritance.

### Disadvantages

- Requires inheritance.
- Less flexible than structural typing.
- Couples implementations to a base class.
- Adds unnecessary constraints for this project.

Protocols provide the required behaviour with fewer restrictions.

This option was rejected.

---

## Option 3: Protocol-Based Interfaces

Example:

```python
class Chunker(Protocol):
    def chunk(...):
        ...
```

### Advantages

- Loose coupling.
- Structural typing.
- Easy dependency injection.
- Easy replacement of implementations.
- Excellent support for testing.
- Works naturally with fake implementations.
- Keeps consumers implementation-independent.

### Disadvantages

- Slightly more initial design work.
- Requires familiarity with Python protocols.

This option was accepted.

---

# Consequences

## Positive

### Loose Coupling

Subsystems remain independent of concrete implementations.

Replacing one implementation does not require changes to consumers.

---

### Testability

Protocols make it straightforward to substitute fake implementations during testing.

This enables:

- Contract tests
- Unit tests
- Integration tests

without relying on external libraries or expensive processing.

---

### Extensibility

New implementations can be added without modifying existing consumers.

For example:

```text
EmbeddingEngine

        ▲

 ┌──────┼─────────────┐
 │      │             │

SentenceTransformer
ONNX
CloudEmbedding
```

Each implementation satisfies the same protocol.

---

### Dependency Injection

Dependencies can be supplied externally through constructors.

This keeps object creation separate from business logic and enables a clean composition root.

---

### Stable Public Contracts

Protocols become the public contracts of each subsystem.

Consumers rely only on the behaviour described by the protocol, allowing implementations to evolve independently.

---

## Negative

Additional files are required for each subsystem.

Developers unfamiliar with protocols may require a short learning period.

These costs are considered small compared to the long-term architectural benefits.

---

# Scope

This decision applies to every processing subsystem.

Examples include:

- Rendering
- OCR
- Extraction
- Chunking
- Embedding
- Persistence
- Retrieval
- Reranking

Future processing subsystems should follow the same architectural pattern.

---

# Related Documents

- `docs/architecture/processing_architecture.md`
- `docs/architecture/coding_standards.md`
- `docs/architecture/testing_strategy.md`

---

# Related ADRs

- ADR-002: Immutable Domain Models
- ADR-003: Test-Driven Subsystems
- ADR-005: Dependency Injection
- ADR-006: Composition Root

---

# Notes

This ADR establishes one of the foundational architectural principles of ManualAI.

By standardizing communication through protocols, the project gains flexibility, maintainability, and testability while remaining independent of specific implementations. Future architectural decisions build upon this principle.
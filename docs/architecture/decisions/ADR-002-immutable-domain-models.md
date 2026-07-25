# ADR-002: Immutable Domain Models

## Status

Accepted

## Date

2026-07-25

---

# Context

ManualAI is implemented as a pipeline of processing stages.

Each stage transforms one artifact into another. Examples include:

```text
Manual
    │
    ▼
ExtractionResult
    │
    ▼
DocumentChunk
    │
    ▼
Embedding
```

These artifacts represent the output of each processing stage and are exchanged between independent subsystems.

An important architectural decision is whether these artifacts should be mutable objects that can be modified after creation, or immutable value objects whose state never changes.

Mutable objects can make implementation easier in some situations, but they also introduce the possibility of accidental modification, hidden side effects, and shared mutable state between components.

Because processing artifacts are passed between multiple independent subsystems, the project requires a predictable and reliable representation of data.

---

# Decision

All processing artifacts shall be implemented as immutable value objects.

Every processing artifact shall:

- Be implemented as a dataclass.
- Use `frozen=True`.
- Use `slots=True`.
- Contain only data.
- Contain no business logic.
- Contain no infrastructure code.
- Be immutable after creation.

Example:

```python
@dataclass(frozen=True, slots=True)
class DocumentChunk:
    chunk_id: int
    text: str
    page_numbers: tuple[int, ...]
    start_offset: int
    end_offset: int
```

The same principle applies to all processing artifacts throughout the project.

Examples include:

- RenderedPage
- OCRResult
- ExtractionResult
- DocumentChunk
- Embedding

---

# Rationale

A processing artifact represents the result of a completed processing stage.

Once that stage has finished, its output should not change.

Making artifacts immutable ensures that every subsystem receives exactly the same data that the previous subsystem produced.

This makes the processing pipeline easier to understand, easier to test, and less prone to subtle bugs caused by unintended modification.

The project treats these artifacts as **value objects**.

A value object is defined entirely by the values it contains rather than by its identity or lifecycle.

---

# Alternatives Considered

## Option 1: Mutable Objects

Example:

```python
@dataclass
class DocumentChunk:
    text: str
```

### Advantages

- Easy to modify after creation.
- Familiar programming model.
- Slightly simpler in some workflows.

### Disadvantages

- Shared mutable state.
- Hidden side effects.
- Difficult debugging.
- Objects may change unexpectedly as they move through the processing pipeline.
- Increased coupling between subsystems.

This option was rejected.

---

## Option 2: Immutable Dataclasses

Example:

```python
@dataclass(frozen=True, slots=True)
class DocumentChunk:
    ...
```

### Advantages

- Predictable behaviour.
- No accidental mutation.
- Easier reasoning about program state.
- Thread-safe by design.
- Excellent support for testing.
- Clearly communicates ownership of data.
- Encourages functional-style processing.

### Disadvantages

- Modifications require creating a new object.
- Developers must think in terms of transformations rather than mutation.

These trade-offs are considered acceptable for a processing pipeline.

This option was accepted.

---

# Consequences

## Positive

### Predictability

Processing artifacts never change after they are created.

Every subsystem receives exactly the same data that the previous subsystem produced.

---

### Thread Safety

Immutable objects can safely be shared between threads because they cannot be modified after construction.

This provides a solid foundation for future parallel processing.

---

### Easier Testing

Tests become simpler because objects cannot change unexpectedly.

Assertions remain valid throughout the lifetime of a test.

---

### Clear Data Ownership

Each processing stage owns the data it produces.

Later stages cannot modify earlier artifacts.

Instead, they create new artifacts representing their own output.

---

### Reduced Side Effects

Immutable objects eliminate an entire class of bugs related to accidental mutation and shared state.

---

### Better Separation Between Stages

Each stage becomes a pure transformation.

```text
Input Artifact

        │

        ▼

Processing Stage

        │

        ▼

Output Artifact
```

Earlier stages remain untouched once processing has completed.

---

## Negative

Creating modified data requires constructing a new object rather than editing an existing one.

Developers unfamiliar with immutable programming may require a short learning period.

These costs are considered small compared to the improvements in correctness and maintainability.

---

# Scope

This decision applies to every processing artifact within the project.

Examples include:

- RenderedPage
- OCRResult
- ExtractionResult
- DocumentChunk
- Embedding
- SearchResult
- Future processing artifacts

Future processing stages should continue to use immutable value objects unless a strong architectural reason exists to do otherwise.

---

# Related Documents

- `docs/architecture/processing_architecture.md`
- `docs/architecture/coding_standards.md`
- `docs/architecture/testing_strategy.md`

---

# Related ADRs

- ADR-001: Protocol-Based Architecture
- ADR-003: Test-Driven Subsystems
- ADR-004: Processing Pipeline Artifacts
- ADR-005: Dependency Injection

---

# Decision Drivers

- Predictability
- Correctness
- Thread Safety
- Testability
- Maintainability
- Simplicity

---

# Notes

Immutability is one of the fundamental design principles of ManualAI.

By representing processing artifacts as immutable value objects, every stage of the processing pipeline becomes a pure transformation from one artifact to the next. This eliminates shared mutable state, improves reliability, and establishes a consistent programming model across the entire application.
# ADR-007: Exception Hierarchy

## Status

Accepted

## Date

2026-07-25

---

# Context

Each processing subsystem in ManualAI performs a distinct responsibility.

Examples include:

- Rendering
- OCR
- Extraction
- Chunking
- Embedding

Each subsystem can encounter failures that are specific to its domain.

Examples include:

- PDF rendering failed.
- OCR engine unavailable.
- Extraction failed.
- Embedding model could not be loaded.

Without a structured exception hierarchy, these failures become difficult to identify and handle consistently.

Using generic exceptions also makes it harder for higher layers of the application to determine whether an error is expected, recoverable, or should terminate processing.

The project requires a consistent strategy for representing and propagating errors.

---

# Decision

Every processing subsystem shall define its own exception hierarchy.

Each subsystem shall expose:

- One base exception.
- Zero or more specific exceptions derived from the base exception.

Example:

```python
class OCRException(Exception):
    """Base exception for OCR failures."""


class OCRInitializationError(OCRException):
    """OCR engine could not be initialized."""


class OCRProcessingError(OCRException):
    """OCR failed while processing an image."""
```

Subsystem implementations shall raise subsystem-specific exceptions rather than generic exceptions whenever an expected operational failure occurs.

Unexpected programming errors should not be wrapped unnecessarily.

---

# Rationale

A subsystem's exception hierarchy becomes part of its public contract.

Consumers can catch the subsystem's base exception when they want to handle any subsystem failure.

They can catch more specific exceptions when different recovery strategies are required.

This keeps error handling predictable while preserving detailed failure information.

---

# Exception Hierarchy

Each subsystem follows the same structure.

```text
Exception
    │
    ▼
SubsystemException
    │
    ├───────────────┐
    ▼               ▼
SpecificErrorA   SpecificErrorB
```

Examples:

```text
OCRException
    ├── OCRInitializationError
    └── OCRProcessingError

ExtractionException
    ├── UnsupportedDocumentError
    └── ExtractionFailedError

EmbeddingException
    ├── ModelLoadError
    └── EmbeddingGenerationError
```

---

# Exception Propagation

Subsystems should translate infrastructure-specific exceptions into subsystem exceptions.

Example:

```text
TesseractError

↓

OCRProcessingError
```

Higher layers remain independent of implementation details.

Exceptions should only be translated once at the subsystem boundary.

---

# Error Boundaries

Each subsystem forms an error boundary.

Inside the subsystem:

- External library exceptions may occur.

Outside the subsystem:

- Consumers should only observe subsystem exceptions.

Example:

```text
PyMuPDF

↓

RenderingException

↓

DocumentProcessor
```

The processing pipeline therefore depends only on ManualAI's exception hierarchy rather than external libraries.

---

# Alternatives Considered

## Option 1: Generic Exceptions

Raise standard Python exceptions.

Example:

```python
raise RuntimeError(...)
```

### Advantages

- Minimal code.
- No additional exception classes.

### Disadvantages

- Poor error categorization.
- Difficult recovery.
- Weak public API.
- Infrastructure details leak into higher layers.

This option was rejected.

---

## Option 2: Library Exceptions

Expose exceptions raised by third-party libraries.

### Advantages

- No translation required.
- Full implementation detail available.

### Disadvantages

- Tight coupling.
- Public API depends on external libraries.
- Changing libraries becomes a breaking change.

This option was rejected.

---

## Option 3: Subsystem Exception Hierarchy

Each subsystem exposes its own exception hierarchy.

### Advantages

- Stable public API.
- Loose coupling.
- Consistent error handling.
- Better testing.
- Easier replacement of implementations.
- Clear subsystem boundaries.

### Disadvantages

- Additional exception classes.
- Minor translation code at subsystem boundaries.

These costs are considered small compared to the architectural benefits.

This option was accepted.

---

# Consequences

## Positive

### Stable Public API

Consumers depend on ManualAI exceptions rather than third-party libraries.

---

### Better Error Handling

Consumers can catch:

```python
except OCRException:
    ...
```

or

```python
except OCRProcessingError:
    ...
```

depending on the required level of specificity.

---

### Loose Coupling

Replacing a library does not require changing exception handling outside the subsystem.

---

### Better Testing

Tests can verify expected failures using subsystem exceptions without depending on implementation details.

---

### Clear Error Boundaries

Each subsystem owns the translation of infrastructure errors into domain-specific failures.

---

## Negative

Every subsystem requires additional exception classes.

Infrastructure exceptions may need to be translated into subsystem exceptions.

These costs are considered acceptable.

---

# Scope

This decision applies to every processing subsystem.

Examples include:

- Rendering
- OCR
- Extraction
- Chunking
- Embedding
- Retrieval
- Persistence
- Vector Storage

Each subsystem should expose one base exception and any additional exceptions required by its domain.

---

# Related Documents

- `docs/architecture/processing_architecture.md`
- `docs/architecture/coding_standards.md`

---

# Related ADRs

- ADR-001: Protocol-Based Architecture
- ADR-003: Test-Driven Subsystems
- ADR-009: Public API Boundaries
- ADR-010: Processing Pipeline Orchestration

---

# Decision Drivers

- Consistency
- Maintainability
- Loose Coupling
- Stable Public API
- Testability
- Clear Error Handling

---

# Notes

Every processing subsystem defines its own exception hierarchy, representing the failures that belong to its domain.

Subsystems translate implementation-specific failures into ManualAI exceptions at their boundaries, preventing external libraries from becoming part of the application's public API.

This approach creates clear error boundaries, simplifies testing, and allows implementations to evolve without affecting consumers.
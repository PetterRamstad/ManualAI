# ADR-009: Public API Boundaries

## Status

Accepted

## Date

2026-07-25

---

# Context

Each processing subsystem in ManualAI consists of multiple Python modules.

For example:

```text
ocr/
    __init__.py
    exceptions.py
    protocol.py
    configuration.py
    tesseract.py
    _internal.py
```

Without clearly defined public boundaries, consumers may import internal implementation details directly.

Example:

```python
from app.processing.ocr.tesseract import TesseractEngine
```

instead of

```python
from app.processing.ocr import TesseractEngine
```

When internal modules become part of the application's implicit API, future refactoring becomes more difficult because external code depends on implementation details.

The project requires a consistent strategy for exposing subsystem functionality while keeping implementation details encapsulated.

---

# Decision

Every subsystem shall explicitly define its public API.

The subsystem's `__init__.py` file represents its public interface.

Only objects intended for external use shall be exported through:

- `__init__.py`
- `__all__`

Consumers should import only from the subsystem package.

Example:

```python
from app.processing.ocr import (
    OCREngine,
    OCRException,
    TesseractEngine,
)
```

Internal modules are considered implementation details and may change without notice.

---

# Rationale

A clearly defined public API separates a subsystem's contract from its implementation.

Consumers depend only on the exported interface rather than the internal module structure.

This allows implementations to evolve without affecting the rest of the application.

The `__init__.py` file becomes the single entry point for the subsystem.

---

# Public API

The public API consists only of exported symbols.

Example:

```text
ocr/
    __init__.py
```

Exports:

- OCREngine
- OCRException
- OCRProcessingError
- TesseractEngine
- TesseractEngineConfiguration

Everything else is internal.

---

# Internal Modules

Modules that are not exported are considered private implementation details.

Examples include:

- helper functions
- utility classes
- implementation-specific modules
- adapter code

These modules may be reorganized, renamed, or replaced without affecting consumers.

---

# Encapsulation

Consumers should never depend on the internal layout of a subsystem.

Good:

```python
from app.processing.chunking import SimpleChunker
```

Bad:

```python
from app.processing.chunking.simple_chunker import SimpleChunker
```

The first import depends only on the subsystem's public API.

The second depends on its internal implementation.

---

# Alternatives Considered

## Option 1: No Public Boundary

Allow imports from any module.

### Advantages

- Minimal setup.
- Direct access to every implementation.

### Disadvantages

- Internal modules become part of the API.
- Difficult refactoring.
- Tight coupling.
- Weak encapsulation.

This option was rejected.

---

## Option 2: Package-Level Public API

Expose only selected symbols through `__init__.py`.

Use `__all__` to define the intended public interface.

### Advantages

- Clear public interface.
- Strong encapsulation.
- Easier refactoring.
- Stable imports.
- Better discoverability.

### Disadvantages

- Slightly more maintenance.
- Requires updating exports when new public types are added.

These costs are considered acceptable.

This option was accepted.

---

# Consequences

## Positive

### Stable Imports

Consumers import from one location regardless of the internal module structure.

---

### Better Encapsulation

Implementation details remain private to the subsystem.

---

### Easier Refactoring

Internal modules can be reorganized without breaking consumers.

---

### Clear Documentation

The contents of `__init__.py` define exactly what the subsystem exposes.

---

### Improved Discoverability

Developers can quickly understand the capabilities of a subsystem by inspecting its package interface.

---

## Negative

Every subsystem must maintain its exported symbols.

Developers must intentionally decide whether new classes are public or internal.

This additional discipline is considered beneficial.

---

# Scope

This decision applies to every subsystem.

Examples include:

- Rendering
- OCR
- Extraction
- Chunking
- Embedding
- Retrieval
- Persistence

Each subsystem should expose a single, well-defined package interface.

---

# Related Documents

- `docs/architecture/processing_architecture.md`
- `docs/architecture/coding_standards.md`

---

# Related ADRs

- ADR-001: Protocol-Based Architecture
- ADR-003: Test-Driven Subsystems
- ADR-007: Exception Hierarchy

---

# Decision Drivers

- Encapsulation
- Maintainability
- Stable Public APIs
- Loose Coupling
- Discoverability
- Simplicity

---

# Notes

The `__init__.py` file is the public face of a subsystem.

By exposing only intentionally supported symbols through the package interface, ManualAI prevents consumers from depending on implementation details, enabling internal refactoring while preserving a stable and well-defined public API.
# ManualAI Coding Standards

## Purpose

This document defines the coding standards used throughout the ManualAI project.

The goals are to:

- Keep the codebase consistent.
- Improve readability.
- Reduce bugs.
- Make future development predictable.
- Encourage clean architecture.

These standards apply to all new code unless there is a strong reason to deviate.

---

# General Principles

## Prefer readability over cleverness

Code is read far more often than it is written.

Choose the implementation that is easiest to understand.

Prefer:

```python
if value is None:
    ...
```

instead of overly compact expressions.

---

## Explicit is better than implicit

Prefer explicit code over hidden behavior.

Examples:

- Explicit constructors.
- Explicit dependency injection.
- Explicit configuration.
- Explicit return types.

Avoid hidden side effects.

---

## Keep functions small

Functions should usually perform one task.

Good:

```python
extract_text()

chunk_document()

generate_embeddings()
```

Avoid functions that perform multiple unrelated operations.

---

## Single Responsibility Principle

Every class should have exactly one responsibility.

Good:

```
PdfRenderer
```

renders pages.

```
Chunker
```

creates chunks.

```
EmbeddingEngine
```

creates embeddings.

Avoid classes that both process data and persist data.

---

# File Organization

Every processing subsystem should follow this structure.

```text
subsystem/
│
├── __init__.py
├── models.py
├── configuration.py
├── protocol.py
├── exceptions.py
└── implementation.py
```

Use subsystem-specific protocol names where appropriate.

Examples:

```
chunker.py
ocr_engine.py
embedding_engine.py
```

---

# Imports

Imports should follow this order.

```python
# Standard library

# Third-party packages

# Local application imports
```

Example:

```python
from dataclasses import dataclass

from sentence_transformers import SentenceTransformer

from app.processing.chunking.models import DocumentChunk
```

Avoid wildcard imports.

Never use:

```python
from module import *
```

---

# Dataclasses

Domain models should use immutable dataclasses.

Example:

```python
@dataclass(frozen=True, slots=True)
class Embedding:
    ...
```

Use:

- `frozen=True`
- `slots=True`

unless there is a specific reason not to.

---

# Type Hints

All public methods should include type hints.

Example:

```python
def embed(
    self,
    chunks: tuple[DocumentChunk, ...],
) -> tuple[Embedding, ...]:
```

Avoid using `Any` whenever possible.

Prefer concrete types.

---

# Protocols

Protocols define subsystem behavior.

Consumers should depend on protocols rather than implementations.

Good:

```python
EmbeddingEngine
```

Avoid:

```python
SentenceTransformerEmbeddingEngine
```

outside the composition root.

---

# Configuration

Every production implementation should have an immutable configuration object.

Example:

```python
SentenceTransformerConfiguration
```

Configuration should:

- Be immutable.
- Have sensible defaults.
- Contain implementation-specific settings only.

---

# Dependency Injection

Dependencies should always be injected.

Good:

```python
DocumentProcessor(
    extractor,
    chunker,
    embedding_engine,
)
```

Avoid:

```python
self.chunker = SimpleChunker()
```

inside constructors.

---

# Exceptions

Every subsystem should define its own exception hierarchy.

Example:

```
EmbeddingError
EmbeddingGenerationError
EmbeddingModelLoadError
```

Do not raise generic exceptions from production code.

Prefer subsystem-specific exceptions.

---

# Public APIs

Export only the intended public interface.

Example:

```python
__all__ = [
    "Embedding",
    "EmbeddingEngine",
]
```

Hide implementation details.

---

# External Libraries

External libraries belong only inside concrete implementations.

Allowed:

```
SentenceTransformerEmbeddingEngine
```

Not allowed:

```
Embedding
EmbeddingEngine
```

The domain layer should not depend on third-party packages.

---

# Immutability

Prefer immutable objects.

Examples:

Use:

```python
tuple
```

instead of

```python
list
```

for returned collections.

Domain models should never be mutable.

---

# Naming Conventions

Use descriptive names.

Good:

```
SentenceTransformerEmbeddingEngine
```

Better than:

```
EmbeddingProcessor
```

Avoid abbreviations unless they are widely understood.

---

# Docstrings

Public classes and methods should include concise docstrings.

Example:

```python
"""Generate semantic embeddings for document chunks."""
```

Avoid repeating the method name.

---

# Testing

Every subsystem should contain:

- Fake implementation
- Contract tests
- Implementation tests
- Integration tests

Tests should be deterministic.

Avoid randomness.

---

# Fake Implementations

Fakes should:

- Return predefined values.
- Record calls.
- Support configurable exceptions.
- Never perform real work.

Fakes should remain simple.

---

# Contract Tests

Contract tests define the protocol.

They verify:

- Return types.
- Ordering.
- Exception propagation.
- Configuration.

They do not verify implementation details.

---

# Implementation Tests

Implementation tests verify production behavior.

Examples:

- Default configuration.
- Custom configuration.
- Empty input.
- Multiple items.
- Correct output.
- Exception propagation.

---

# Integration Tests

Integration tests verify communication between subsystems.

Examples:

```
DocumentProcessor

↓

Chunker

↓

EmbeddingEngine
```

---

# Processing Artifacts

Each processing stage owns one immutable artifact.

Artifacts should contain only:

- Information produced by that stage.
- The minimum identifier required to connect to previous stages.

Do not duplicate data between artifacts.

---

# Composition Root

Concrete implementations should only be instantiated in the application composition root.

The rest of the application should depend only on protocols.

---

# Logging

Log meaningful events.

Do not log:

- Every function call.
- Large objects.
- Embedding vectors.
- Raw document contents.

Logs should help diagnose failures without exposing unnecessary data.

---

# Performance

Optimize only after correctness.

Prefer:

- Simple algorithms.
- Clear code.
- Correctness.

Measure performance before optimizing.

---

# Code Reviews

Before merging new code, verify:

- [ ] Ruff passes.
- [ ] All tests pass.
- [ ] New code follows project architecture.
- [ ] Public APIs remain stable.
- [ ] Dependencies are injected.
- [ ] No unnecessary coupling introduced.
- [ ] Domain models remain immutable.
- [ ] External libraries remain isolated.
- [ ] New subsystem follows the standard layout.
- [ ] Documentation updated if architecture changed.

---

# Development Workflow

Every new processing subsystem should follow the same workflow.

1. Design immutable domain model.
2. Define protocol.
3. Create immutable configuration.
4. Define exceptions.
5. Export public API.
6. Implement fake.
7. Write contract tests.
8. Write implementation tests.
9. Implement production class.
10. Integrate into DocumentProcessor.
11. Update composition root.
12. Write integration tests.
13. Run Ruff.
14. Run full test suite.
15. Review naming and documentation.

Following this workflow ensures that every subsystem remains consistent with the overall ManualAI architecture.
# ManualAI Processing Architecture

## Purpose

This document defines the architectural principles used throughout the ManualAI project. Every new processing subsystem should follow these guidelines unless there is a strong architectural reason not to.

---

# Core Design Philosophy

ManualAI is built as a pipeline of independent processing stages.

Each stage:

- Has a single responsibility.
- Accepts immutable domain models.
- Produces immutable domain models.
- Does not depend on future stages.
- Does not expose implementation details.

The overall goal is to keep the system modular, testable, and easy to extend.

---

# Processing Pipeline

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
    │
    ▼
Embedding Repository
    │
    ▼
Vector Store
    │
    ▼
SearchResult
    │
    ▼
Reranker
    │
    ▼
LLM
```

Every stage transforms one immutable artifact into another.

---

# Architectural Principles

## 1. Immutable Domain Models

Every subsystem owns one immutable domain model.

Examples:

- RenderedPage
- OCRResult
- ExtractionResult
- DocumentChunk
- Embedding

Domain models:

- Are immutable (`@dataclass(frozen=True, slots=True)`).
- Contain no business logic.
- Contain no infrastructure code.
- Contain no third-party dependencies.

---

## 2. Single Responsibility

Every subsystem performs exactly one task.

Examples:

| Subsystem | Responsibility |
|-----------|----------------|
| Rendering | Convert PDF pages into images |
| OCR | Convert images into text |
| Extraction | Extract structured document content |
| Chunking | Split extracted text into chunks |
| Embedding | Convert chunks into semantic vectors |

Future subsystems should follow the same principle.

---

## 3. One Artifact Per Stage

Each processing stage produces exactly one new artifact.

Artifacts should contain only:

- Information created by that stage.
- The minimum identifier required to relate it to the previous stage.

Example:

### DocumentChunk

```text
chunk_id
text
page_numbers
start_offset
end_offset
```

### Embedding

```text
chunk_id
model_name
vector
```

The `Embedding` object should **not** duplicate:

- Text
- Page numbers
- Offsets

Those belong to `DocumentChunk`.

This prevents:

- Duplicated state
- Inconsistent data
- Unnecessary memory usage

---

## 4. Protocol-Based Architecture

Subsystems communicate through protocols instead of concrete implementations.

Example:

```
EmbeddingEngine
```

instead of

```
SentenceTransformerEmbeddingEngine
```

Consumers depend only on the protocol.

Concrete implementations are interchangeable.

---

## 5. Immutable Configuration

Every production implementation owns an immutable configuration object.

Examples:

- TesseractEngineConfiguration
- SimpleChunkerConfiguration
- SentenceTransformerConfiguration

Configuration objects:

- Are immutable.
- Contain implementation-specific settings.
- Are injected into implementations.

---

## 6. Production Implementations

Each subsystem begins with one production implementation.

Examples:

- PyMuPDFRenderer
- TesseractEngine
- PdfPlumberExtractor
- SimpleChunker
- SentenceTransformerEmbeddingEngine

Additional implementations may be added later without changing the protocol.

---

## 7. Fake Implementations

Every subsystem has a fake implementation for testing.

Fakes:

- Return predefined results.
- Optionally raise predefined exceptions.
- Record calls.
- Expose `call_count`.

Fakes never perform real work.

---

## 8. Dependency Injection

Subsystems never create their own dependencies.

Dependencies are injected through constructors.

Example:

```text
DocumentProcessor
        │
        ├── Extractor
        ├── Chunker
        └── EmbeddingEngine
```

This allows:

- Testing
- Mocking
- Future replacements

---

## 9. Composition Root

Object construction is centralized.

Concrete implementations are created only in the application composition root.

The rest of the project depends only on protocols.

---

## 10. Clean Dependency Direction

Dependencies always point downward.

```text
DocumentProcessor
        │
        ▼
EmbeddingEngine
        │
        ▼
SentenceTransformerEmbeddingEngine
        │
        ▼
sentence-transformers
```

The domain layer never depends on external libraries.

---

## 11. External Libraries

External libraries belong only inside concrete implementations.

Allowed examples:

- sentence-transformers
- pdfplumber
- PyMuPDF
- pytesseract

Not allowed inside:

- models
- protocols
- configuration
- exceptions

---

## 12. Public APIs

Each subsystem exports only its public interface.

Example:

```python
Embedding
EmbeddingEngine
SentenceTransformerConfiguration
SentenceTransformerEmbeddingEngine
EmbeddingError
```

Internal implementation details remain private.

---

# Standard Subsystem Layout

Every new processing subsystem should follow the same structure.

```text
subsystem/
│
├── __init__.py
├── models.py
├── configuration.py
├── protocol.py (or subsystem-specific protocol file)
├── exceptions.py
└── implementation.py
```

Current naming convention:

| Subsystem | Protocol File |
|-----------|---------------|
| Rendering | pdf_renderer.py |
| OCR | ocr_engine.py |
| Chunking | chunker.py |
| Embedding | embedding_engine.py |

Maintain the naming convention for future subsystems.

---

# Testing Strategy

Every subsystem follows the same implementation order.

1. Domain model
2. Protocol
3. Configuration
4. Exceptions
5. Public API
6. Fake implementation
7. Contract tests
8. Implementation tests
9. Production implementation
10. Integration into `DocumentProcessor`
11. Composition root
12. Integration tests
13. Cleanup

---

# Contract Tests

Contract tests define the behavior of the protocol.

They verify:

- Return types
- Exposed configuration
- Ordering
- Exception propagation

They **do not** verify implementation details.

---

# Implementation Tests

Implementation tests verify production behavior.

Examples:

- Default configuration
- Custom configuration
- Empty input
- Multiple items
- Output correctness
- Exception propagation

---

# Integration Tests

Integration tests verify subsystem interaction.

Example:

```text
DocumentProcessor
        │
        ▼
Chunker
        │
        ▼
EmbeddingEngine
```

---

# Architectural Checklist

Before implementing a new subsystem, answer the following questions.

## Domain

- [ ] What is the immutable domain model?
- [ ] What information is produced by this stage?
- [ ] Does the model contain only information produced by this stage?

## Protocol

- [ ] What protocol defines the subsystem?
- [ ] Is the protocol independent of implementation?
- [ ] Are dependencies injected through the protocol?

## Configuration

- [ ] What immutable configuration controls the implementation?
- [ ] Are sensible defaults provided?

## Implementation

- [ ] What is the first production implementation?
- [ ] Does it depend only on the protocol?
- [ ] Are external libraries isolated?

## Testing

- [ ] What fake supports testing?
- [ ] What contract defines expected behavior?
- [ ] What implementation tests verify correctness?
- [ ] What integration tests verify pipeline behavior?

## Integration

- [ ] How does this subsystem fit into the processing pipeline?
- [ ] Does it preserve the public API?
- [ ] Is construction centralized in the composition root?

---

# Future Development

Future processing stages should extend the pipeline without modifying existing subsystems.

Planned stages include:

1. Embedding Persistence
2. Vector Store
3. Retrieval
4. Reranking
5. LLM Integration

These architectural principles should continue to apply to every new subsystem.
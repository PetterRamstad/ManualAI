# ADR-008: Configuration Objects

## Status

Accepted

## Date

2026-07-25

---

# Context

Many processing subsystem implementations require configurable behaviour.

Examples include:

- OCR language
- Rendering DPI
- Chunk size
- Chunk overlap
- Embedding model
- Batch size

Without a consistent configuration strategy, these values can become scattered throughout constructors, global constants, or implementation logic.

This makes implementations harder to understand, harder to test, and more difficult to configure consistently.

The project requires a standardized way to represent implementation-specific configuration.

---

# Decision

Every production implementation shall use an immutable configuration object.

Configuration objects shall:

- Be implemented as dataclasses.
- Use `frozen=True`.
- Use `slots=True`.
- Contain only configuration values.
- Define sensible default values whenever possible.
- Contain no business logic.

Example:

```python
@dataclass(frozen=True, slots=True)
class TesseractEngineConfiguration:
    language: str = "eng"
    dpi: int = 300
    executable_path: Path | None = None
```

Each implementation receives its configuration through its constructor.

Example:

```python
engine = TesseractEngine(
    configuration=TesseractEngineConfiguration()
)
```

Configuration belongs to implementations, not protocols.

---

# Rationale

Configuration determines how a specific implementation behaves.

It should therefore be separated from both business logic and subsystem contracts.

Representing configuration as immutable value objects makes implementation behaviour explicit and predictable.

Configuration can easily be reused, compared, tested, and shared without introducing mutable state.

---

# Configuration Ownership

Protocols define behaviour.

Implementations define configuration.

Example:

```text
OCRExtractor (Protocol)

↓

TesseractOCRExtractor

↓

TesseractEngineConfiguration
```

Different implementations of the same protocol may define different configuration objects.

---

# Default Values

Configuration objects should provide sensible defaults whenever possible.

Example:

```python
configuration = TesseractEngineConfiguration()
```

This allows implementations to work out of the box while still permitting customization when necessary.

Defaults should represent the recommended behaviour for the implementation.

---

# Alternatives Considered

## Option 1: Constructor Parameters

Pass every configuration value directly to the constructor.

Example:

```python
engine = TesseractEngine(
    language="eng",
    dpi=300,
)
```

### Advantages

- Simple for small implementations.
- Fewer classes.

### Disadvantages

- Long constructor signatures.
- Poor scalability.
- Configuration scattered across call sites.
- Difficult to reuse configuration.

This option was rejected.

---

## Option 2: Global Configuration

Store configuration in module-level constants or global settings.

### Advantages

- Central configuration.
- Easy initial setup.

### Disadvantages

- Hidden dependencies.
- Difficult testing.
- Shared mutable state.
- Limited flexibility.

This option was rejected.

---

## Option 3: Immutable Configuration Objects

Represent configuration using dedicated immutable value objects.

### Advantages

- Explicit configuration.
- Reusable.
- Immutable.
- Easy testing.
- Cleaner constructors.
- Supports sensible defaults.
- Clear separation from business logic.

### Disadvantages

- Additional configuration classes.
- Slightly more boilerplate.

These costs are considered acceptable.

This option was accepted.

---

# Consequences

## Positive

### Explicit Behaviour

Implementation behaviour is determined by a single configuration object.

Configuration is visible rather than hidden.

---

### Immutability

Configuration cannot change after construction.

Every implementation behaves consistently throughout its lifetime.

---

### Reusability

The same configuration object can be shared safely between multiple instances.

Example:

```python
configuration = SimpleChunkerConfiguration()

chunker_a = SimpleChunker(configuration)
chunker_b = SimpleChunker(configuration)
```

---

### Better Testing

Tests can construct configurations that represent specific scenarios without modifying implementation code.

---

### Cleaner Constructors

Constructors remain concise even when implementations expose many configurable options.

---

### Separation of Concerns

Business logic remains independent of configuration management.

---

## Negative

Each configurable implementation requires an additional configuration class.

This is considered a small cost for improved clarity and maintainability.

---

# Scope

This decision applies to every configurable production implementation.

Examples include:

- PyMuPDFRendererConfiguration
- TesseractEngineConfiguration
- SimpleChunkerConfiguration
- SentenceTransformerConfiguration

Implementations with no configurable behaviour do not require a configuration object.

Protocols do not define configuration.

---

# Related Documents

- `docs/architecture/processing_architecture.md`
- `docs/architecture/coding_standards.md`

---

# Related ADRs

- ADR-001: Protocol-Based Architecture
- ADR-002: Immutable Domain Models
- ADR-005: Dependency Injection
- ADR-006: Composition Root

---

# Decision Drivers

- Explicitness
- Immutability
- Maintainability
- Testability
- Separation of Concerns
- Consistency

---

# Notes

Configuration objects define how a specific implementation behaves without becoming part of its business logic or public protocol.

By representing configuration as immutable value objects with sensible defaults, ManualAI keeps implementation behaviour explicit, predictable, and easy to test while allowing individual implementations to evolve independently.
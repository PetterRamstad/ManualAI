# ADR-005: Dependency Injection

## Status

Accepted

## Date

2026-07-25

---

# Context

ManualAI is composed of independent processing subsystems that collaborate to process documents.

Examples include:

- Rendering
- OCR
- Extraction
- Chunking
- Embedding

These subsystems depend on one another, but they should remain independently testable and replaceable.

An important architectural question is how these dependencies should be provided.

Possible approaches include:

- Constructing dependencies directly.
- Looking up dependencies from a global registry.
- Using singleton objects.
- Injecting dependencies from outside the subsystem.

The project requires an approach that minimizes coupling while maximizing flexibility and testability.

---

# Decision

Dependencies shall be provided through constructor injection.

Classes declare the dependencies they require through their constructors.

They do not create, locate, or manage those dependencies themselves.

Example:

```python
class DefaultDocumentProcessor:

    def __init__(
        self,
        extractor: Extractor,
        chunker: Chunker,
        embedding_engine: EmbeddingEngine,
    ):
        ...
```

The object creating the `DefaultDocumentProcessor` is responsible for providing these dependencies.

Constructors declare requirements.

They do not satisfy them.

---

# Rationale

Dependency injection separates object behaviour from object construction.

Each class focuses solely on its own responsibility.

Dependencies become explicit rather than hidden.

This makes the architecture:

- easier to understand
- easier to test
- easier to extend
- easier to maintain

Consumers depend on abstractions rather than implementations, supporting the Dependency Inversion Principle established in ADR-001.

---

# Alternatives Considered

## Option 1: Direct Construction

Each class creates its own dependencies.

Example:

```python
class DefaultDocumentProcessor:

    def __init__(self):
        self.chunker = SimpleChunker()
```

### Advantages

- Simple.
- Minimal setup.

### Disadvantages

- Tight coupling.
- Difficult testing.
- Difficult replacement of implementations.
- Violates Dependency Inversion.
- Hidden dependencies.

This option was rejected.

---

## Option 2: Service Locator

Dependencies are retrieved from a global registry.

Example:

```python
chunker = ServiceLocator.get(Chunker)
```

### Advantages

- Flexible registration.
- Fewer constructor arguments.

### Disadvantages

- Hidden dependencies.
- Harder to understand.
- Harder to test.
- Runtime failures if dependencies are missing.
- Global state.

This option was rejected.

---

## Option 3: Singleton Objects

Subsystems share globally accessible instances.

Example:

```python
chunker = Chunker.instance()
```

### Advantages

- Easy access.
- Single shared instance.

### Disadvantages

- Global mutable state.
- Difficult testing.
- Hidden coupling.
- Poor isolation.
- Hard to replace implementations.

This option was rejected.

---

## Option 4: Constructor Injection

Dependencies are supplied by the caller.

Example:

```python
processor = DefaultDocumentProcessor(
    extractor,
    chunker,
    embedding_engine,
)
```

### Advantages

- Explicit dependencies.
- Loose coupling.
- Excellent testability.
- Easy replacement of implementations.
- Supports protocols naturally.
- No global state.
- Predictable object lifecycle.

### Disadvantages

- Constructors become longer.
- Object creation is slightly more verbose.

These costs are considered small compared to the architectural benefits.

This option was accepted.

---

# Consequences

## Positive

### Explicit Dependencies

Every class clearly communicates what it requires.

There are no hidden dependencies.

---

### Better Testability

Fake implementations can easily be substituted during testing.

Example:

```python
processor = DefaultDocumentProcessor(
    extractor=FakeExtractor(),
    chunker=FakeChunker(),
    embedding_engine=FakeEmbeddingEngine(),
)
```

No production code changes are required.

---

### Loose Coupling

Consumers depend on abstractions rather than implementations.

Replacing an implementation does not affect consumers.

---

### Easier Refactoring

Dependencies can evolve independently.

The object graph is assembled externally rather than being embedded throughout the application.

---

### Predictable Object Lifecycle

Object creation occurs in one place.

Classes focus exclusively on behaviour.

---

## Negative

Constructors may require several parameters.

As the application grows, object creation becomes more complex.

This complexity is intentionally centralized in the Composition Root rather than distributed throughout the application.

---

# Scope

This decision applies to every class with external dependencies.

Examples include:

- DefaultDocumentProcessor
- TesseractOCRExtractor
- SentenceTransformerEmbeddingEngine
- Future repositories
- Future retrieval services
- Future LLM integrations

Classes without external dependencies are unaffected.

---

# Relationship to Composition Root

Dependency injection determines **how dependencies are provided**.

The Composition Root determines **where dependencies are created**.

Together they separate object construction from object behaviour.

---

# Related Documents

- `docs/architecture/processing_architecture.md`
- `docs/architecture/coding_standards.md`

---

# Related ADRs

- ADR-001: Protocol-Based Architecture
- ADR-003: Test-Driven Subsystems
- ADR-006: Composition Root
- ADR-009: Public API Boundaries

---

# Decision Drivers

- Testability
- Loose Coupling
- Explicitness
- Maintainability
- Extensibility
- Separation of Concerns

---

# Notes

Dependency injection is a foundational principle of the ManualAI architecture.

By requiring dependencies to be supplied externally, classes remain focused on their responsibilities and independent of specific implementations.

This decision complements protocol-based design by ensuring that consumers depend only on abstractions while object construction is delegated to the application's Composition Root.
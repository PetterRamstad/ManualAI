# ManualAI Testing Strategy

## Purpose

This document defines the testing philosophy and standards used throughout the ManualAI project.

The goals are to:

- Build confidence in the codebase.
- Prevent regressions.
- Encourage modular design.
- Make refactoring safe.
- Keep tests deterministic and easy to understand.

Testing is considered part of the design process, not an activity performed after implementation.

---

# Testing Philosophy

ManualAI follows a **test-first** approach.

The preferred workflow is:

1. Design the domain model.
2. Define the protocol.
3. Build a fake implementation.
4. Write contract tests.
5. Write implementation tests.
6. Implement the production code.
7. Integrate into the processing pipeline.
8. Write integration tests.
9. Run the complete test suite.

The tests define the expected behaviour of the subsystem before the implementation exists.

---

# Testing Pyramid

The project follows a traditional testing pyramid.

```text
                 Integration Tests
                       ▲
                       │
                Implementation Tests
                       ▲
                       │
                 Contract Tests
                       ▲
                       │
                   Fake Objects
```

Most tests should be contract and implementation tests.

Integration tests should be fewer and focused on subsystem interaction.

---

# Test Categories

## Contract Tests

Purpose

Define the public behaviour of a protocol.

Contract tests should never depend on a production implementation.

They verify:

- Return types
- Ordering
- Configuration
- Exception propagation
- Public API behaviour

They do **not** verify implementation details.

Example:

```text
Chunker

↓

test_chunker_contract.py
```

---

## Implementation Tests

Purpose

Verify that a production implementation satisfies the protocol.

Examples:

- Default configuration
- Custom configuration
- Empty input
- Single item
- Multiple items
- Correct output
- Exception propagation

Implementation tests may use external libraries if required.

---

## Integration Tests

Purpose

Verify that multiple subsystems work together correctly.

Examples:

```text
DocumentProcessor

↓

Chunker

↓

EmbeddingEngine
```

Integration tests verify communication between components.

They should avoid testing implementation details.

---

# Folder Structure

Tests should mirror the application structure.

Example:

```text
app/
    processing/
        embedding/

tests/
    processing/
        embedding/
```

This makes it easy to locate corresponding tests.

---

# File Naming

Follow these conventions.

Fake implementation

```text
fake_embedding_engine.py
```

Contract tests

```text
test_embedding_engine_contract.py
```

Implementation tests

```text
test_sentence_transformer_embedding_engine.py
```

Integration tests

```text
test_default_document_processor.py
```

Use descriptive names.

---

# Test Naming

Test names should describe behaviour.

Good

```python
def test_returns_tuple():
```

```python
def test_preserves_order():
```

```python
def test_propagates_exceptions():
```

Avoid names like

```python
test1()
```

or

```python
test_embedding()
```

---

# Fake Implementations

Every subsystem should have a fake implementation.

Fakes should:

- Return predefined values.
- Record calls.
- Support configurable exceptions.
- Never perform real work.
- Be deterministic.

Example:

```python
engine = FakeEmbeddingEngine(
    embeddings=(...),
)
```

Fakes belong in the test suite.

They should not be included in production code.

---

# Test Data

Prefer helper functions over repeated setup.

Example

```python
def create_chunk():
    ...
```

```python
def create_embedding():
    ...
```

This keeps tests short and readable.

---

# Deterministic Tests

Tests should always produce the same result.

Avoid:

- Random values
- Current timestamps
- Network access
- External APIs
- Internet downloads
- Thread timing

Tests should be reproducible on every machine.

---

# Assertions

Each test should verify one behaviour.

Good

```python
assert isinstance(result, tuple)
```

Good

```python
assert engine.call_count == 1
```

Avoid many unrelated assertions in the same test.

---

# Exception Testing

Always use `pytest.raises()`.

Example

```python
with pytest.raises(EmbeddingGenerationError):
    engine.embed(chunks)
```

Never ignore exceptions.

---

# Call Verification

Fakes should record calls.

Example

```python
assert engine.call_count == 1
```

or

```python
assert engine.calls == [
    expected_chunks,
]
```

This makes integration tests much easier.

---

# Protocol Testing

Protocols should only verify observable behaviour.

Do not test implementation details.

Example

Good

```python
assert isinstance(result, tuple)
```

Bad

```python
assert model.tokenizer == ...
```

The implementation is free to change as long as the public behaviour remains identical.

---

# Implementation Testing

Implementation tests may verify:

- Internal transformations
- Output correctness
- Library interaction
- Configuration behaviour

They should not test unrelated subsystems.

---

# Integration Testing

Integration tests verify:

- Dependencies are injected correctly.
- Data flows correctly.
- Exceptions propagate correctly.
- Pipeline order is preserved.

Integration tests should not duplicate unit tests.

---

# Mocking

Prefer fake implementations over mocks.

Use mocks only when:

- Testing external services.
- Testing logging.
- Testing operating system interactions.
- Testing file systems.

Most processing subsystems should use fakes instead.

---

# Fixtures

Use fixtures only when they improve readability.

Good uses:

- Shared PDF documents
- Shared images
- Temporary directories
- Database sessions

Avoid fixtures that hide important setup.

---

# Test Independence

Every test should be independent.

Tests should:

- Create their own data.
- Clean up after themselves.
- Never depend on execution order.

Running one test should produce the same result as running the entire suite.

---

# Code Coverage

Aim to test behaviour rather than lines of code.

Priority:

1. Public APIs
2. Protocol behaviour
3. Exception handling
4. Edge cases
5. Integration

Avoid writing tests solely to increase coverage percentages.

---

# Edge Cases

Every implementation should consider:

- Empty input
- Single item
- Multiple items
- Invalid input
- Exception propagation
- Boundary values

These should be part of the implementation tests.

---

# Processing Subsystem Checklist

Every new subsystem should include:

- [ ] Fake implementation
- [ ] Contract tests
- [ ] Implementation tests
- [ ] Integration tests

The recommended implementation order is:

1. Fake
2. Contract tests
3. Implementation tests
4. Production implementation
5. Integration

---

# Before Opening a Pull Request

Verify:

- [ ] All tests pass.
- [ ] Ruff passes.
- [ ] New tests added.
- [ ] No existing tests removed without justification.
- [ ] Contract still satisfied.
- [ ] Integration tests still pass.
- [ ] No flaky tests introduced.
- [ ] Test names describe behaviour.
- [ ] Fake implementations updated if required.

---

# Testing Principles

Always remember:

- Test behaviour, not implementation.
- Prefer deterministic tests.
- Prefer fake implementations.
- Keep tests readable.
- One behaviour per test.
- Build confidence, not just coverage.
- Every bug should result in a new test.
- Tests are part of the architecture.
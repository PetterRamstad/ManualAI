# ADR-004: Processing Pipeline Artifacts

## Status

Accepted

## Date

2026-07-25

---

# Context

ManualAI is implemented as a sequential processing pipeline.

Each processing stage transforms one artifact into another.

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

As new stages are introduced, there is a temptation to include information from previous stages in later artifacts.

For example, an `Embedding` could contain:

- chunk text
- page numbers
- offsets
- metadata
- embedding vector

Although this may appear convenient, it introduces duplicated information, multiple sources of truth, increased memory usage, and tighter coupling between processing stages.

The project requires a clear definition of what information belongs to each processing artifact.

---

# Decision

Each processing artifact shall contain only:

1. The information produced by its own processing stage.
2. The minimum identifier required to relate it to previous artifacts.

Artifacts shall not duplicate data owned by earlier stages.

Each processing stage owns the data it produces.

Later stages reference earlier artifacts through identifiers rather than copying their contents.

For example:

```text
DocumentChunk

chunk_id
text
page_numbers
start_offset
end_offset
```

↓

```text
Embedding

chunk_id
model_name
vector
```

The embedding does not duplicate:

- text
- page numbers
- offsets

Those remain the responsibility of `DocumentChunk`.

---

# Rationale

Each processing stage performs a single transformation.

Once a stage has produced its output, that output becomes the authoritative source for the information generated during that stage.

Keeping ownership local to each artifact ensures:

- one source of truth
- minimal coupling
- predictable data flow
- lower memory usage
- easier maintenance

Later stages consume previous artifacts but do not absorb them.

This creates a pipeline composed of independent transformations instead of progressively larger data structures.

---

# Data Ownership

Each artifact owns exactly the information created during its stage.

Example:

```text
ExtractionResult
```

Owns:

- extracted document text
- extraction metadata

---

```text
DocumentChunk
```

Owns:

- chunk boundaries
- chunk text
- page references

---

```text
Embedding
```

Owns:

- embedding vector
- embedding model information

Each artifact is responsible only for its own output.

---

# Data Flow

The processing pipeline follows a transformation model.

```text
Artifact A

      │

      ▼

Processing Stage

      │

      ▼

Artifact B
```

Artifact B references Artifact A when necessary but does not duplicate its contents.

Each stage produces one new artifact.

---

# Alternatives Considered

## Option 1: Cumulative Artifacts

Each new artifact contains everything from previous stages.

Example:

```text
Embedding

text
page_numbers
offsets
metadata
vector
```

### Advantages

- Easy access to all information.
- Fewer lookups.

### Disadvantages

- Data duplication.
- Increased memory usage.
- Multiple sources of truth.
- Difficult maintenance.
- Tight coupling between stages.
- Large artifacts.

This option was rejected.

---

## Option 2: Stage-Owned Artifacts

Each artifact owns only the information produced by its stage.

Later stages reference previous artifacts through identifiers.

### Advantages

- Single source of truth.
- Lower memory usage.
- Clear ownership.
- Independent processing stages.
- Easier maintenance.
- Easier persistence.
- Better separation of concerns.

### Disadvantages

- Later stages occasionally require joining information through identifiers.

This additional complexity is considered acceptable.

This option was accepted.

---

# Consequences

## Positive

### Single Source of Truth

Every piece of information exists in only one processing artifact.

There is never ambiguity about where data belongs.

---

### Clear Ownership

Each processing stage owns the information it produces.

Responsibilities remain well defined.

---

### Reduced Duplication

Information is stored once.

This reduces memory consumption and avoids synchronization problems.

---

### Better Separation of Concerns

Each subsystem remains responsible only for its own output.

Later stages do not become dependent on internal details of earlier stages.

---

### Easier Persistence

Different artifacts can be stored independently.

For example:

- chunks in a relational database
- embeddings in a vector store

without unnecessary duplication.

---

### Easier Evolution

Adding new fields to one artifact does not require changes to unrelated processing stages.

---

## Negative

Consumers occasionally need to retrieve related artifacts through identifiers.

This introduces small amounts of additional lookup logic.

The architectural benefits outweigh this cost.

---

# Scope

This decision applies to every processing artifact.

Current examples include:

- RenderedPage
- OCRResult
- ExtractionResult
- DocumentChunk
- Embedding

Future artifacts should follow the same ownership model.

Examples include:

- SearchResult
- RerankedResult
- GeneratedAnswer

---

# Examples

## Good

```text
DocumentChunk

chunk_id
text
page_numbers
```

↓

```text
Embedding

chunk_id
model_name
vector
```

---

## Bad

```text
Embedding

chunk_id
text
page_numbers
start_offset
end_offset
model_name
vector
```

The embedding duplicates information already owned by `DocumentChunk`.

---

# Related Documents

- `docs/architecture/processing_architecture.md`
- `docs/architecture/coding_standards.md`

---

# Related ADRs

- ADR-001: Protocol-Based Architecture
- ADR-002: Immutable Domain Models
- ADR-003: Test-Driven Subsystems
- ADR-011: Persistence Separation

---

# Decision Drivers

- Single Source of Truth
- Separation of Concerns
- Maintainability
- Predictability
- Low Coupling
- Memory Efficiency
- Extensibility

---

# Notes

This ADR establishes the ownership model for data within the ManualAI processing pipeline.

Each processing stage produces exactly one artifact, and that artifact owns only the information created by that stage.

By preventing duplication between artifacts, the processing pipeline remains modular, efficient, and easy to evolve. This principle supports immutable domain models, simplifies persistence, and enables future processing stages to be added without increasing coupling between existing subsystems.
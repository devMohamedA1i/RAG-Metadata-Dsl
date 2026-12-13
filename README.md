# rag-metadata-dsl

Safe parser compiling filter strings like `lang:py year>=2025` into parameterized predicates.
A Python package for RAG pipelines and local search that runs locally, with a test suite designed to pass completely offline.

## Problem

Retrieval filters need a small, injection-safe language. This DSL parses field/operator/value terms into Python predicates and parameterized SQL fragments.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Compile a filter:

```bash
rag-metadata-dsl "lang:py year>=2025" --record '{"lang":"py","year":2026}' --json
```

3. Apply in code:

```python
from rag_metadata_dsl import MetadataFilter

filt = MetadataFilter.parse("lang:py year>=2025")
print(filt.matches({"lang": "py", "year": 2026}))
```

## Architecture

Terms support equality (`:`), comparisons, comma inclusion lists, and `~contains`. Values are literal-coerced (numbers remain numeric). SQL generation emits `json_extract` clauses with bound parameters; contains terms stay Python-side.

## Usage

CLI flags: positional `expression`, `--record JSON`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).

# ai-structured-diff

Apply agent-generated SEARCH/REPLACE blocks with exact or whitespace-tolerant matching and all-or-nothing rollback.

Built in Python for local AI, LLM, and RAG engineering workflows—designed to run offline with deterministic tests and zero paid API dependencies.

## Problem

Model-generated patches often use the right format but slightly different whitespace, or one block fails after earlier blocks were already written. This package parses blocks, applies them atomically in memory, and only writes the target after every replacement succeeds.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Check a patch without modifying the file:

```bash
ai-structured-diff check app.py --diff patch.txt
```

3. Apply it:

```bash
ai-structured-diff apply app.py --diff patch.txt
```

## Architecture

`core.py` parses `<<<<<<< SEARCH` / `=======` / `>>>>>>> REPLACE` blocks, tries exact matching first, then line-normalized fuzzy matching. Work happens on an in-memory copy; the CLI writes only after all blocks apply. `check` returns a JSON-compatible status through `--json`.

## Usage

```python
from ai_structured_diff import apply_diff, check_diff

patch = "<<<<<<< SEARCH\nold\n=======\nnew\n>>>>>>> REPLACE"
print(apply_diff("old", patch))
print(check_diff("old", patch))
```

CLI flags: `apply TARGET --diff PATH [--output PATH] [--json]` and `check TARGET --diff PATH [--output PATH] [--json]`.

## License

Apache-2.0. See [LICENSE](LICENSE).

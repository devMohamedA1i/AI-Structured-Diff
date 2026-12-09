"""Apply structured search-and-replace blocks with fuzzy matching and rollback."""

from __future__ import annotations

import re
from dataclasses import dataclass

BLOCK_RE = re.compile(r"<<<<<<< SEARCH\n(.*?)\n=======\n(.*?)\n>>>>>>> REPLACE", re.S)
FILE_RE = re.compile(r"^---\s+(.+)$", re.M)


@dataclass(frozen=True, slots=True)
class DiffBlock:
    search: str
    replace: str
    start: int = -1
    end: int = -1


class DiffApplyError(ValueError):
    pass


def parse_diff(diff_text):
    blocks = []
    for m in BLOCK_RE.finditer(diff_text):
        blocks.append(DiffBlock(m.group(1), m.group(2), m.start(), m.end()))
    if not blocks and diff_text.strip():
        raise DiffApplyError("no SEARCH/REPLACE blocks found")
    return blocks


def extract_target_path(diff_text):
    m = FILE_RE.search(diff_text)
    return m.group(1).strip() if m else None


def _norm(s):
    return "\n".join(line.rstrip() for line in s.strip("\n").splitlines())


def _find_fuzzy(text, needle):
    nlines = _norm(needle).splitlines()
    lines = text.splitlines()
    if nlines:
        flat = [_norm(line) for line in lines]
        for i in range(len(lines) - len(nlines) + 1):
            if flat[i : i + len(nlines)] == nlines:
                start = sum(len(x) + 1 for x in lines[:i])
                end = start + sum(len(x) + 1 for x in lines[i : i + len(nlines)]) - 1
                return start, end
    idx = text.find(needle)
    if idx >= 0:
        return idx, idx + len(needle)
    return -1, -1


def apply_blocks(text, blocks):
    out = text
    applied = []
    try:
        for i, block in enumerate(blocks):
            start, end = _find_fuzzy(out, block.search)
            if start < 0:
                raise DiffApplyError(f"block {i + 1} search text not found")
            out = out[:start] + block.replace + out[end:]
            applied.append(i + 1)
    except DiffApplyError:
        raise DiffApplyError("apply failed; original text preserved") from None
    return out, applied


def apply_diff(text, diff_text):
    blocks = parse_diff(diff_text)
    out, applied = apply_blocks(text, blocks)
    return out


def check_diff(text, diff_text):
    try:
        apply_diff(text, diff_text)
        return {"ok": True, "blocks": len(parse_diff(diff_text))}
    except Exception as e:
        return {"ok": False, "error": str(e), "blocks": 0}

"""Reliable application of agent SEARCH/REPLACE diff blocks."""

from .core import (
    DiffApplyError,
    DiffBlock,
    apply_blocks,
    apply_diff,
    check_diff,
    extract_target_path,
    parse_diff,
)

__version__ = "0.1.0"
__all__ = [
    "DiffApplyError",
    "DiffBlock",
    "apply_blocks",
    "apply_diff",
    "check_diff",
    "extract_target_path",
    "parse_diff",
]

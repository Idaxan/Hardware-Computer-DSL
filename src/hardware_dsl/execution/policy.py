"""Approved local execution profile; these are not grammar restrictions."""
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ExecutionPolicy:
    source_bytes: int = 131072
    tokens: int = 10000
    string_bytes: int = 16384
    comment_bytes: int = 32768
    identifier_chars: int = 256
    number_digits: int = 256
    depth: int = 64
    unary: int = 64
    path_segments: int = 32
    items: int = 1000
    memory_bytes: int = 512 * 1024 * 1024
    seconds: float = 10.0
    result_bytes: int = 16 * 1024 * 1024
    source_id_bytes: int = 4096


DEFAULT_POLICY = ExecutionPolicy()

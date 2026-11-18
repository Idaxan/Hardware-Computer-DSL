"""Operational failures stay separate from syntax and hardware validation."""
from hardware_dsl.source import SourceSpan


class ResourceLimitError(RuntimeError):
    def __init__(self, code: str, *, source_id: str, limit=None, observed=None,
                 span: SourceSpan | None = None):
        self.code, self.source_id = code, source_id
        self.limit, self.observed, self.span = limit, observed, span
        super().__init__(f"{source_id}: {code} (limit={limit}, observed={observed})")


class ExecutionError(RuntimeError):
    def __init__(self, code: str, detail: str = ""):
        self.code, self.detail = code, detail
        super().__init__(f"{code}: {detail}")

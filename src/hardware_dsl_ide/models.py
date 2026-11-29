"""Versioned IDE request DTOs and lossless syntax projection."""
from dataclasses import fields, is_dataclass
from decimal import Decimal
from collections.abc import Mapping
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from hardware_dsl.ast.nodes import Node

MAX_SAFE_INTEGER = 2**53 - 1


class ParseRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')
    document_id: str = Field(alias='documentId', min_length=1, max_length=128)
    document_version: int = Field(alias='documentVersion', ge=0, le=MAX_SAFE_INTEGER)
    source: str


class ValidateRequest(ParseRequest):
    computer: str = Field(min_length=1, max_length=256)
    catalog_id: str = Field(alias='catalogId', min_length=1, max_length=128)
    type_profile_id: str = Field(alias='typeProfileId', min_length=1, max_length=128)
    completion_profile_id: str | None = Field(default=None, alias='completionProfileId', min_length=1, max_length=128)
    mode: Literal['draft', 'complete'] = 'draft'
    selections: dict[str, list[str]] = Field(default_factory=dict)


def project(value):
    """Output projection only, never an AST deserialization or execution API."""
    if isinstance(value, Decimal):
        return {'decimal': str(value)}
    if type(value) is int and abs(value) > MAX_SAFE_INTEGER:
        return {'integer': str(value)}
    if is_dataclass(value):
        result = {f.name: project(getattr(value, f.name)) for f in fields(value)}
        if isinstance(value, Node):
            result['node_type'] = type(value).__name__
        return result
    if isinstance(value, (tuple, list)):
        return [project(v) for v in value]
    if isinstance(value, Mapping):
        return {k: project(v) for k, v in value.items()}
    return value

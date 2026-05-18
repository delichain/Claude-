from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class DetectRequest(BaseModel):
    base_url: str
    api_key: str
    model: str


class CheckStatus(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    WARNING = "warning"
    PENDING = "pending"
    ERROR = "error"


class CheckItem(BaseModel):
    key: str
    label: str
    status: CheckStatus
    expected: str | None = None
    actual: str | None = None
    detail: str | None = None


class CacheStep(BaseModel):
    name: str
    cache_creation: int = 0
    cache_read: int = 0
    input_tokens: int = 0
    time_ms: float = 0
    status: CheckStatus = CheckStatus.PENDING


class PhaseResult(BaseModel):
    phase_id: int
    phase_name: str
    status: CheckStatus
    checks: list[CheckItem] = Field(default_factory=list)
    cache_steps: list[CacheStep] | None = None
    event_sequence: str | None = None
    timing_ms: float | None = None
    error: str | None = None

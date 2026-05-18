from __future__ import annotations

from dataclasses import dataclass
from models.api import CheckStatus, CheckItem, PhaseResult, CacheStep


@dataclass(slots=True)
class ProbeContext:
    base_url: str
    api_key: str
    model: str

    @property
    def is_sonnet(self) -> bool:
        return "sonnet" in self.model.lower()

    @property
    def is_opus(self) -> bool:
        return "opus" in self.model.lower()

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Sequence

from src.core.types import SourceObservation


class Collector(ABC):
    field_name: str

    @abstractmethod
    async def collect(self, trading_day_id: str) -> Sequence[SourceObservation]:
        raise NotImplementedError


def now_taipei() -> datetime:
    from zoneinfo import ZoneInfo
    return datetime.now(ZoneInfo("Asia/Taipei"))

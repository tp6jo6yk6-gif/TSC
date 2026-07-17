from __future__ import annotations

from datetime import datetime
from typing import Sequence
from zoneinfo import ZoneInfo

import httpx

from src.core.collector import Collector
from src.core.types import FetchStatus, SourceObservation, SourceTier


class ExampleOfficialFirstCollector(Collector):
    """�ƻs�����O��A������� endpoint �P�ѪR�޿�C"""

    field_name = "example_field"

    async def collect(self, trading_day_id: str) -> Sequence[SourceObservation]:
        observations: list[SourceObservation] = []

        observations.append(
            await self._fetch_json(
                source_name="Official Source",
                source_tier=SourceTier.OFFICIAL_JSON,
                url="https://example.invalid/official.json",
            )
        )

        # ���Ҿ��u�|�b�Ҧ��x����|���ѫ�ϥ� backup�C
        observations.append(
            await self._fetch_json(
                source_name="Backup A",
                source_tier=SourceTier.RELIABLE_BACKUP,
                url="https://example.invalid/backup-a.json",
            )
        )
        observations.append(
            await self._fetch_json(
                source_name="Backup B",
                source_tier=SourceTier.RELIABLE_BACKUP,
                url="https://example.invalid/backup-b.json",
            )
        )
        return observations

    async def _fetch_json(
        self,
        *,
        source_name: str,
        source_tier: SourceTier,
        url: str,
    ) -> SourceObservation:
        fetched_at = datetime.now(ZoneInfo("Asia/Taipei"))
        try:
            async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
                response = await client.get(url)
                response.raise_for_status()
                payload = response.json()
                value = payload["value"]  # ���x��榡�ק�
                return SourceObservation(
                    source_name=source_name,
                    source_tier=source_tier,
                    value=value,
                    fetched_at=fetched_at,
                    fetch_status=FetchStatus.SUCCESS,
                    source_url=url,
                    raw_payload=payload,
                )
        except Exception as exc:
            return SourceObservation(
                source_name=source_name,
                source_tier=source_tier,
                fetched_at=fetched_at,
                fetch_status=FetchStatus.FAILED,
                source_url=url,
                error=str(exc),
            )

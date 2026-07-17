from __future__ import annotations

from math import isclose
from typing import Iterable

from src.core.types import (
    FetchStatus,
    SourceObservation,
    SourceTier,
    VerificationStatus,
    VerifiedField,
)


OFFICIAL_TIERS = {
    SourceTier.OFFICIAL_HTML,
    SourceTier.OFFICIAL_DOWNLOAD,
    SourceTier.OFFICIAL_CSV,
    SourceTier.OFFICIAL_JSON,
    SourceTier.OFFICIAL_API,
}


class OfficialFirstValidator:
    """Official First -> Cross Verify -> Backup -> PARTIAL -> Missing."""

    def __init__(self, relative_tolerance: float = 0.001, absolute_tolerance: float = 0.01):
        self.relative_tolerance = relative_tolerance
        self.absolute_tolerance = absolute_tolerance

    def verify(
        self,
        *,
        trading_day_id: str,
        data_version: str,
        field_name: str,
        observations: Iterable[SourceObservation],
        unit: str | None = None,
    ) -> VerifiedField:
        obs = list(observations)
        retry_path = [f"{x.source_name}:{x.source_tier.value}:{x.fetch_status.value}" for x in obs]

        successful = [
            x for x in obs
            if x.fetch_status == FetchStatus.SUCCESS and x.value is not None
        ]

        official = [x for x in successful if x.source_tier in OFFICIAL_TIERS]
        if official:
            selected = official[0]
            return VerifiedField(
                trading_day_id=trading_day_id,
                data_version=data_version,
                field_name=field_name,
                value=selected.value,
                unit=unit or selected.unit,
                data_as_of=selected.data_as_of,
                verification_status=VerificationStatus.OFFICIAL,
                source_confidence=self._official_confidence(selected.source_tier),
                data_source_version=f"{selected.source_name}/{selected.source_tier.value}",
                retry_path=retry_path,
                source_check="Official source obtained; backup verification not required.",
                fetch_status=FetchStatus.SUCCESS,
                observations=obs,
            )

        backups = [x for x in successful if x.source_tier == SourceTier.RELIABLE_BACKUP]

        if len(backups) >= 2:
            matching = self._find_matching_pair(backups)
            if matching:
                first, second = matching
                return VerifiedField(
                    trading_day_id=trading_day_id,
                    data_version=data_version,
                    field_name=field_name,
                    value=first.value,
                    unit=unit or first.unit,
                    data_as_of=max(
                        (x.data_as_of for x in matching if x.data_as_of is not None),
                        default=None,
                    ),
                    verification_status=VerificationStatus.CROSS_VERIFIED,
                    source_confidence=92,
                    data_source_version=f"{first.source_name}+{second.source_name}",
                    retry_path=retry_path,
                    source_check="Official sources failed; two reliable backup sources matched.",
                    fetch_status=FetchStatus.SUCCESS,
                    observations=obs,
                )

            return VerifiedField(
                trading_day_id=trading_day_id,
                data_version=data_version,
                field_name=field_name,
                value=None,
                unit=unit,
                verification_status=VerificationStatus.PARTIAL,
                source_confidence=60,
                data_source_version="+".join(x.source_name for x in backups),
                source_conflict=True,
                conflict_reason="Reliable backup sources returned conflicting values.",
                retry_path=retry_path,
                reason_for_partial="Source conflict after all official paths failed.",
                source_check="Conflict detected; no averaging or estimation performed.",
                fetch_status=FetchStatus.PARTIAL,
                missing_fields=[field_name],
                observations=obs,
            )

        if len(backups) == 1:
            selected = backups[0]
            return VerifiedField(
                trading_day_id=trading_day_id,
                data_version=data_version,
                field_name=field_name,
                value=selected.value,
                unit=unit or selected.unit,
                data_as_of=selected.data_as_of,
                verification_status=VerificationStatus.BACKUP,
                source_confidence=82,
                data_source_version=selected.source_name,
                retry_path=retry_path,
                reason_for_partial="Only one reliable backup source was available.",
                source_check="Single backup source used; confidence reduced.",
                fetch_status=FetchStatus.PARTIAL,
                observations=obs,
            )

        return VerifiedField(
            trading_day_id=trading_day_id,
            data_version=data_version,
            field_name=field_name,
            value=None,
            unit=unit,
            verification_status=VerificationStatus.MISSING,
            source_confidence=0,
            data_source_version="none",
            retry_path=retry_path,
            reason_for_partial="All official and backup sources failed.",
            source_check="No valid source available.",
            fetch_status=FetchStatus.FAILED,
            missing_fields=[field_name],
            observations=obs,
        )

    def _find_matching_pair(
        self, observations: list[SourceObservation]
    ) -> tuple[SourceObservation, SourceObservation] | None:
        for i, first in enumerate(observations):
            for second in observations[i + 1:]:
                if self._values_match(first.value, second.value):
                    return first, second
        return None

    def _values_match(self, left: object, right: object) -> bool:
        if isinstance(left, (int, float)) and isinstance(right, (int, float)):
            return isclose(
                float(left),
                float(right),
                rel_tol=self.relative_tolerance,
                abs_tol=self.absolute_tolerance,
            )
        return left == right

    @staticmethod
    def _official_confidence(tier: SourceTier) -> int:
        return {
            SourceTier.OFFICIAL_HTML: 100,
            SourceTier.OFFICIAL_DOWNLOAD: 99,
            SourceTier.OFFICIAL_CSV: 99,
            SourceTier.OFFICIAL_JSON: 99,
            SourceTier.OFFICIAL_API: 98,
        }[tier]

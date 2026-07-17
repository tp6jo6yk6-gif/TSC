from datetime import datetime, timezone

from src.core.types import FetchStatus, SourceObservation, SourceTier, VerificationStatus
from src.core.validator import OfficialFirstValidator


NOW = datetime.now(timezone.utc)


def obs(name, tier, value=None, status=FetchStatus.SUCCESS):
    return SourceObservation(
        source_name=name,
        source_tier=tier,
        value=value,
        fetched_at=NOW,
        fetch_status=status,
    )


def test_official_wins_without_cross_verification():
    result = OfficialFirstValidator().verify(
        trading_day_id="20260717",
        data_version="Morning",
        field_name="index",
        observations=[
            obs("Official", SourceTier.OFFICIAL_JSON, 100),
            obs("Backup A", SourceTier.RELIABLE_BACKUP, 999),
            obs("Backup B", SourceTier.RELIABLE_BACKUP, 999),
        ],
    )
    assert result.value == 100
    assert result.verification_status == VerificationStatus.OFFICIAL


def test_two_backups_cross_verify_after_official_failure():
    result = OfficialFirstValidator().verify(
        trading_day_id="20260717",
        data_version="Morning",
        field_name="index",
        observations=[
            obs("Official", SourceTier.OFFICIAL_JSON, status=FetchStatus.FAILED),
            obs("Backup A", SourceTier.RELIABLE_BACKUP, 100.0),
            obs("Backup B", SourceTier.RELIABLE_BACKUP, 100.01),
        ],
    )
    assert result.verification_status == VerificationStatus.CROSS_VERIFIED


def test_conflicting_backups_are_partial():
    result = OfficialFirstValidator().verify(
        trading_day_id="20260717",
        data_version="Morning",
        field_name="index",
        observations=[
            obs("Backup A", SourceTier.RELIABLE_BACKUP, 100),
            obs("Backup B", SourceTier.RELIABLE_BACKUP, 120),
        ],
    )
    assert result.verification_status == VerificationStatus.PARTIAL
    assert result.source_conflict is True
    assert result.value is None

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class VerificationStatus(str, Enum):
    OFFICIAL = "Official"
    CROSS_VERIFIED = "Cross Verified"
    BACKUP = "Backup"
    PARTIAL = "PARTIAL"
    MISSING = "Missing"


class FetchStatus(str, Enum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    PARTIAL = "PARTIAL"


class SourceTier(str, Enum):
    OFFICIAL_HTML = "official_html"
    OFFICIAL_DOWNLOAD = "official_download"
    OFFICIAL_CSV = "official_csv"
    OFFICIAL_JSON = "official_json"
    OFFICIAL_API = "official_api"
    RELIABLE_BACKUP = "reliable_backup"


class SourceObservation(BaseModel):
    source_name: str
    source_tier: SourceTier
    value: float | int | str | None = None
    unit: str | None = None
    data_as_of: datetime | None = None
    fetched_at: datetime
    fetch_status: FetchStatus
    source_url: str | None = None
    raw_payload: Any | None = None
    error: str | None = None


class VerifiedField(BaseModel):
    trading_day_id: str
    data_version: str
    field_name: str
    value: float | int | str | None = None
    unit: str | None = None
    data_as_of: datetime | None = None

    verification_status: VerificationStatus
    source_confidence: int = Field(ge=0, le=100)
    data_source_version: str

    source_conflict: bool = False
    conflict_reason: str | None = None
    retry_path: list[str] = Field(default_factory=list)
    reason_for_partial: str | None = None
    source_check: str
    fetch_status: FetchStatus
    missing_fields: list[str] = Field(default_factory=list)
    observations: list[SourceObservation] = Field(default_factory=list)

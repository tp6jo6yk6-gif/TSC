from __future__ import annotations

from dataclasses import dataclass

from src.core.types import VerifiedField, VerificationStatus


@dataclass(frozen=True)
class DataQualityResult:
    completeness: float
    average_source_confidence: float
    core_fields_missing: list[str]
    report_status: str
    exposure_multiplier: float


def evaluate_data_quality(
    fields: list[VerifiedField],
    core_field_names: set[str],
) -> DataQualityResult:
    if not fields:
        return DataQualityResult(0, 0, sorted(core_field_names), "PARTIAL", 0.25)

    complete = [f for f in fields if f.value is not None]
    completeness = 100 * len(complete) / len(fields)
    avg_confidence = sum(f.source_confidence for f in fields) / len(fields)
    core_missing = sorted(
        name for name in core_field_names
        if not any(f.field_name == name and f.value is not None for f in fields)
    )

    if completeness >= 95 and not core_missing:
        status, multiplier = "OK", 1.0
    elif completeness >= 90:
        status, multiplier = "PARTIAL", 0.75
    elif completeness >= 80:
        status, multiplier = "PARTIAL", 0.5
    else:
        status, multiplier = "PARTIAL", 0.25

    if core_missing:
        multiplier = min(multiplier, 0.5)

    return DataQualityResult(
        completeness=round(completeness, 2),
        average_source_confidence=round(avg_confidence, 2),
        core_fields_missing=core_missing,
        report_status=status,
        exposure_multiplier=multiplier,
    )

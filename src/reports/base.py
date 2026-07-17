from __future__ import annotations

from src.core.types import VerifiedField
from src.models.data_quality import DataQualityResult


def render_data_quality_section(
    fields: list[VerifiedField],
    quality: DataQualityResult,
) -> str:
    missing = sorted({m for f in fields for m in f.missing_fields})
    conflicts = [f.field_name for f in fields if f.source_conflict]

    return "\n".join(
        [
            "## ��ƫ~��",
            f"- DataCompleteness: {quality.completeness}%",
            f"- AverageSourceConfidence: {quality.average_source_confidence}",
            f"- FetchStatus: {quality.report_status}",
            f"- CoreFieldsMissing: {', '.join(quality.core_fields_missing) or 'None'}",
            f"- MissingFields: {', '.join(missing) or 'None'}",
            f"- SourceConflict: {', '.join(conflicts) or 'None'}",
        ]
    )

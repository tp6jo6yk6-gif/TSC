from __future__ import annotations

import asyncio
from datetime import datetime
from zoneinfo import ZoneInfo

from src.collectors.template import ExampleOfficialFirstCollector
from src.core.validator import OfficialFirstValidator
from src.models.data_quality import evaluate_data_quality
from src.reports.base import render_data_quality_section


CORE_FIELDS = {
    "taifex_night_close",
    "tsmc_adr_close",
    "nq_latest",
    "vix_close",
    "foreign_futures_net",
}


async def main() -> None:
    trading_day_id = datetime.now(ZoneInfo("Asia/Taipei")).strftime("%Y%m%d")
    collector = ExampleOfficialFirstCollector()
    observations = await collector.collect(trading_day_id)

    validator = OfficialFirstValidator()
    verified = validator.verify(
        trading_day_id=trading_day_id,
        data_version="Morning",
        field_name=collector.field_name,
        observations=observations,
    )

    fields = [verified]
    quality = evaluate_data_quality(fields, CORE_FIELDS)

    print("# �x�� AI ����s�t�� V11.1 �L�e����")
    print(render_data_quality_section(fields, quality))
    print("\n�ثe���t�ΰ��[�F�U�@���q�������u��x�� collectors�C")


if __name__ == "__main__":
    asyncio.run(main())

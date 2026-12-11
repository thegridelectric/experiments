from typing import Literal
from gwexp.sema.base import SemaType
from gwexp.sema.enums import TouPeriod
from gwexp.sema.types.gw_tou_window import GwTouWindow


class TouPeriodSchedule(SemaType):
    """Sema: https://schemas.electricity.works/types/tou.period.schedule/000"""

    period: TouPeriod
    utility_label: str
    windows: list[GwTouWindow]
    type_name: Literal["tou.period.schedule"] = "tou.period.schedule"
    version: Literal["000"] = "000"

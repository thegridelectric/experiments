"""Check the pod's journaled prices against the tariff word's reading.

Reads the `gw.price.forecast` and `latest.price` rows pulled from the
pod's journal (`pull.sh` writes `evidence/messages.json`) and, for every
hour, the delivery price the `residential.tou.tariff` Versant instance
gives under the price service's own reader. For the forecast it reports
each hour's price, its delivery, the remainder (the wholesale part) and
the rung; it fails on any negative price. For a cleared price it checks
that the Delivery component equals the reader's delivery for the slot
and that TariffAlias is the instance's Alias.

Run from this folder with the price service's environment:

    uv run --project ../../gridworks-price-forecast python check_delivery.py

Hand-coded reader of the journal rows: no sema word states a
reconciliation of a price against a tariff; the word that retires this
is a `tariff.delivery.check`.
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import NamedTuple

from gwpf.sema.enums import TouPeriod
from gwpf.tariff import TARIFF, TARIFF_TZ, delivery_price_times1000, period_at

EVIDENCE = Path(__file__).parent / "evidence" / "messages.json"


class HourCheck(NamedTuple):
    """One forecast hour against the tariff: the hour's local start, the
    rung the tariff reads it in, the forecast price with delivery, the
    tariff's delivery, and the wholesale remainder, all in USD/MWh times
    1000."""

    local_start: datetime
    period: TouPeriod
    price_x1000: int
    delivery_x1000: int
    wholesale_x1000: int


def forecast_checks(payload: dict) -> list[HourCheck]:
    checks = []
    for start_s, price in zip(payload["SlotStartS"], payload["PriceX1000List"], strict=True):
        local = datetime.fromtimestamp(start_s, TARIFF_TZ)
        delivery = delivery_price_times1000(start_s)
        checks.append(HourCheck(local, period_at(TARIFF, local), price, delivery, price - delivery))
    return checks


def main() -> int:
    rows = json.loads(EVIDENCE.read_text())
    failures = 0
    for row in rows:
        payload = row["payload"]
        if payload["TypeName"] == "gw.price.forecast":
            print(f"forecast {payload['ForecastUid'][:8]} from {payload['FromGNodeAlias']}:")
            print("  start (ET)         rung      price   delivery  wholesale")
            for c in forecast_checks(payload):
                flag = "  NEGATIVE" if c.price_x1000 < 0 else ""
                print(
                    f"  {c.local_start:%a %m-%d %H:%M}  {c.period.value:9}"
                    f"{c.price_x1000 / 1000:8.3f}  {c.delivery_x1000 / 1000:8.3f}"
                    f"  {c.wholesale_x1000 / 1000:8.3f}{flag}"
                )
                failures += c.price_x1000 < 0
        elif payload["TypeName"] == "latest.price":
            slot_s = int(payload["MarketSlotName"].rsplit(".", 1)[1])
            local = datetime.fromtimestamp(slot_s, TARIFF_TZ)
            delivery = next(
                c["PriceX1000"] for c in payload["Components"] if c["Name"] == "Delivery"
            )
            expected = delivery_price_times1000(slot_s)
            alias_ok = payload.get("TariffAlias") == TARIFF.alias
            ok = delivery == expected and alias_ok
            failures += not ok
            print(
                f"cleared {local:%a %m-%d %H:%M} {period_at(TARIFF, local).value}: "
                f"price {payload['PriceX1000'] / 1000:.3f}, delivery {delivery / 1000:.3f}, "
                f"tariff reads {expected / 1000:.3f}, alias {payload.get('TariffAlias')}: "
                f"{'PASS' if ok else 'FAIL'}"
            )
    print(f"{'PASS' if failures == 0 else 'FAIL'}: {failures} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

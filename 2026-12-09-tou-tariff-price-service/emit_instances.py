"""Write this run's gw.experiment.run instance from the timeline in README.md.

    uv run python emit_instances.py

The start is the pod restart on the new pins, the end the last API read,
both ET, taken from the README's Timeline.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

from gwexp.sema.codec import default_codec  # noqa: E402
from gwexp.sema.enums import GwExperimentVerdict  # noqa: E402
from gwexp.sema.types import GwExperimentRun  # noqa: E402

ET = ZoneInfo("America/New_York")
INSTANCES = HERE / "instances"
START = datetime(2026, 12, 9, 17, 57, tzinfo=ET)
END = datetime(2026, 12, 9, 18, 2, tzinfo=ET)
CODE_REF = (
    "gridworks-price-forecast 6a98d76 (jm/tariff-from-word, PR 4); "
    "gridworks-marketmaker 06bff15 (jm/tariff-from-word, PR 88); "
    "dev-sim pod: scada 7c4a697, web-backend 69ce562, web-frontend-dev f41ac5a, "
    "journalkeeper 829e721, tlayouts f17ac7d"
)
CLAIM = (
    'wiki/gridworks-marketmaker/designs/residential-tou-tariff/primary.md "EDD" '
    "(price service and MarketMaker half)"
)


def main() -> None:
    INSTANCES.mkdir(exist_ok=True)
    word = GwExperimentRun(
        experiment_slug="tou-tariff-price-service",
        host_g_node_alias="d1.isone.me.versant.keene",
        start_unix_ms=int(START.timestamp() * 1000),
        end_unix_ms=int(END.timestamp() * 1000),
        code_ref=CODE_REF,
        verdict=GwExperimentVerdict.Pass,
        claim=CLAIM,
    )
    path = INSTANCES / "d1.isone.me.versant.keene-one.tariff-gw.experiment.run-001.json"
    path.write_text(json.dumps(word.to_dict(), indent=1) + "\n")
    back = default_codec.from_dict(
        json.loads(path.read_text()), auto_upgrade=False, expect=GwExperimentRun
    )
    assert back == word, path
    print(path)


if __name__ == "__main__":
    main()

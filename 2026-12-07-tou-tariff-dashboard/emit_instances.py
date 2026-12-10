"""Write this run's gw.experiment.run instance from the timeline in README.md.

    uv run python emit_instances.py

The start is the session's scratch-row start, the end the wall clock of
the last page check, both ET, taken from the README's Timeline.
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
START = datetime(2026, 12, 7, 21, 10, tzinfo=ET)
END = datetime(2026, 12, 7, 21, 27, tzinfo=ET)
CODE_REF = (
    "gridworks-web-frontend f41ac5a (jm/layout-lite-015); "
    "gridworks-web-backend 97d4e7c laptop api, 69ce562 pod image (jm/layout-lite-015); "
    "gridworks-scada 7c4a697e (jm/layout-lite-015); tlayouts f17ac7d (jm/layout-lite-015)"
)
CLAIM = 'wiki/gridworks-marketmaker/designs/residential-tou-tariff/primary.md "EDD" (dashboard half)'


def main() -> None:
    INSTANCES.mkdir(exist_ok=True)
    word = GwExperimentRun(
        experiment_slug="tou-tariff-dashboard",
        host_g_node_alias="hw1.isone.me.versant.keene.elm",
        start_unix_ms=int(START.timestamp() * 1000),
        end_unix_ms=int(END.timestamp() * 1000),
        code_ref=CODE_REF,
        verdict=GwExperimentVerdict.Pass,
        claim=CLAIM,
    )
    path = INSTANCES / "hw1.isone.me.versant.keene.elm-thanksgiving-gw.experiment.run-001.json"
    path.write_text(json.dumps(word.to_dict(), indent=1) + "\n")
    back = default_codec.from_dict(json.loads(path.read_text()), auto_upgrade=False, expect=GwExperimentRun)
    assert back == word, path
    print(path)


if __name__ == "__main__":
    main()

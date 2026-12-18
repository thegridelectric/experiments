"""Emit this experiment's sema instances.

- `instances/maple.room.thermistor.noise-journal-gw.experiment.run-001.json`:
  the journal study (run 1), the claim that the flap is not on the shared
  TSnap path, verdict Pass on zone 2's first hour.

    uv run python emit_instances.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "src"))

from gwexp.sema.codec import default_codec  # noqa: E402
from gwexp.sema.enums import GwExperimentVerdict  # noqa: E402
from gwexp.sema.types import GwExperimentRun  # noqa: E402

INSTANCES = HERE / "instances"


def main() -> None:
    word = GwExperimentRun(
        experiment_slug="maple-room-thermistor-noise",
        host_g_node_alias="hw1.isone.me.versant.keene.maple.scada",
        start_unix_ms=1797427800000,  # 2026-12-16 13:30 UTC
        end_unix_ms=1797604800000,  # 2026-12-18 14:40 UTC
        code_ref="pull_readings.py, analyze.py, plot_overview.py",
        verdict=GwExperimentVerdict.Pass,
        claim=(
            "The zone-1 living-room thermistor's 1 degC flap is not on the TSnap path it shares "
            "with every other channel (board, 5 V rail, ADS1115 at 128 SPS, driver EMA): the "
            "zone-2 bedroom thermistor on the same chip reports a few samples an hour where zone 1 "
            "reports hundreds, and the pipe thermistors on the same board show no flap."
        ),
    )
    INSTANCES.mkdir(exist_ok=True)
    path = INSTANCES / "maple.room.thermistor.noise-journal-gw.experiment.run-001.json"
    path.write_text(json.dumps(word.to_dict(), indent=1) + "\n")
    back = default_codec.from_dict(json.loads(path.read_text()), auto_upgrade=False, expect=GwExperimentRun)
    assert back == word, path
    print(path, word.verdict.value)


if __name__ == "__main__":
    main()

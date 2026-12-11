"""Emit this run's sema instance from its evidence.

- `instances/journal.completeness-gw.experiment.run-001.json`: the one run,
  its window from the first and last marks of `logs/clock.txt`, its code
  from `logs/code-under-test.txt`, its verdict from the detector's records
  in `logs/sysmon.log` (every window's delivered count equals the journal's
  rows for it, and the stop's windows show the miss).

    uv run python 2026-12-11-journal-completeness-edd/emit_instances.py
"""

import json
import re
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "src"))

from gwexp.sema.codec import default_codec  # noqa: E402
from gwexp.sema.enums import GwExperimentVerdict  # noqa: E402
from gwexp.sema.types import GwExperimentRun  # noqa: E402

LOGS = HERE / "logs"
INSTANCES = HERE / "instances"
DETECTOR_ALIAS = "d1.sysmon"
RECORD = re.compile(r"window (\d+)\.\.(\d+): (\d+) published, (\d+) delivered")
# What the stop left: the two windows it touched, by (published, delivered).
EXPECTED_MISSES = {(36, 15), (36, 0)}


def marks(path: Path) -> tuple[int, int]:
    stamps = [
        int(datetime.fromisoformat(line.split(" ", 1)[0]).timestamp() * 1000)
        for line in path.read_text().splitlines()
        if line[:4].isdigit()
    ]
    return stamps[0], stamps[-1]


def verdict() -> GwExperimentVerdict:
    last: dict[tuple[int, int], tuple[int, int]] = {}
    for m in RECORD.finditer((LOGS / "sysmon.log").read_text()):
        a, b, pub, deliv = (int(g) for g in m.groups())
        last[(a, b)] = (pub, deliv)
    misses = {v for v in last.values() if v[0] != v[1]}
    whole = [v for v in last.values() if v[0] == v[1]]
    ok = misses == EXPECTED_MISSES and len(whole) == 4 and sum(v[1] for v in last.values()) == 123
    return GwExperimentVerdict.Pass if ok else GwExperimentVerdict.Fail


def main() -> None:
    INSTANCES.mkdir(exist_ok=True)
    start, end = marks(LOGS / "clock.txt")
    code = "; ".join((LOGS / "code-under-test.txt").read_text().splitlines())
    word = GwExperimentRun(
        experiment_slug="journal-completeness",
        host_g_node_alias=DETECTOR_ALIAS,
        start_unix_ms=start,
        end_unix_ms=end,
        code_ref=f"{code}; run.sh, emit_reports.py",
        verdict=verdict(),
        claim="One gw.delivery.completeness record per closed window, delivered equal to the journal's rows, the stop's windows missing",
    )
    path = INSTANCES / "journal.completeness-gw.experiment.run-001.json"
    path.write_text(json.dumps(word.to_dict(), indent=1) + "\n")
    back = default_codec.from_dict(
        json.loads(path.read_text()), auto_upgrade=False, expect=GwExperimentRun
    )
    assert back == word, path
    print(path, word.verdict.value)


if __name__ == "__main__":
    main()

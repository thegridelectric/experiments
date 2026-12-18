"""Read a gw.readings instance in this folder through the vendored sema
snapshot and hand back numpy series per channel (seconds, value)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "src"))

from gwexp.sema.codec import default_codec  # noqa: E402
from gwexp.sema.types import GwReadings  # noqa: E402


def load(path: str | Path) -> GwReadings:
    return default_codec.from_dict(json.loads(Path(path).read_text()), auto_upgrade=False, expect=GwReadings)


def series(pull: GwReadings, channel: str) -> tuple[np.ndarray, np.ndarray]:
    """(seconds since epoch, raw integer values) for one channel, time-ordered."""
    for cr in pull.channel_readings_list:
        if cr.channel_name == channel:
            order = np.argsort(cr.scada_read_time_unix_ms_list)
            t = np.array(cr.scada_read_time_unix_ms_list, float)[order] / 1000.0
            v = np.array(cr.value_list, float)[order]
            return t, v
    raise KeyError(channel)

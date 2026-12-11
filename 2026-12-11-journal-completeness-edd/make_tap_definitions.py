"""The dev tap's definitions: gridworks-infra's committed tap file, with the
vhost renamed to the laptop's `d1__1`. Nothing else changes, so the dev tap
has exactly the exchanges, bindings, queue and policy rmqtap boots with.

    python3 make_tap_definitions.py > tap/definitions.json
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = (
    HERE.parents[1]
    / "gridworks-infra"
    / "rmqbot"
    / "rmq-docker"
    / "tap"
    / "config"
    / "rabbit_definitions.json"
)
DEV_VHOST = "d1__1"


def main() -> None:
    defs = json.loads(SOURCE.read_text())
    (vhost,) = defs["vhosts"]
    prod = vhost["name"]
    for section in ("vhosts", "exchanges", "bindings", "queues", "policies"):
        for item in defs[section]:
            assert item.get("vhost", item.get("name")) == prod, item
            if "vhost" in item:
                item["vhost"] = DEV_VHOST
    vhost["name"] = DEV_VHOST
    json.dump(defs, sys.stdout, indent=2, sort_keys=True)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()

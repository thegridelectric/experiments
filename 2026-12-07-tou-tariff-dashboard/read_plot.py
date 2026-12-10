"""Reduce a captured price-plot render to typed rows and a display CSV.

    uv run python read_plot.py evidence/check3-1-2026-11-25T0600.json

Reads the Plotly state the browser check saved (the band shapes and the
price traces), prints one row per band and the price of a named hour,
and writes the `-display.csv` sibling with one row per plotted hour:
the hour's local start, each series' value, and whether a band covers
it. Hand-coded: no sema word states the period an hour was rendered as.
The word that retires this is a `tou.period.observation` naming the
hour, the tariff and the period a reader showed for it.
"""

from __future__ import annotations

import csv
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import NamedTuple


class Band(NamedTuple):
    """One on-peak band as drawn: local start and end, ISO without zone."""

    start: str
    end: str


class PlottedHour(NamedTuple):
    """One hour of the render: its local start, each series' $/MWh, and
    whether an on-peak band covers the hour's start."""

    start: str
    prices: dict[str, float]
    on_peak: bool


def read(path: Path) -> tuple[list[Band], list[PlottedHour]]:
    state = json.loads(path.read_text())
    bands = [Band(s[0], s[1]) for s in state["shapes"]]
    series = {t["name"]: dict(zip(t["x"], t["y"])) for t in state["traces"]}
    starts = sorted({x for values in series.values() for x in values})
    hours = [
        PlottedHour(
            start=x,
            prices={name: values[x] for name, values in series.items() if x in values},
            on_peak=any(b.start <= x < b.end for b in bands),
        )
        for x in starts
    ]
    return bands, hours


def main() -> None:
    path = Path(sys.argv[1])
    bands, hours = read(path)
    for band in bands:
        print(f"band {band.start} to {band.end}")
    names = sorted({n for h in hours for n in h.prices})
    for h in hours:
        if datetime.fromisoformat(h.start).hour == 8:
            print(f"{h.start} on_peak={h.on_peak} " + " ".join(f"{n}={h.prices.get(n)}" for n in names))
    out = path.with_name(path.stem + "-display.csv")
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["start_local", *names, "on_peak"])
        for h in hours:
            w.writerow([h.start, *[h.prices.get(n, "") for n in names], h.on_peak])
    print(out)


if __name__ == "__main__":
    main()

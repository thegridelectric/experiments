"""Maple Ecodan COP over the season, from the journal DB's readings table.

One-minute averages of hp-lwt, hp-ewt, hp-odu-pwr, primary-flow, sieg-flow
and oat for the maple terminal asset, forward-filled up to 15 minutes, then:

  A. the primary pump while the compressor is off, and the heat the loop
     loses through the hydrobox in those minutes;
  B1. monthly energy-weighted COP, compressor on and the sieg loop open;
  B2. COP by EWT bin and outdoor-air bin, same condition;
  C. measured COP by LWT-minus-OAT bin against the ops word's cop.curve.

Thermal kW = primary flow (gpm) x 500 x (LWT - EWT, F) / 3412; electric
is hp-odu-pwr alone (hp-idu-pwr reads 0 W at maple, so the hydrobox and
its pump are not counted and every COP here is slightly optimistic).
"Loop open" means primary flow minus sieg (keep) flow is over 1 gpm.

    uv run python season_cop.py --start '2026-03-26 00:00' --end '2026-12-11 08:00'

Prints only; the DB login is DB_ANALYST_URL in ../.env.
"""
import argparse
import collections
import math
import statistics as st
import sys
from pathlib import Path

import psycopg

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from spot_check import db_url, et_ms, et_str  # noqa: E402

TA = "hw1.isone.me.versant.keene.maple.ta"
NAMES = ["hp-lwt", "hp-ewt", "hp-odu-pwr", "primary-flow", "sieg-flow", "oat"]
COP_INTERCEPT, COP_LIFT_COEFF = 2.063, -0.005823   # maple cop.curve 001, tlayouts/maple_gen.py
QUERY = """
SELECT rc.name, rc.unit,
       (EXTRACT(EPOCH FROM time_bucket('1 minute', r.timestamp)) * 1000)::bigint,
       avg(r.value)
FROM gridworks.readings r
JOIN gridworks.reading_channels rc ON r.channel_id = rc.id
WHERE rc.terminal_asset_alias = %s AND rc.name = ANY(%s)
  AND r.timestamp >= to_timestamp(%s / 1000.0)
  AND r.timestamp <  to_timestamp(%s / 1000.0)
GROUP BY 1, 2, 3"""


def natural(name: str, unit: str, v: float) -> float:
    """Wire value -> F, gpm or W, by the DB's unit string for the channel."""
    if unit in ("WaterTempCTimes1000", "AirTempCTimes1000"):
        return v / 1000 * 9 / 5 + 32
    if unit == "CelsiusTimes100":
        return v / 100 * 9 / 5 + 32
    if unit in ("GpmX100", "GpmTimes100"):
        return v / 100
    if unit == "PowerW":
        return v
    raise SystemExit(f"unit {unit} on {name}: add it to natural()")


def ffill(d: dict, start: int, end: int, maxgap_min: int = 15) -> dict:
    out, last_t, last_v, keys, i, t = {}, None, None, sorted(d), 0, start
    while t < end:
        while i < len(keys) and keys[i] <= t:
            last_t, last_v = keys[i], d[keys[i]]
            i += 1
        if last_t is not None and t - last_t <= maxgap_min * 60_000:
            out[t] = last_v
        t += 60_000
    return out


def oat_bin(o: float) -> str:
    return "<20" if o < 20 else ("20-35" if o < 35 else ("35-50" if o < 50 else ">=50"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", required=True, help="ET")
    ap.add_argument("--end", required=True, help="ET")
    a = ap.parse_args()
    start, end = et_ms(a.start), et_ms(a.end)
    series = collections.defaultdict(dict)
    with psycopg.connect(db_url()) as conn:
        conn.read_only = True
        with conn.cursor() as cur:
            cur.execute(QUERY, (TA, NAMES, start, end))
            for name, unit, b, v in cur:
                series[name][b] = natural(name, unit, float(v))
    print("minutes per channel:", {k: len(v) for k, v in series.items()})
    F = {k: ffill(series[k], start, end) for k in NAMES}

    offmins, pumpon, loss_kwh = collections.Counter(), collections.Counter(), collections.Counter()
    bins = collections.defaultdict(lambda: [0.0, 0.0, 0, []])
    monthly = collections.defaultdict(lambda: [0.0, 0.0, 0, 0])
    lift = collections.defaultdict(lambda: [0.0, 0.0, 0])
    t = start
    while t < end:
        p, lwt, e, f = (F[n].get(t) for n in ("hp-odu-pwr", "hp-lwt", "hp-ewt", "primary-flow"))
        k, o = F["sieg-flow"].get(t, 0.0), F["oat"].get(t)
        mo = et_str(t)[:2]
        if None not in (p, lwt, e, f):
            th = f * 500 * (lwt - e) / 3412
            if p < 500:
                offmins[mo] += 1
                if f > 1.0:
                    pumpon[mo] += 1
                    loss_kwh[mo] += -th / 60 if th < 0 else 0
            elif p > 800:
                if f - k > 1.0:
                    monthly[mo][0] += th / 60
                    monthly[mo][1] += p / 1000 / 60
                    monthly[mo][2] += 1
                    if o is not None:
                        b = bins[(oat_bin(o), 5 * math.floor(e / 5))]
                        b[0] += th / 60
                        b[1] += p / 1000 / 60
                        b[2] += 1
                        b[3].append(th / (p / 1000))
                        g = lift[10 * math.floor((lwt - o) / 10)]
                        g[0] += th / 60
                        g[1] += p / 1000 / 60
                        g[2] += 1
                else:
                    monthly[mo][3] += 1
        t += 60_000

    print("\nA. Primary pump while the compressor is off (odu < 500 W)")
    print("month  off_h  pump_on_h  pump_on_%  loop_heat_lost_kWh")
    for mo in sorted(offmins):
        print(f"{mo}     {offmins[mo]/60:6.0f}  {pumpon[mo]/60:8.0f}   {100*pumpon[mo]/max(1, offmins[mo]):6.0f}   {loss_kwh[mo]:8.0f}")
    print("\nB1. Monthly, compressor on, loop open (send > 1 gpm): energy-weighted COP")
    print("month  open_h  keep_h  thermal_kWh  elec_kWh  COP")
    for mo in sorted(monthly):
        th, el, n, nk = monthly[mo]
        if n:
            print(f"{mo}     {n/60:6.1f}  {nk/60:5.1f}  {th:10.0f}  {el:8.0f}  {th/el:5.2f}")
    print("\nB2. COP by EWT bin (5 F) and OAT bin; loop open, compressor on."
          " COP_w = energy-weighted, COP_med = median of minute COPs")
    print("OAT     EWT_bin  hours  COP_w  COP_med  thermal_kW_avg  elec_kW_avg")
    order = ["<20", "20-35", "35-50", ">=50"]
    for (ob, eb) in sorted(bins, key=lambda x: (order.index(x[0]), x[1])):
        th, el, n, cops = bins[(ob, eb)]
        if n >= 30:
            print(f"{ob:6s}  {eb:3d}-{eb+5:<3d}  {n/60:5.1f}  {th/el:5.2f}  {st.median(cops):6.2f}"
                  f"  {th/(n/60):13.2f}  {el/(n/60):11.2f}")
    print(f"\nC. Measured COP by LWT-OAT bin (10 F) against cop.curve"
          f" {COP_INTERCEPT} + {COP_LIFT_COEFF} * (LWT-OAT), at the bin midpoint")
    print("LWT-OAT bin  hours  measured_COP  model_COP")
    for k in sorted(lift):
        th, el, n = lift[k]
        if n >= 60:
            print(f"{k:3d}-{k+10:<3d}      {n/60:5.1f}  {th/el:6.2f}        {COP_INTERCEPT + COP_LIFT_COEFF*(k+5):5.2f}")


if __name__ == "__main__":
    main()

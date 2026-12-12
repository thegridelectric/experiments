"""Maple Ecodan compressor runs over a window, from report.event payloads.

Reads every maple report.event in the window through ../spot_check.py
(ChannelReadingList only) and prints:

  1. one row per compressor run over 20 min (hp-odu-pwr > 800 W, gaps
     under 10 min joined): duration, max and p95 LWT, minutes at or above
     138 F, max EWT, median power over the last 30 min;
  2. the daily LWT ceiling while running (mode, p50, p95, p99, max of
     samples over 130 F);
  3. hours spent holding against a hot return (compressor on, EWT >= 136 F)
     in three periods split at 11-13 and 11-24, with the water-side COP;
  4. a 15-minute trace of one run (--trace-start/--trace-end).

    uv run python month_runs.py --start '2026-11-11 00:00' --end '2026-12-11 08:00' \\
        --trace-start '2026-12-09 20:00' --trace-end '2026-12-10 03:10'

Prints only; wire values are CelsiusTimes100 for temperatures and
GpmTimes100 for flows on this layout.
"""
import argparse
import bisect
import collections
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from spot_check import KNOWN_HOUSES, et_ms, et_str, fetch_reports  # noqa: E402

SCADA = KNOWN_HOUSES["maple"]
WANT = {"hp-lwt", "hp-ewt", "hp-odu-pwr", "primary-flow", "sieg-hot", "buffer-depth1"}
DAY = 86_400_000


def c2f(c: float) -> float:
    return c * 9 / 5 + 32


def pull(start: int, end: int) -> dict:
    series = {k: [] for k in WANT}
    t = start
    while t < end:
        for rep in fetch_reports(SCADA, t, min(t + DAY, end)):
            for cr in rep.get("ChannelReadingList", []):
                n = cr.get("ChannelName")
                if n in WANT:
                    series[n].extend(zip(cr["ScadaReadTimeUnixMsList"], cr["ValueList"]))
        t += DAY
    return {k: sorted(set(v)) for k, v in series.items()}


def sampler(points, maxgap_ms=900_000):
    ts = [t for t, _ in points]
    vs = [v for _, v in points]

    def at(t):
        i = bisect.bisect_right(ts, t) - 1
        return vs[i] if i >= 0 and t - ts[i] < maxgap_ms else None
    return at


def runs_table(series) -> None:
    pw = series["hp-odu-pwr"]
    runs, cur = [], None
    for ts, v in pw:
        if v > 800:
            if cur and ts - cur[1] < 600_000:
                cur[1] = ts
            else:
                if cur:
                    runs.append(cur)
                cur = [ts, ts]
    if cur:
        runs.append(cur)
    runs = [r for r in runs if r[1] - r[0] > 20 * 60_000]
    lwt, ewt = series["hp-lwt"], series["hp-ewt"]
    lts, ets = [t for t, _ in lwt], [t for t, _ in ewt]
    print(f"1. {len(runs)} runs > 20 min with odu > 800 W")
    print("start(ET)          dur_min  maxLWT_F  p95LWT_F  minutes>=138F  maxEWT_F  medPow_kW_last30")
    for a, b in runs:
        i, j = bisect.bisect_left(lts, a), bisect.bisect_right(lts, b)
        vals = [c2f(v / 100) for _, v in lwt[i:j]]
        if not vals:
            continue
        k, m = bisect.bisect_left(ets, a), bisect.bisect_right(ets, b)
        evals = [c2f(v / 100) for _, v in ewt[k:m]]
        pts = [v for t, v in pw if b - 1_800_000 <= t <= b]
        mins = (b - a) / 60000
        hot = sum(1 for x in vals if x >= 138) * (mins / len(vals))
        print(f"{et_str(a)}  {mins:6.0f}  {max(vals):7.1f}  {st.quantiles(vals, n=20)[18]:7.1f}  {hot:9.0f}"
              f"   {max(evals) if evals else float('nan'):7.1f}  {st.median(pts)/1000 if pts else float('nan'):6.2f}")
    allf = [c2f(v / 100) for _, v in lwt]
    print("window max LWT F", round(max(allf), 1), "99.9pct", round(st.quantiles(allf, n=1000)[998], 1))


def ceiling_table(series) -> None:
    P = sampler(series["hp-odu-pwr"], 600_000)
    byday = collections.defaultdict(list)
    for ts, v in series["hp-lwt"]:
        f = c2f(v / 100)
        if f > 130 and (P(ts) or 0) > 800:
            byday[et_str(ts)[:5]].append(f)
    print("\n2. Daily LWT ceiling while running (samples over 130 F)")
    print("day   n_hot  mode_F  p50   p95   p99   max")
    for d in sorted(byday):
        xs = byday[d]
        if len(xs) < 50:
            continue
        mode = collections.Counter(round(x * 2) / 2 for x in xs).most_common(1)[0][0]
        q = st.quantiles(xs, n=100)
        print(f"{d}  {len(xs):5d}  {mode:5.1f}  {q[49]:5.1f} {q[94]:5.1f} {q[98]:5.1f} {max(xs):5.1f}")


def hold_table(series, start: int, end: int) -> None:
    L, E, P, F = (sampler(series[n]) for n in ("hp-lwt", "hp-ewt", "hp-odu-pwr", "primary-flow"))
    rows = collections.defaultdict(lambda: dict(min=0, kw=[], dt=[], gpm=[], th=[]))
    t = start
    while t < end:
        p, lwt, e, f = P(t), L(t), E(t), F(t)
        if None not in (p, lwt, e, f) and p > 800 and c2f(e / 100) >= 136:
            d = et_str(t)[:5]
            period = "pre 11-13" if d < "11-13" else ("11-13..11-23" if d < "11-24" else "11-24 on")
            r = rows[period]
            dt, gpm = c2f(lwt / 100) - c2f(e / 100), f / 100
            r["min"] += 1
            r["kw"].append(p / 1000)
            r["dt"].append(dt)
            r["gpm"].append(gpm)
            r["th"].append(gpm * 500 * dt / 3412)
        t += 60_000
    print("\n3. Holding against a hot return: compressor on, EWT >= 136 F (medians over minutes)")
    print("period        hold_h  odu_kW  dT_F  gpm  thermal_kW  COP")
    for k, r in rows.items():
        cops = [th / kw for th, kw in zip(r["th"], r["kw"]) if kw > 0]
        print(f"{k:13s} {r['min']/60:6.1f}  {st.median(r['kw']):6.2f}  {st.median(r['dt']):4.1f}"
              f"  {st.median(r['gpm']):4.2f}  {st.median(r['th']):10.2f}  {st.median(cops):5.2f}")


def trace(series, a: int, b: int) -> None:
    def binned(name, scale):
        out = collections.defaultdict(list)
        for ts, v in series[name]:
            if a <= ts < b:
                out[(ts - a) // 900_000].append(scale(v))
        return out
    cols = [("hp-lwt", lambda v: c2f(v / 100)), ("hp-ewt", lambda v: c2f(v / 100)),
            ("sieg-hot", lambda v: c2f(v / 100)), ("buffer-depth1", lambda v: c2f(v / 100)),
            ("hp-odu-pwr", lambda v: v / 1000)]
    B = {n: binned(n, s) for n, s in cols}
    print(f"\n4. Trace {et_str(a)} to {et_str(b)}, 15-min medians: LWT_F EWT_F sieg-hot_F buffer1_F odu_kW")
    for k in sorted(B["hp-lwt"]):
        vals = [st.median(B[n][k]) if B[n].get(k) else float("nan") for n, _ in cols]
        print(f"{et_str(a + k*900_000)}  " + "  ".join(f"{v:6.1f}" for v in vals))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", required=True, help="ET")
    ap.add_argument("--end", required=True, help="ET")
    ap.add_argument("--trace-start", help="ET")
    ap.add_argument("--trace-end", help="ET")
    a = ap.parse_args()
    start, end = et_ms(a.start), et_ms(a.end)
    series = pull(start, end)
    print({k: len(v) for k, v in series.items()})
    runs_table(series)
    ceiling_table(series)
    hold_table(series, start, end)
    if a.trace_start and a.trace_end:
        trace(series, et_ms(a.trace_start), et_ms(a.trace_end))


if __name__ == "__main__":
    main()

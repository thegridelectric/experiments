"""Characterize one room-thermistor channel from the gw.readings instance:
sample spacing, step sizes, autocorrelation and periodogram of the 1 s-held
series, and 10-minute peak-to-peak against the zone-1 heat call and dist
flow. Usage: python analyze.py <instance.json> <channel> <figprefix>
Writes figures/<figprefix>-periodicity.png, figures/<figprefix>-amplitude.png
and prints the statistics as JSON (copied into the README)."""
import json
import sys

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from readings import load, series

pull = load(sys.argv[1]); ch = sys.argv[2]; pre = sys.argv[3]
t, y = series(pull, ch); y = y / 100.0
stats = {"channel": ch, "n": int(len(t)), "hours": float((t[-1] - t[0]) / 3600)}
dt = np.diff(t); dy = np.diff(y)
stats["spacing_s"] = {"median": float(np.median(dt)), "p5": float(np.percentile(dt, 5)), "p95": float(np.percentile(dt, 95))}
stats["step_c"] = {"median_abs": float(np.median(np.abs(dy))), "p95_abs": float(np.percentile(np.abs(dy), 95))}
stats["value_c"] = {"min": float(y.min()), "max": float(y.max()), "median": float(np.median(y))}
stats["distinct_values"] = int(len(np.unique(y)))
stats["step_direction_alternation"] = float(np.mean(np.sign(dy[1:]) != np.sign(dy[:-1])))

# 1 s sample-and-hold, trend above 10 min removed
g = np.arange(t[0], t[-1], 1.0); yi = y[np.searchsorted(t, g, side="right") - 1]
yd = yi - np.convolve(yi, np.ones(601) / 601, mode="same")
lags = np.arange(0, 181); acf = np.array([np.corrcoef(yd[:-l] if l else yd, yd[l:])[0, 1] for l in lags])
zero = int(np.argmax(acf < 0)) if np.any(acf < 0) else None
reb = int(10 + np.argmax(acf[10:60])); stats["acf"] = {"first_zero_s": zero, "rebound_lag_s": reb, "rebound_r": float(acf[reb])}
n = len(yd); f = np.fft.rfftfreq(n, 1.0); P = np.abs(np.fft.rfft(yd - yd.mean())) ** 2 / n
sel = (f > 1 / 240) & (f < 0.5); per = 1 / f[sel]; Ps = P[sel]
bins = np.logspace(np.log10(2), np.log10(240), 50); idx = np.digitize(per, bins)
Pb = np.array([Ps[idx == i].mean() if np.any(idx == i) else np.nan for i in range(1, len(bins))]); pb = np.sqrt(bins[1:] * bins[:-1])
stats["periodogram_peak_period_s"] = float(pb[np.nanargmax(Pb)])

w = 600.0; edges = np.arange(t[0], t[-1], w)
p2p = np.array([np.ptp(y[(t >= a) & (t < a + w)]) if ((t >= a) & (t < a + w)).sum() > 3 else np.nan for a in edges])
def frac_on(name):
    try: tt, vv = series(pull, name)
    except KeyError: return None
    return np.array([np.mean(vv[(tt >= a) & (tt < a + w)] > 0) if ((tt >= a) & (tt < a + w)).sum() else np.nan for a in edges])
hc = frac_on("zone1-living-rm-heat-call"); df = frac_on("dist-flow")
for nm, arr in (("heat_call", hc), ("dist_flow", df)):
    if arr is not None:
        ok = ~np.isnan(p2p) & ~np.isnan(arr)
        stats[f"p2p_10min_vs_{nm}"] = {"corr": float(np.corrcoef(p2p[ok], arr[ok])[0, 1]),
                                      "median_on": float(np.nanmedian(p2p[ok & (arr > 0.5)])), "median_off": float(np.nanmedian(p2p[ok & (arr < 0.5)]))}

fig, ax = plt.subplots(2, 2, figsize=(14, 9))
z0 = t[len(t) // 2]; m = (t >= z0) & (t < z0 + 600)
ax[0, 0].plot(t[m] - z0, y[m], ".-", lw=0.8); ax[0, 0].set_title(f"{ch}: 10 min of raw journal samples"); ax[0, 0].set_xlabel("s"); ax[0, 0].set_ylabel("°C")
ax[0, 1].hist(dt[dt < 60], bins=60); ax[0, 1].set_title(f"spacing between reported samples (median {np.median(dt):.1f} s)"); ax[0, 1].set_xlabel("s")
ax[1, 0].plot(lags, acf); ax[1, 0].axhline(0, color="k", lw=0.5); ax[1, 0].set_title(f"autocorrelation, 1 s-held and detrended (rebound at {reb} s, r={acf[reb]:.2f})"); ax[1, 0].set_xlabel("lag s")
ax[1, 1].semilogx(pb, Pb); ax[1, 1].set_title("periodogram of the same series, by period (binned)"); ax[1, 1].set_xlabel("period s"); ax[1, 1].set_ylabel("power")
fig.tight_layout(); fig.savefig(f"figures/{pre}-periodicity.png", dpi=110)
fig, ax = plt.subplots(figsize=(14, 5)); ax.plot((edges - t[0]) / 3600, p2p, label="10-min peak-to-peak °C")
if hc is not None: ax.plot((edges - t[0]) / 3600, hc, label="fraction of 10 min with zone-1 heat call", alpha=.6)
if df is not None: ax.plot((edges - t[0]) / 3600, df, label="fraction of 10 min with dist flow", alpha=.6)
ax.set_xlabel("hours from start"); ax.legend(); ax.set_title(f"{ch}: noise amplitude against the pump"); fig.tight_layout(); fig.savefig(f"figures/{pre}-amplitude.png", dpi=110)
print(json.dumps(stats, indent=1))

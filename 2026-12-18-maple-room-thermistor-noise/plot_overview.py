"""Overview figures from the initial gw.readings instance: the four
channels over the window and a 3 h zoom with zone-1 heat calls shaded.
Usage: python plot_overview.py <instance.json>"""
import sys
import time

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from readings import load, series

pull = load(sys.argv[1])
gw = series(pull, "zone1-living-rm-gw-temp"); hw = series(pull, "zone1-living-rm-temp")
oat = series(pull, "oat"); swt = series(pull, "dist-swt"); hc = series(pull, "zone1-living-rm-heat-call")
t0 = gw[0][0]
def h(t): return (t - t0) / 3600
def shade(ax, lo, hi):
    t, v = hc
    for i in range(len(t) - 1):
        if v[i] > 0 and t[i + 1] > lo and t[i] < hi:
            ax.axvspan(h(max(t[i], lo)), h(min(t[i + 1], hi)), color="orange", alpha=0.15, lw=0)

def draw(lo, hi, out, title):
    fig, ax = plt.subplots(3, 1, figsize=(15, 10), sharex=True)
    for a in ax: shade(a, lo, hi)
    m = (gw[0] >= lo) & (gw[0] < hi); ax[0].plot(h(gw[0][m]), gw[1][m] / 100, lw=0.5, label="zone1-living-rm-gw-temp (TSnap)")
    m = (hw[0] >= lo) & (hw[0] < hi); ax[0].plot(h(hw[0][m]), hw[1][m] / 100, "r", lw=1.5, drawstyle="steps-post", label="zone1-living-rm-temp (Honeywell)")
    ax[0].set_ylabel("°C"); ax[0].legend(loc="upper left")
    m = (oat[0] >= lo) & (oat[0] < hi); ax[1].plot(h(oat[0][m]), oat[1][m] / 100, "g.-", lw=0.5, ms=2); ax[1].set_ylabel("oat °C")
    m = (swt[0] >= lo) & (swt[0] < hi); ax[2].plot(h(swt[0][m]), swt[1][m] / 100, ".-", lw=0.8, ms=2); ax[2].set_ylabel("dist-swt °C")
    ax[2].set_xlabel(f"hours from {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(t0))}")
    ax[0].set_title(title); fig.tight_layout(); fig.savefig(out, dpi=110); print("wrote", out)

draw(gw[0][0], gw[0][-1], "figures/overview-48h.png", "maple: the room thermistor against the Honeywell, the outdoor thermistor and a pipe thermistor on the same board (shading = zone-1 heat call)")
mid = t0 + 18 * 3600
draw(mid, mid + 3 * 3600, "figures/overview-zoom-3h.png", "maple: 3 h zoom (shading = zone-1 heat call)")

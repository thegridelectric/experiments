"""Spectra and statistics of a raw_capture.py file (laptop side).
Usage: python scripts/analyze_raw.py data/raw-<date>.jsonl data/raw-<date>
Writes <prefix>-spectra.png and <prefix>-stats.json."""
import json, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

PI_VOLTAGE, RD, R0, BETA, T0 = 4.85, 10000.0, 10000.0, 3977.0, 298.0

def volts_to_c(v):
    rt = RD * v / (PI_VOLTAGE - v)
    return 1 / ((1 / T0) + (np.log(rt / R0) / BETA)) - 273

rows = [json.loads(l) for l in open(sys.argv[1])]; pre = sys.argv[2]
rows = [r for r in rows if not r.get("meta")]
keys = sorted({(r["term"], r["pass"]) for r in rows}, key=lambda k: (k[0], k[1] != "860sps"))
stats = {}
fig, axes = plt.subplots(len(keys), 2, figsize=(15, 3.2 * len(keys)), squeeze=False)
for i, (term, pas) in enumerate(keys):
    rr = [r for r in rows if r["term"] == term and r["pass"] == pas]
    t = np.array([r["t"] for r in rr]); v = np.array([r["v"] for r in rr])
    t -= t[0]; dt = np.median(np.diff(t)); fs = 1 / dt
    c = volts_to_c(np.clip(v, 0.01, PI_VOLTAGE - 0.01))
    dv_dc = abs(np.gradient(c, v).mean()) if len(v) > 2 else float("nan")
    s = {"n": len(v), "fs_hz": float(fs), "v_mean": float(v.mean()), "v_sd_mv": float(v.std() * 1e3), "v_p2p_mv": float(np.ptp(v) * 1e3),
         "c_mean": float(c.mean()), "c_sd": float(c.std()), "c_p2p": float(np.ptp(c))}
    # spectrum on a uniform resample (reads are polled, not clocked)
    if pas == "860sps" and len(v) > 200:
        g = np.arange(0, t[-1], dt); vi = np.interp(g, t, v); x = vi - vi.mean()
        f = np.fft.rfftfreq(len(x), dt); P = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
        P = P / P.sum() if P.sum() else P
        def band(f0, w=1.5):
            m = (f > f0 - w) & (f < f0 + w); return float(P[m].sum())
        s.update({"frac_power_60hz": band(60), "frac_power_120hz": band(120), "frac_power_180hz": band(180),
                  "peak_hz": float(f[1:][np.argmax(P[1:])])})
        axes[i, 1].semilogy(f[1:], P[1:] + 1e-12); axes[i, 1].set_xlim(0, fs / 2); axes[i, 1].set_xlabel("Hz")
        for h in (60, 120, 180): axes[i, 1].axvline(h, color="r", lw=0.5, alpha=0.5)
        axes[i, 1].set_title(f"terminal {term} spectrum (fraction of variance per bin); 60/120/180 Hz marked")
    stats[f"term{term}-{pas}"] = s
    k = int(0.5 * fs) if pas == "860sps" else len(v)
    axes[i, 0].plot(t[:k], v[:k], ".-", lw=0.6, ms=2)
    axes[i, 0].set_title(f"terminal {term} {pas}: {'first 0.5 s' if pas == '860sps' else 'all'} raw volts  (sd {s['v_sd_mv']:.1f} mV = {s['c_sd']:.2f} °C)")
    axes[i, 0].set_xlabel("s"); axes[i, 0].set_ylabel("V")
fig.tight_layout(); fig.savefig(f"{pre}-spectra.png", dpi=110)
json.dump(stats, open(f"{pre}-stats.json", "w"), indent=2); print(json.dumps(stats, indent=1))

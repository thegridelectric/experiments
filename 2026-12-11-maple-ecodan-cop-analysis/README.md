# maple-ecodan-cop-analysis, 2026-03-26 to 2026-12-11

Status: Draft · Pass 0 · Updated 2026-12-11

> What this is: why maple's heat pump sits at 140 °F leaving water for
> hours at a time, what that costs, and what the season's journal says
> about the Ecodan's COP against return-water temperature. Observational,
> from the journal DB. The verdict is OPS-779; the logbook entry is the
> index record.

## Why

Thomas saw maple's heat pump ramp down at 140 °F leaving water and hold
there for hours and asked whether that was a new setting. The question
behind it is the year's question: which heat-pump and thermal-store
configuration delivers heat for the least money. A heat pump idling
against a full store at a COP under 1 is the opposite of that, and the
number that decides when maple's store counts as full, the heating
curve's `MaxEwtF`, had been set by hand to 145 °F.

## Setup

Nothing ran on the house. Two pulls from the journal DB
(`DB_ANALYST_URL` in `../.env`) for the maple terminal asset
`hw1.isone.me.versant.keene.maple.ta` and its scada
`hw1.isone.me.versant.keene.maple.scada`:

- `season_cop.py`: one-minute averages of `hp-lwt`, `hp-ewt`,
  `hp-odu-pwr`, `primary-flow`, `sieg-flow` and `oat` from
  `gridworks.readings`, 2026-03-26 00:00 to 2026-12-11 08:00 ET,
  forward-filled up to 15 minutes.
- `month_runs.py`: every `report.event` of 2026-11-11 to 2026-12-11
  through `../spot_check.py`, for the per-run view and the one run
  Thomas saw.

Thermal power is water-side: primary flow (gpm) × 500 × (LWT − EWT, °F)
÷ 3412, in kW. Electric is `hp-odu-pwr` alone: `hp-idu-pwr` reads 0 W
at maple, so the hydrobox and its pump are not counted and every COP
here is slightly optimistic. "Loop open" means primary flow minus
sieg (keep) flow is over 1 gpm, so the heat pump's output is leaving
for the house or the store rather than recirculating.

## Found

**It is not a new setting.** The leaving-water ceiling sat at 140 to
143 °F on nearly every day of the month before Thomas asked, and the
scada has no setpoint path to the Ecodan: maple's layout gives it one
call relay, and the DAC outputs go to the dist and store pumps. The
ceiling is the hydrobox's own target flow temperature, 60 °C, set at
the unit. The unit reached 149.6 °F (65.3 °C) between 11-13 and 11-23,
so the target was raised to 65 °C around the technician visit of 11-13
and set back to 60 °C on 11-23 (the last run above 145 °F peaked at
04:59 that day; from 11-24 every run tops at 141 to 143 °F).

**What changed on 11-24 is how long the scada keeps it there.** With
all homes in AllTanks + LocalControl (tlayouts `5903afe`) maple runs
store-charge calls to full, and full means a return above `MaxEwtF`
= 145 °F. The Ecodan brings the return to about 139.5 °F and no
further, so the call stays closed until the schedule ends. Compressor
on and EWT at or above 136 °F:

| period | hours | odu kW | ΔT °F | gpm | thermal kW | COP |
| --- | --- | --- | --- | --- | --- | --- |
| before 11-13 | 0 | | | | | |
| 11-13 to 11-23 | 4.7 | 3.05 | 3.2 | 4.3 | 2.0 | 0.6 |
| 11-24 on | 25.6 | 2.80 | 0.7 | 4.2 | 0.4 | 0.15 |

Medians over minutes. The run Thomas saw, 12-09 20:01 to 12-10 02:54
ET, is the worst of them: a seven-hour call, LWT at 139.5 to 140.2 °F
against EWT 138.5 to 139.9 °F from 23:00 and again from 01:15, the
compressor at 3.3 kW, store flow and keep flow both zero (the whole 4.1
gpm on the send line), store-cold-pipe at 139 to 140 °F. Where the
2.5 kW that does not reach the water goes is not in our channels.

**The season says the cliff is the machine, not only the target.**
Compressor on, loop open, 5 °F EWT bins, energy-weighted COP, 20 to
35 °F outdoors (the band that matters this winter):

| EWT °F | hours | COP | thermal kW | elec kW |
| --- | --- | --- | --- | --- |
| 90–95 | 14.5 | 2.16 | 10.2 | 4.7 |
| 100–105 | 22.9 | 1.98 | 12.0 | 6.1 |
| 110–115 | 27.3 | 1.73 | 11.6 | 6.7 |
| 120–125 | 30.5 | 1.41 | 9.6 | 6.8 |
| 125–130 | 27.1 | 1.30 | 7.6 | 5.9 |
| 130–135 | 17.7 | 1.12 | 6.4 | 5.8 |
| 135–140 | 27.4 | 0.54 | 2.1 | 3.8 |
| 140–145 | 13.4 | 0.55 | 2.3 | 4.2 |

Below 120 °F the COP slides about 0.1 per 5 °F. Above 125 °F the output
collapses while the draw barely moves, in every outdoor band (the full
table is in the regen log). The 11-13 to 11-23 window with the target
at 65 °C still ran at COP 0.6 above 136 °F. The WUZ service manual
(p.11, "4-1. Refilling refrigerant charge") footnotes that water at
60 °C or above needs the "reversible" charge, 0.4 kg over the
heating-only 1.80 kg for short piping, "otherwise the system may not
operate due to the refrigerant shortage"; a short charge shows first at
high condensing temperature. Which charge maple has is on the outdoor
unit's service label and is unread.

**The pump runs through the off periods and the loop loses heat.**
Compressor under 500 W, pump judged running at primary flow over 1 gpm,
loss = flow × (EWT − LWT) summed where LWT is under EWT:

| month | off hours | pump running | loop heat lost kWh |
| --- | --- | --- | --- |
| Aug | 744 | 0 % | 0 |
| Sep | 687 | 32 % | 92 |
| Oct | 601 | 100 % | 508 |
| Nov | 527 | 80 % | 589 |
| Dec (to the 11th) | 147 | 97 % | 180 |

The loss is through the hydrobox: the Ecodan is a split, so the only
thing crossing the wall is refrigerant, and a hot plate exchanger with a
cold outdoor coil on the far side of the lines is a heat pipe with the
compressor off. `idle-signatures.md` records LWT 0.5 to 1.6 °C under
EWT with the loop stopped, so part of this is a sensor offset; at half
it is still 250 to 300 kWh a month out of the store.

**The ops word's COP model misses the cliff.** maple's `cop.curve` is
COP = 2.063 − 0.005823 × (LWT − OAT). Against the season, loop open,
10 °F lift bins:

| LWT − OAT °F | hours | measured COP | model COP |
| --- | --- | --- | --- |
| 20–30 | 3.9 | 3.95 | 1.92 |
| 50–60 | 37.7 | 2.94 | 1.74 |
| 80–90 | 112.4 | 2.18 | 1.57 |
| 100–110 | 114.4 | 1.57 | 1.45 |
| 110–120 | 89.1 | 1.18 | 1.39 |
| 120–130 | 28.1 | 1.00 | 1.34 |

Too low at low lift, too high at the top, so the planner prices
top-of-store charging at more than its value.

**Verdict: FAIL** on the claim that 145 °F is a store-full level this
Ecodan reaches at the COP the curve states. `MaxEwtF` goes to 130 °F
(tlayouts `a85bb99`), the last bin before the collapse, at the cost of
the top 15 °F of maple's store. Monthly energy-weighted COP, loop open:
Apr 2.02, May 2.69, Oct 2.26, Nov 1.82, Dec 1.48.

## Timeline

- 2026-03-26: maple's Ecodan installed; the first week ran at COP 0.99.
- 2026-11-13 ~12:30 ET: Mitsubishi technician visit (pump economy
  setting, `idle-signatures.md`); runs above 145 °F begin the same
  afternoon.
- 2026-11-23 04:59 ET: last run above 145 °F (149.2 °F peak).
- 2026-11-24: all homes to AllTanks + LocalControl; the hold against a
  full store begins.
- 2026-12-09 20:01 to 12-10 02:54 ET: the run Thomas saw.
- 2026-12-11: this analysis; `max_ewt_f` 145 → 130 on
  `jm/maple-max-ewt-130`.

## Analysis notes

- Temperatures in `gridworks.readings` for maple have two unit strings
  across layout generations (`WaterTempCTimes1000` and
  `CelsiusTimes100`); `season_cop.py` scales by the unit column, never
  by channel name. Flows are `GpmX100` or `GpmTimes100`.
- `sieg-flow` is the keep (recirculation) leg; `primary-flow` minus it
  is what leaves for the house. Before the sieg loop existed the
  channel is absent and reads as zero, so every earlier minute counts
  as open.
- A lift of 0.7 °F is inside the relative error of two thermistors;
  the hold COP is bounded, not precise. A generous 3 °F still gives 0.5.
- The energy-weighted COP of a bin is Σ thermal ÷ Σ electric over its
  minutes; the median of minute COPs is printed beside it in the log.
- The spec's maximum-outlet-versus-ambient chart (Ecodan Specs p.72) is
  vector art; the cold-weather ceiling for the SA48 was not read.

## Folder contents & experimental method

All data came from the immutable store, the journal DB, re-pullable by
anyone with `DB_ANALYST_URL`: `season_cop.py` reads
`gridworks.readings` for the maple terminal asset and `month_runs.py`
reads maple's `report.event` payloads from `gridworks.messages`.
Nothing was generated by instruments of our own and nothing on the
house was touched.

- `season_cop.py`: the season pull and tables A, B1, B2, C above.
- `month_runs.py`: the per-run table, the daily LWT ceiling, the hold
  table and the 15-minute trace of one run.
- `maple-season-cop-regen.txt`, `maple-month-runs-regen.txt`: the two
  scripts' output, gitignored (`*-regen.*`), regenerated by the
  commands below.
- `instances/maple.ecodan.cop.analysis-gw.experiment.run-001.json`:
  the run record, verdict Fail against the claim it names.

Regenerate everything:

    uv run python season_cop.py --start '2026-03-26 00:00' --end '2026-12-11 08:00' > maple-season-cop-regen.txt
    uv run python month_runs.py --start '2026-11-11 00:00' --end '2026-12-11 08:00' \
        --trace-start '2026-12-09 20:00' --trace-end '2026-12-10 03:10' > maple-month-runs-regen.txt

No `gw.readings` instance is committed: the readings are minute
reductions of a season (over 2 MB as an instance) and the scripts are
the record.

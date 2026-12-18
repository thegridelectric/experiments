# maple-room-thermistor-noise, 2026-12-18

> What this is: why maple's living-room thermistor flaps a full degree on a
> still room, read from the journal first and then from the chip; the
> verdict per run is in Found and in `instances/`.

## Why

Maple has GridWorks room thermistors so the scada can judge room
temperature independently of the Honeywell thermostats. The first,
`zone1-living-rm-gw-temp` (an Amphenol 10 k NTC under the living-room
thermostat, terminal block 11 of the TSnap analog board in the basement),
has looked like bad hardware since it went in: the value jumps about a
degree, continuously. A second room thermistor, `zone2-bedroom-gw-temp`
on terminal block 10, went in on 2026-12-18 (tlayouts `643cf45`, rolled
13:27 UTC) and doubles as the first experiment: same board, same rail,
same chip, same driver, a different wire. Before anyone replaces
anything, the question is which of the possible causes the evidence
supports, and the answer is also a teaching example in reading a noisy
channel from the journal.

## Setup

The measurement path, so the candidate causes have names:

- **Sensor.** Amphenol 10 k NTC, beta 3977, at the end of a long
  two-conductor run from the basement to just under the thermostat.
- **Divider and reference.** 10 k pull-up to the Pi's 5 V rail on the
  TSnap board. The driver computes resistance against a fixed 4.85 V
  (`gridworks_tsnap1__multipurpose_sensor_driver.py`, `PI_VOLTAGE`).
- **ADC.** ADS1115, three chips on the Pi's I2C bus with four channels
  each (terminals 9 to 12 on chip 0x48), gain 2/3 (±6.144 V, 0.19 mV per
  step), single-shot at the adafruit default of 128 samples per second,
  about 8 ms of integration per reading.
- **Software.** The `analog-temp` actor polls every 200 ms; the driver
  applies an exponential moving average with alpha 0.2 to the voltage
  and converts by the beta formula.
- **Reporting.** Capture tuning 300 s periodic plus async on any 0.5 °C
  change (`AsyncCaptureDelta` 50). The journal holds a sample only when
  the smoothed value has moved 0.5 °C since the last report, so every
  reported step is at least 0.5 °C and the journal's sample rate is
  itself a noise meter.

Controls on the same board: `oat` (Amphenol, long run outdoors, terminal
9); the Tewa pipe thermistors (`dist-swt` and others), whose runs are
long within the basement and do not travel alongside power wiring. The
Honeywell's own reading, `zone1-living-rm-temp`, is the truth reference
for the room. From the fleet: the spruce gw108 reader drives the same
ADS1115 silicon on long zone runs at the same 128 SPS and measured a
0.011 °C sample-to-sample noise floor with no smoothing
(`archive/2026-08-06-ads-noise/`), so long runs on this chip can be quiet.

Run 1 is observational: a 48 h journal pull before the roll and zone 2's
first hour after it, nothing touched. Run 2 (raw capture) stops the
scada; see its runbook under Analysis notes.

## Found

**Run 1, the journal (Pass on the shared-path claim,
`instances/maple.room.thermistor.noise-journal-gw.experiment.run-001.json`).**

The living-room channel never settles. In 48 h it reported 30,041
samples, one every 3.6 s on median; since each is a 0.5 °C crossing, the
smoothed value crosses the deadband about 15 times a minute. The raw
samples bounce between an upper and a lower band about 1.1 °C apart. The
values are continuous (273 distinct values), never a rail, never the
open-circuit voltage, so this is not a connection flicking open.

The room is not moving. The Honeywell beside the thermistor sat at
20.5 °C the whole window, toggling by its 0.06 °C step.

The noise grows a little when the pump runs. The 10-minute peak-to-peak
is 1.6 °C with the distribution pump off and 1.85 °C with it on
(correlation 0.55 with the fraction of the window the pump ran, 0.40 with
the heat call). The flap is a steady background with a pump-related
increment, not something the pump switches on.

The outdoor thermistor on the same board flaps too, weaker: the same
0.5 °C crossings at 0.64 to 0.72 °C peak-to-peak per 10 min and no pump
dependence. The Tewa pipe thermistors on the same board show clean thermal
ramps and no flap. (`oat` jumped from −1 °C to indoor temperature at
2026-12-17 19:08 UTC and has read indoors since; the sensor was handled
on site.)

Zone 2 is quiet. In its first 53 minutes on terminal 10 the bedroom
channel reported 7 samples, descending 22.9 to 21.1 °C as the sensor
settled into place; the living-room channel reported 462 over the same
minutes. Same board, rail, chip, data rate, driver. The shared path is
cleared; whatever is wrong is on the zone-1 wire or sensor.

**Run 2, the raw capture.** Open.

![](figures/overview-zoom-3h.png)

## Timeline

- 2026-12-18 08:14 ET: session opens on the complaint; 72 h journal read.
- 08:26 ET: zone-2 thermistor rolled onto maple (layout.lite 016 emitted).
- 08:27 to 09:20 ET: zone 2's first hour; 7 samples against 462.
- Run 2 pending.

## Analysis notes

**The periodicity of the noise.**

![](figures/zone1-periodicity.png)

The series is the journal samples held at 1 s and detrended over 10
minutes. The autocorrelation reaches zero at 10 s, goes negative, and
rebounds at 21 s with r = 0.26, with a weaker rebound near 40 s. The
periodogram is a broad hump between 15 and 50 s peaking near 22 s, and
nothing sharp. So the noise has a preferred rhythm around 20 s but it is
not an oscillation: consecutive reported steps reverse direction 44 % of
the time, which is what random steps give.

That rhythm belongs to the reporting chain, not to the interference. A
noisy input, smoothed by an EMA with alpha 0.2 at 5 Hz (time constant
about 1 s) and thresholded at 0.5 °C, yields crossings whose spacing is
set by how often the smoothed noise wanders half a degree. The
interference itself is far faster than anything the journal can show: a
3.6 s spacing is hundreds of mains cycles. Run 2 looks at the chip
directly.

**Why 60 Hz pickup is implicated.** Nothing in the journal shows 60 Hz;
the case is by elimination, from what differs between the quiet channels
and the noisy ones:

1. Not the ADC, the rail, or the software: zone 2 shares all three and is
   quiet; the pipe thermistors share them and are quiet; the spruce reader
   on the same chip at the same data rate is quiet at 0.01 °C.
2. Not run length by itself: several pipe runs in the basement are long
   and quiet. What they do not do is travel alongside power wiring.
3. Not the sensor opening or shorting: no rail values, continuous
   readings.
4. The two noisy channels are the two whose runs leave the mechanical
   room, up through the house and out through the wall, the runs most
   likely to share a path with 120 V branch circuits.
5. The amplitude grows when the pump runs. A rise with the pump on, over
   a steady background, is what induced pickup from house wiring looks
   like: the background is the always-live lighting and appliance
   circuits, the increment is the pump's motor current.
6. The size is right for pickup and wrong for ADC noise. At 20 °C the
   divider's sensitivity is about 55 mV per °C, so a 1 °C flap is about
   50 mV of input noise, 250 ADC steps; tens of millivolts is a typical
   level for an unshielded run beside a branch circuit.
7. The 8 ms integration window cannot reject it. At 128 SPS each reading
   is taken at a random phase of the 60 Hz waveform, so the EMA sees a
   random sequence of offsets. At 8 SPS the chip integrates for 125 ms,
   seven and a half cycles, which averages a 60 Hz component to near
   zero; spruce runs its reader at 8 SPS for this reason.

"Ringing" is not the word for this: ringing is a circuit's own resonance
after a step. The evidence points to induced mains-frequency pickup on
the sensor lead, aliased into slow wander by the reading chain.

**Experiments, one change at a time.** The score is the journal's zone-1
samples per 10 min (about 125 now), with zone 2 and oat as controls.

| # | Experiment | Separates | Result |
|---|---|---|---|
| 1 | Raw capture on the maple box (`raw_capture.py`): terminals 11, 10, 9 at 860 SPS continuous, then at 8 SPS. | Shows the interference itself: a 60 Hz line and harmonics, broadband hash, or slow drift; and whether 8 SPS removes it. | |
| 2 | TSnap driver at 8 SPS (scada branch, one setting). | Mains-frequency pickup (flattens) from anything slower. | |
| 3 | Swap the zone-1 and zone-2 wires between terminals 10 and 11. | A bad terminal or ADS channel from the wire. | |
| 4 | A spare Amphenol with a 30 cm lead on terminal 11. | The board-local floor on that channel. | |
| 5 | Distribution pump held off for 20 min. | The pump increment from the background. | |
| 6 | Zone-1 wire re-routed away from power wiring, or a Gw100 at a plug in the room with a short lead. | The fix, once 1 to 5 say which. | |

**Runbook, experiment 1.** The maple pi holds one clone of this repo at a
pushed SHA (`~/experiments`); the capture runs from it with the scada
stopped, since the scada owns the I2C bus and a second reader on the same
chip corrupts both (the 2026-08-06 record has the collision run). About
2.5 min of scada downtime.

1. Laptop: commit and push this folder. Box: `cd ~/experiments && git pull`
   (or `git checkout <branch>` when the folder is on a branch).
2. Box, operator: `sudo systemctl stop gwspaceheat`.
3. Box: `cd ~/experiments/2026-12-18-maple-room-thermistor-noise &&
   timeout 300 ~/gridworks-scada/.venv/bin/python raw_capture.py
   --terminals 11,10,9 --out raw-<date>.jsonl`.
4. Box, operator: `sudo systemctl start gwspaceheat`; confirm active.
5. Laptop: `scp maple:~/experiments/<folder>/raw-<date>.jsonl .`; box:
   `rm` the file, and `git checkout main` if a branch was checked out,
   so the clone is clean and on main again. Nothing else was placed.
6. Laptop: `../.venv/bin/python analyze_raw.py raw-<date>.jsonl
   figures/raw-<date>`; spectra and stats go into Found and a second
   `gw.experiment.run` instance.

What settles it: a line at 60 Hz (and 120, 180) in terminal 11's spectrum
that the 8 SPS pass removes, against a flat terminal 10, is mains pickup
on the zone-1 run. Broadband hash the 8 SPS pass only partly removes is
switching noise. A slow wander at both rates is contact or sensor.

## Folder contents & experimental method

How the data was obtained: run 1's data is from the immutable store (the
journal DB, the fleet's own `report.event` reporting), re-pullable by
anyone with `pull_readings.py`; nothing in the running system was touched.
Run 2's raw capture (when it exists) is GENERATED by this experiment's own
harness on the maple pi with the scada stopped; a re-run is a new dataset.

- `hw1.isone.me.versant.keene.maple.ta-initial.48h-gw.readings-000.json`
  — `gw.readings` instance, 2026-12-16 08:30 to 2026-12-18 08:30 ET, six
  channels (`zone1-living-rm-gw-temp`, `zone1-living-rm-temp`, `oat`,
  `dist-swt`, `zone1-living-rm-heat-call`, `dist-flow`), 53,248
  readings. The 72 h pull first read is 2.09 MB and over the cap; this is
  the 48 h form, which holds every number the README quotes.
- `hw1.isone.me.versant.keene.maple.ta-zone2.first.hour-gw.readings-000.json`
  — `gw.readings` instance, 2026-12-18 08:20 to 09:20 ET, both room
  thermistors, both Honeywells and `oat`.
- `instances/maple.room.thermistor.noise-journal-gw.experiment.run-001.json`
  — run 1's `gw.experiment.run`, from `emit_instances.py`.
- `figures/` — `overview-48h.png`, `overview-zoom-3h.png`
  (`plot_overview.py`); `zone1-periodicity.png`, `zone1-amplitude.png`,
  `zone1-stats.json` and the `oat-*` siblings (`analyze.py`).
- `readings.py` — decodes a `gw.readings` instance through the vendored
  snapshot and hands back per-channel series.
- `raw_capture.py` — on-box ADS1115 register-level capture for run 2;
  `analyze_raw.py` — its laptop-side spectra and statistics.

Regenerate everything from scratch (from this folder, `../.venv`):

    ../.venv/bin/python ../pull_readings.py --ta hw1.isone.me.versant.keene.maple.ta --channel zone1-living-rm-gw-temp --channel zone1-living-rm-temp --channel oat --channel dist-swt --channel zone1-living-rm-heat-call --channel dist-flow --start '2026-12-16 08:30' --end '2026-12-18 08:30' --condition initial.48h --out .
    ../.venv/bin/python ../pull_readings.py --ta hw1.isone.me.versant.keene.maple.ta --channel zone1-living-rm-gw-temp --channel zone2-bedroom-gw-temp --channel zone1-living-rm-temp --channel zone2-bedroom-temp --channel oat --start '2026-12-18 08:20' --end '2026-12-18 09:20' --condition zone2.first.hour --out .
    ../.venv/bin/python plot_overview.py hw1.isone.me.versant.keene.maple.ta-initial.48h-gw.readings-000.json
    ../.venv/bin/python analyze.py hw1.isone.me.versant.keene.maple.ta-initial.48h-gw.readings-000.json zone1-living-rm-gw-temp zone1 > figures/zone1-stats.json
    ../.venv/bin/python analyze.py hw1.isone.me.versant.keene.maple.ta-initial.48h-gw.readings-000.json oat oat > figures/oat-stats.json
    ../.venv/bin/python emit_instances.py

Display CSV from an existing instance:

    ../.venv/bin/python ../pull_readings.py --display-from hw1.isone.me.versant.keene.maple.ta-initial.48h-gw.readings-000.json
    ../.venv/bin/python ../pull_readings.py --display-from hw1.isone.me.versant.keene.maple.ta-zone2.first.hour-gw.readings-000.json

---

**From the instance to the display CSV.** The `*-gw.readings-000.json`
file is the canonical record: the channel words together with their
readings, validating against the sema registry. The `-display.csv`
sibling is presentation only — the same readings as natural-unit floats
(temperatures °F, flows gpm), converted per each channel word's own
encoding. Regenerate it any time, with no database or S3 access:

    uv run python ../pull_readings.py --display-from <instance>.json

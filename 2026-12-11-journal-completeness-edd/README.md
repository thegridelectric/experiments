# journal-completeness, 2026-12-11

Status: Draft · Pass 0 · Updated 2026-12-11

> What this is: the systems monitor's journal-completeness detector run
> against real brokers, a real journalkeeper and the real journal DB with
> the delivery broken on purpose; the verdict is in "Found" and the
> `gw.experiment.run` instance under `instances/`. Issue OPS-772.

## Why

The detector hears every `report.event` on the analytics tap and, a
margin after each window closes, checks the journal for each one; the
record it publishes says how many were heard and how many the journal
holds. Its in-process tests share a transport and a clock with the code,
and one of them let a binding that never matches the wire form go green.
The question here is whether the whole path holds under reality: the
shovel's mirror, the tap's own `sysmonmic_tx`, the detector's queue and
binding on the tap, the journal read, the record published and heard by
a consumer of the tap, and the accounting when the journalkeeper is down.

## Setup

`run.sh`, from the laptop, with `gw-dev-rabbit` and `gw-data-pg` up and
no journalkeeper running:

| part | where | how |
|---|---|---|
| source broker `gw-dev-rabbit` | docker, 5672 | the standing dev broker |
| tap broker `gw-dev-tap` | docker, 5673 / 15673 | `tap/Dockerfile`: stock `rabbitmq:4.1.8-management` with `tap/rabbitmq.conf` and `tap/definitions.json` baked in; the definitions are gridworks-infra's committed rmqtap file with the vhost renamed `d1__1` (`make_tap_definitions.py`); one `smqPublic` user made after boot |
| shovel | gridworks-shovel, `shovel listen` | source `ear_tx` to the tap's `shovelmic_tx` |
| detector | gridworks-systems-monitor, `python -m gwsysmon` | on the tap, queue bound `#.report-event` to `ear_tx`; windows 120 s, tick 20 s, margin 20 s, recheck 600 s |
| journalkeeper | gridworks-journalkeeper | on the source broker, writing `gw-data-pg` |
| the scadas | `emit_reports.py` | three aliases, one `report.event` each every 10 s for 60 rounds, wrapped on `amq.topic` with the scada-to-LTN key |
| witness of the publish leg | the tap's `debug` queue | bound `rjb.#` to the tap's `ear_tx` before the run; its depth at the end is the records that went out on `sysmonmic_tx` |

Protocol: services up, emitting starts; at 150 s the journalkeeper is
stopped; at 330 s it is restarted; emitting ends at 600 s; 200 s of
settling; then the detector's and shovel's own log files are copied into
`logs/` and everything comes down. The scadas are emitted, not simulated:
a sim scada needs the scada repo on `main` and a layout, deed and
registry id placed first, and the path under test starts at `ear_tx`,
which an emitted report reaches exactly as a scada's does. The emitted
report is the monitor's sample body with the sender, id and times set per
message. The windows are two minutes instead of an hour; the detector's
logic has no other time constant.

## Found

**PASS.** The accounting is exact and the record reaches the tap's
consumers.

| window (ET) | published | delivered | journal rows |
|---|---|---|---|
| 08:32–08:34 | 30 | 30 | |
| 08:34–08:36 (stop at 08:34:55) | 36 | 15 | |
| 08:36–08:38 (restart at 08:37:55) | 36 | 0 | |
| 08:38–08:40 | 36 | 36 | |
| 08:40–08:42 | 36 | 36 | |
| 08:42–08:44 (emitting ended 08:42:25) | 6 | 6 | |
| total | 180 | 123 | 123 |

Published is 60 rounds of three; the journal's `report.event` rows for
the run are 123, the sum of delivered. The two windows the stop touched
are reported with every missing message named; the four others close
whole, the first with a delivery lag of 1.8 s and the rest under 0.2 s.
The tap's `debug` queue held 52 messages at the end and the detector
logged 52 records: every record published on `sysmonmic_tx` fanned into
the tap's `ear_tx`. No warning or error from the shovel or the
journalkeeper.

**A miss during a journalkeeper stop is final.** gwbase declares an
actor's queue `auto_delete`, so a stopped journalkeeper's queue is gone
with it and every message of the stop with it; on restart the keeper
declares a new queue and hears from then on. The 57 missing messages
never turned up, so the detector's "late" (a row that arrives after the
window's check) does not happen in this failure mode; it would need a
sink whose queue outlives the consumer. The record is the truth of what
the journal holds, which is the design's intent.

**Two things the run shows about volume, for the design to decide.** An
incomplete window is re-checked every tick and a record is published
each time, for `recheck_s`: here 2 windows produced 46 of the 52
records in 8 minutes; at the production constants (tick 300 s, recheck
24 h) one incomplete hour is 288 records. And the detector logs one
warning per missing message per tick (1323 lines here for 57 messages);
a fleet of 20 houses through an hour's outage would log 240 warnings
every 5 minutes for a day.

## Timeline

ET, 2026-12-11.

- 08:32:16 the dev tap up, three exchanges, `debug` bound `rjb.#`.
- 08:32:25 shovel, detector and journalkeeper up; emitting starts.
- 08:34:40 the first record: 08:32–08:34 whole, 30 of 30.
- 08:34:55 journalkeeper stopped.
- 08:37:49 the 08:34–08:36 window reported, 15 of 36, 21 missing named;
  re-checked each tick from here on.
- 08:37:55 journalkeeper restarted.
- 08:42:25 emitting done, 180 reports.
- 08:45:45 settling done; 52 records, 52 messages on `debug`.
- 08:45:46 everything down, `gw-dev-tap` removed.

Two earlier starts the same morning failed before any service ran: the
tap container died at boot with `.erlang.cookie: eacces`, because the
script ran `rabbitmqctl` inside the container before the server had
written its own cookie, so root wrote one the server could not read.
`run.sh` now waits for the server's startup log line.

## Analysis notes

- The windows are by the detector's clock at hearing, not the sender's
  stamp, so a report emitted at 08:34:00.0 is in the window that begins
  there.
- `delivered` for the 08:36–08:38 window is 0 although the keeper came
  back at 08:37:55: its first consume after the reconnect came after the
  window's last report.
- The detector's DB read is the `gw_admin` login on the laptop, where no
  `gw_analyst` role exists; production uses the analyst role.

## Folder contents & experimental method

All data here was GENERATED by this run on the laptop's dev stack: the
detector's own log, the run's marks, and the journal row count read
back from `gw-data-pg`. Nothing came from the immutable store, and no
deployed service was touched. The run stopped the dev journalkeeper
for three minutes on purpose.

- `run.sh` — the whole run: the tap, the services, the stop and
  restart, the witnesses, the teardown.
- `tap/Dockerfile`, `tap/rabbitmq.conf` — the dev tap image.
  `tap/definitions.json` is rendered by `make_tap_definitions.py` and
  gitignored.
- `emit_reports.py` — the three emitted scadas; runs in the systems
  monitor's venv.
- `emit_instances.py` — the result instance from the evidence.
- `logs/clock.txt` — the marks; `logs/code-under-test.txt` — each
  repo's branch and commit; `logs/sysmon.log` — the detector's log, the
  evidence for the table; `logs/shovel.log`; `logs/tap-exchanges.txt`.
  Per-service stdout and pid files are gitignored.
- `instances/journal.completeness-gw.experiment.run-001.json` — the
  run's verdict.

Regenerate everything from scratch (a new run is a new dataset):

    ./2026-12-11-journal-completeness-edd/run.sh
    uv run python 2026-12-11-journal-completeness-edd/emit_instances.py

The folder holds no `gw.readings` instance.

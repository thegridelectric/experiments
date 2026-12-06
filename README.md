# gridworks-experiments

Real-condition experiments on the GridWorks fleet: the harnesses that
ran, the data they captured, the findings, and machine-readable results
as validated Sema instances.

## Layout

- `logbook.md` — chronological index, one line per experiment, newest
  first. The canonical record of each experiment is the README in its
  folder.

Five kinds of folder, told apart by where they sit:

- `<date>-<slug>/` — one **experiment**: README (start from
  `experiment-README-template.md`; header is "<slug>, <date>", ends
  with a "Folder contents & experimental method" section that opens
  by stating how the data was obtained and what is in the immutable
  store), harness code, captured data, and `instances/` holding
  sema-typed results. The date is the FIRST RUN. The current season's
  experiments sit at the top; `archive/<date>-<slug>/` holds the older
  ones, moved there whole once their findings are distilled, with the
  logbook still pointing at them. Instance filenames are dash-separated
  fields, each field internally LeftRightDot (dashes inside a field
  become dots), ordered `<subject>-<condition?>-<type.name>-<version>.json`
  — the same grammar as the S3 eventstore keys, parsed by a bare
  split on dash. An S3 key is the immutable store's name for a file and
  does not change when a folder moves.
- `future/<slug>/` — a **queued** experiment that has not yet run: README
  (why / setup / protocol, Found open) and any prepared harness code,
  no data. On first run the folder moves to `<run-date>-<slug>/`.
- `datasets/<slug>/` — a **dataset**: one pull from the immutable
  store, reduced and committed once, with the analyses that read it.
  Undated because questions keep arriving on the same data; a new
  question on the pull goes in the folder, a pull of other channels or
  another window gets its own folder. The README follows the template
  with the header `<slug>` and names the first pull in its "what this
  is" line; "Found" holds one verdict per tested claim.
  `datasets/dist-loop-experiments/` is the fleet's distribution loops
  over the 2025–26 heating season; `datasets/lg-hydrokit-signatures/`
  the LG pair at beech and oak; `datasets/spruce-radiant-slab/` the
  slab model; `datasets/oaks-first-ltn/` oak on the first field LTN.
- `practices/<slug>/` — a **practice**: dated run folders under one
  undated parent, with the standing record at the top.
  `practices/pico-power-cycling/` is the fleet's pico reliability runs
  with the firmware track record; `practices/beta-field-windows/` the
  beta field windows of 2026-09 and 2026-10, the rounds that ran the
  `jm/spruce-unlimbo` branch in bounded windows on deployed houses
  before `gridworks-scada/scripts/roll.sh` existed, every window a run
  folder under `runs/` indexed in `runs.md`.
- `procedures/<slug>/` — a **procedure**: a measurement run on every
  house of a kind and repeated when the hardware changes, with the
  recipe, driver and reader at the top and a dated run folder per house
  under `runs/`. The first is `procedures/sieg-valve-calibration/`, the
  Siegenthaler valve's positions in motor seconds.
- `dev-sim/` — the **standing stack**: the dev simulation as one Pod,
  pulling each service's published image, with its run scripts and its
  houses. Undated
  because it is what runs, changed in place; an experiment that runs on
  it is a dated folder of its own and names the commit of the stack it
  ran.

The tools and recipes at the top:

- `dev-stack-recipe.md` — how to stand up more than one service on the
  laptop for a dev run, in start order, with the ports and the things
  that bit; the hand version of what OPS-614 turns into a tool.
- `src/gwexp/sema/` — the vendored Sema snapshot runtime (GENERATED —
  never hand-edit). Experiment scripts construct result instances
  through its classes so schema and axioms validate at construction.
  Regenerate with `./regen_sema_snapshot.sh` (expects a sibling `sema`
  checkout; the seed is `src/gwexp/sema_seed_request.yaml`).
- `opsgenie_listing.py` — reads an Opsgenie alert listing (the Alert
  API's `GET /v2/alerts` response, saved as JSON) into `gw.opsgenie.alert`
  words and prints one line each; the alerter witnesses' typed view of
  what the notifier holds.
- `display.py` — interim wire-encoding → human-readable conversion for
  CSVs (temperatures to °F floats, flows to gpm). Goes away when unit
  harmonization ships.
- `admin_drive.py` — drives a scada under admin from the laptop: a
  scripted step list (`hp:off`, `valve:iso:close`, `relay:<node>:open`,
  `snap`, `sleep:5`, `release`) sent through the real gwadmin client to
  an entry of the laptop's gwa config, with every TX and the telling RX
  lines logged. Runs with the scada venv. Written for `jm/spruce-unlimbo`
  (`gwsproto.names`); its docstring names the `main` import to swap.
- `capture_broker.py` — records every message published on the laptop's
  dev broker to `<out-dir>/broker-capture-<stamp>.jsonl`, through the
  broker's firehose, so MQTT and AMQP traffic are both in it. It proves
  its own connection with a probe before it prints `capturing`; start it
  before the thing under observation. One capture at a time.
- `tap_listen.py` — **the go-to for watching live fleet traffic.** Binds
  an exclusive queue to `ear_tx` on the analytics tap broker
  (`hw1-tap.electricity.works`), which has a one-way copy of prod's
  `ear_tx`, and prints one line per message; `-k` narrows by binding
  pattern, `--out` also writes a JSONL capture. It logs in as
  `gw.analyst`, which may publish nowhere, so nothing done here reaches
  the fleet. Never listen on prod.
- `.env` (gitignored, never committed) — `DB_ANALYST_URL`, the journal-DB
  connection string `pull_readings.py` and the per-experiment analysis
  scripts read, and `GWEXP_RABBIT__URL`, the dev broker's AMQP URL for
  `capture_broker.py`; `GWEXP_TAP__URL`, the tap broker's AMQPS URL as
  `gw.analyst`, for `tap_listen.py`; and `OPSGENIE_API_KEY` / `OPSGENIE_TEAM_ID`, the
  Opsgenie Alert API integration key and the GridWorks Dev team id the
  alerter witnesses page with. This is the one place these credentials
  live on a laptop.

## Conventions

- Harnesses read fleet facts (board constants, channel declarations)
  from the box's own sema-typed records, never from constants in the
  script; results record provenance including the sha256 + mtime of
  every canonical artifact consumed, and the folder archives the exact
  bytes used.
- Wire-encoded data files are the evidence and stay untouched;
  human-readable `-readable.csv` / `-display.csv` siblings are
  regenerated, not edited. No committed file exceeds 2 MB: a larger
  capture or pull goes untouched to the immutable store, its key named
  in the folder's README, and the folder commits the reduced form the
  analysis reads (the lines the question needs, or one compact row
  per message). The store for an experiment's own bytes is
  `s3://gwdev/experiments/<folder>/<file>` (`aws s3 cp <file>
  s3://gwdev/experiments/<folder>/<file>`, then `aws s3 ls` to see the
  byte count match); the README's "Folder contents" names the key, the
  byte count and the fetch-then-reduce commands, and the local copy is
  removed once the listing matches. A broker or tap capture reduces
  to a `-rows.jsonl` sibling (receive time, routing key, TypeName,
  Version, bytes, one row per message), and `.gitignore` keeps the
  full `tap-capture-*.jsonl` out so `git add -A` is safe. A file a
  folder script regenerates from our own
  immutable store (the journal DB, the eventstore, a committed
  instance) is named with the tail `-regen` before its extension and
  is gitignored; the script, its command in the README and its log
  are the record. External bytes that may not come back (an
  unofficial API, a vendor page) are the record themselves: a text
  file that gzips under the cap is committed gzipped, the bytes
  intact, with a provenance header, and a reader script opens either
  form.
  `.pre-commit-config.yaml` holds the gate; install it once per clone
  with `uvx pre-commit install` and it refuses the commit that adds a
  larger file. Every folder holding a `gw.readings`
  instance ends its README with the standard "From the instance to
  the display CSV" paragraph
  (`pull_readings.py --display-from <instance>.json` regenerates the
  CSV with no database or S3 access).
- One instrument master at a time: any bench tool reading a chip the
  deployed service also reads must stop that service — and its restart
  watchdog — for the window.
- Run first, record right after. The first pass is quick and native:
  note the wall clock at each step, keep the commands actually run,
  capture logs to files. What precedes the act is a pre-flight, not a
  document: what could make the run prove nothing (an open alert that
  would swallow the page, a window shorter than the detector's cycle)
  and what could make it unsafe or self-undoing (a restart watchdog to
  stop with the service, a house that needs heat, a bus the deployed
  service also reads). Then, in the same session and before moving
  on, the record: the folder's README from
  `experiment-README-template.md` (Why, Setup, Protocol as run, Found,
  Timeline, Folder contents), the commands as a runbook, evidence with
  provenance headers, `instances/` sema results (a `gw.experiment.run`
  at minimum), a logbook line, and the executor claim the run verifies
  pointed at the folder. An experiment that ran and left no record is
  the defect this rule exists for; a Stop hook holds the turn end until
  the README exists once a session has stopped or driven a deployed
  service.
- Running on a pi: the box holds ONE clone of this repo, `~/experiments`,
  at a pushed SHA (git pull, never scp), and the harness runs from that
  clone, launched with `timeout` + `setsid nohup` so it survives the ssh
  session. Nothing else is placed in the pi's home dir: no scratch
  folders, no second service-repo checkouts, no copied scripts, no
  `__pycache__`. Every runbook ends with a restore step that lists what
  it placed and removes it; what must stay (an env file, an alias, a tool
  install) is recorded in the box's `~/README.md` (the instance README)
  in the same window, or it does not stay. Spruce's `~/README.md`
  carries the inventory of what accumulated before this rule.
- The laptop keeps port 8000 free for scada live tests. The Nolan
  fixture layout (`gridworks-scada/tests/config/gw.nolan.layout.json`)
  declares the scada's web server on 8000, and a test scada that cannot
  bind it shuts itself down half a second after boot: every live test
  on that layout then times out with links `stopped`, with no bind
  error in the pytest dump. Anything else that serves on all
  interfaces at 8000 (`pico_testapi --port 8000`) runs on another port.
  A loopback-only listener (the local `gnr api` dev server on
  127.0.0.1:8000) does not block the scada's wildcard bind.

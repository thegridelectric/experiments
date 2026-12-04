# Dev-stack recipe

How to stand up more than one GridWorks service on the laptop for a dev
run, as the stack is today. This is the hand version; the tool that
replaces it is OPS-614. Everything below is about the `d1` universe on
the laptop and touches nothing deployed.

The first full use was `2026-10-21-disentangle-dev-run/`; its `runbook.md`
has every command as run, and this file is that runbook with the
experiment taken out.

## Before anything

- **Port 8000 is the scada's.** A sim scada on the Nolan layout binds it
  and shuts itself down if it cannot. Everything else takes another port:
  the registry read API 8010 (`GNR_API_PORT` in the registry's
  `template.env`), web-backend's API 8001 (`BACKEND_API_PORT`) except
  while the frontend needs it on 8000, the gateway 8100.
- **One `.env` per repo, the repo's own prefix.** Nothing on a command
  line, nothing exported shell-wide. The dev broker is plain AMQP, so a
  service that defaults to TLS needs its switch (`BACKEND_RABBIT_TLS=false`).
- **Check the branch in every repo you start** with
  `git -C <repo> branch --show-current`. Other sessions move checkouts.
- **Record as you go**: wall clock per step, the commands as run, stdout to
  a file per service under the experiment folder's `logs/`.

## The stack, in start order

| part | where | start | ready when |
|---|---|---|---|
| broker `gw-dev-rabbit` | gridworks-base | `./arm.sh` (fresh data dir each run) | `docker ps` shows it; mgmt UI on 15672; vhost `d1__1` |
| journal DB `gw-data-pg` | docker, port 5433 | `docker start gw-data-pg`; schema `cd gridworks-data && uv run alembic upgrade head` on `main` | `alembic current` is head |
| registry `d1` | grid-node-registry | `uv run gnr rabbit` (write loop, forest broadcasts); `uv run gnr api` (read façade, 8010) | `curl localhost:8010/docs` is 200 |
| registry dev state | grid-node-registry | `uv run gnr seed-dev` on an empty registry (`--wipe` to replace the `d1` nodes) | `✓ seeded N d1 GNodes` |
| PII store | gridworks-pii | `docker compose up -d`; `uv run alembic upgrade head` | store on 5441 |
| broker capture | experiments | `uv run python capture_broker.py <folder>/captures` | prints `capturing` |
| journalkeeper | gridworks-journalkeeper | `uv run python run_journal_keeper.py`; then `uv run python -m gjk.forest_bootstrap --api-base http://127.0.0.1:8010 d1.isone` | `g_nodes` rows in `gridworks.g_nodes` |
| web-backend API | gridworks-web-backend | `uv run python -m api` | `POST /api/v2/sessions` answers |
| web-backend gateway | gridworks-web-backend | `uv run python -m gateway` | `curl localhost:8100/gateway/health` |
| frontend | gridworks-web-frontend | `node_modules/.bin/vite --port 5173 --strictPort` | the URL vite prints |
| sim plant | gridworks-terminalasset | `GWTA_SERVICE_ALIAS=<the layout's TerminalAsset alias> GWTA_G_NODE_PATH=<folder>/g.node.gt.json uv run ta-plant --layout <layout.json>`, before or after the scada it feeds | logs `consuming; N channels every …s to <scada alias>` |
| sim scada | gridworks-scada | the Nolan fixture layout with the alias changed, in a scratch config home (`experiments/put_layout.sh dev`) | its first `layout.lite` is journaled |

Start the capture before anything under observation. Start the gateway
after the scada you want it to seed from has stopped, if the seed path is
what you are testing.

## Things that bit

- The registry's `.env` predates `GNR_SNAPSHOT_INTERVAL_S`: `gnr rabbit`
  refuses to start until the line from `template.env` is copied in. Its
  database is the `gnr-postgres` container on 5435, which `docker ps`
  may show stopped.

- **The frontend's real-time page dials its own origin.** Vite proxies
  only `/api`, so the gateway websocket needs
  `VITE_GRIDWORKS_WS_BASE_URL=ws://localhost:8100` in the frontend's
  gitignored `.env` before vite starts.
- **The frontend proxies `/api` to 8000.** For a dashboard check the
  backend API moves to 8000, which means the sim scada is stopped first.
- **Vite started with `--host localhost` listens on IPv6 only.** On this
  Mac `localhost` resolves to `::1` for vite and to `127.0.0.1` for the
  browser, so the page never loads. Start it with `--host 0.0.0.0`.
- **A service that died stays dead quietly.** Before a check, list what is
  listening: `lsof -nP -iTCP -sTCP:LISTEN | grep -E '8000|8001|8010|8100|5173'`.
- **A journalkeeper that outlived its session keeps journaling.** It has
  no port to list, so it is invisible to the listener check, and a second
  start beside it doubles every `messages` row and races the first on
  reading-channel creation (`unique_name_terminal_asset_deactivated_date`
  errors in both logs). Before starting one, `pgrep -fl run_journal_keeper`
  and kill what is already there; two had run side by side for five days
  when the weather archive check found them on 2026-11-15.
- **The registry's forest broadcast is daily.** A change in the registry
  reaches journalkeeper's `g_nodes` on the next broadcast or on a rerun of
  the forest bootstrap against the read API.
- **The web-backend dev login is seeded by hand.** One admin role with a
  null `ta_g_node_id` (`DEVRUN_API_USER` / `DEVRUN_API_PASSWORD` in
  `experiments/.env`); the dev-run runbook has the insert.
- **The environment outranks a repo's `.env`.** A shell that has sourced
  another `.env` (`set -a; . experiments/.env`) passes those values to
  every service it starts, ahead of the service's own `.env`. The only
  journal-DB login in `experiments/.env` is the read-only
  `DB_ANALYST_URL`. Start a service from a shell that has not sourced a
  foreign `.env`, and check the process's
  connections (`lsof -nP -p <pid> | grep TCP`) before trusting a run.
- **The gateway on the tap broker.** Its queue prefix is a constant
  (`web.gateway.`) that the `gw.analyst` login may not declare; run it
  through a harness that sets `gateway.consumer.QUEUE_PREFIX` to
  `gw.analyst.gateway.` (`2026-10-28-realtime-units-elm-check/run_gateway_on_tap.py`).
- **A snapshot that lags the scada decodes degraded.** If the scada sends
  a word version the consumer's snapshot lacks, the row is not written
  and the log says `Degraded decode`. Publish the version the consumer has,
  or regenerate the consumer first.
- **A service a script starts in the background cannot hear Ctrl-C.**
  Bash starts a background job with SIGINT ignored, `uv run` and the
  Python under it inherit that, and a service that stops on
  `KeyboardInterrupt` then never stops. Turn job control on in the script
  (`set -m`) and signal the job's process group (`kill -INT -- -$PID`);
  `2026-11-10-plant-crossing/run.sh` does.

## Taking it down

Stop the frontend, gateway, API, journalkeeper, capture and read API.
Leave the broker, the databases and `gnr rabbit` up; they are the laptop's
standing dev state. The experiment's runbook ends with its own restore
step for anything it placed.

## A FLO round trip

A sim scada, its LTN and the FLO service on the dev broker, the LTN asking
the FLO for a slot and bidding off the answer. The first run is
`2026-11-05-flo-dev-harness/`.

| part | where | start | ready when |
|---|---|---|---|
| broker, registry dev state, read façade | as above | | `curl localhost:8010/gnr/g-node-by-alias/d1.flo` serves class `Flo` |
| the FLO's identity | any | `mkdir -p ~/.config/gridworks/flo && curl -s localhost:8010/gnr/g-node-by-alias/d1.flo > ~/.config/gridworks/flo/g.node.gt.json` (once per laptop) | the file says `d1.flo`, class `Flo` |
| bruce's matrix | any | copy `heat_pump_water_tank_268a5f12.matrix.npz` (175 KB) from another laptop or the flo box into `~/.config/bruce/graph_optimizer/`, or build it once with `uv run pytest tests/test_generate_bid.py` in `optimal-flexibility` (about fifteen minutes, with its `.env.example` copied to `.env`) | the file is there, and `optimal-flexibility/.env` is absent or not `true` |
| layout pair | experiments | `./put_layout.sh dev check`, then `./put_layout.sh dev orange-house0` if a file differs | the orange pair (one 120 gallon tank, bruce tuning) under `~/.config/gridworks/scada/` and `.../ltn/` |
| broker capture | experiments | as above | `capturing vhost d1__1` |
| FLO service | gridworks-flo | `cp template.env .env` (the defaults are the dev broker and `d1.flo`); `uv sync --all-groups --all-extras`; `uv run gwflo rabbit` | `Binding d1.flo-… to amq.topic with gw.*.to.flo.flo-params` |
| LTN | gridworks-scada, repo root | `gws ltn run --message-summary` with the venv active | `awaiting_peer`, then waiting for `gw.house.operating.status` |
| sim scada | gridworks-scada, repo root | `gws run --message-summary` | the LTN logs the operating status |

A simulated layout needs a plant (scada executor `plant.md` "On a
simulated layout"). The laptop runs none on the broker, so the scada's
`.env` says `SCADA_PLANT_LINK=Standing`, the plant inside the scada; with
the default `Broker` every simulated sensor is silent, the LTN reads
`ScadaBlind=True` and never asks the FLO, and the watchdog stops the
scada after about six minutes.

The scada and LTN read `gridworks-scada/.env` at the repo root: both MQTT
clients on `localhost:1885` as `smqPublic` with TLS off
(`SCADA_GRIDWORKS_MQTT__*` and `LTN_SCADA_MQTT__*`; the LTN's defaults to
TLS on, so it needs its own TLS line), `LTN_DASHBOARD__PRINT_GUI=false`,
`LTN_WEATHER_SOURCE=Sim` (no weather service needed) and
`LTN_BID_LEAD_S`. Ready: `gws ltn run --dry-run` prints those three. The
orange LTN is `d1.isone.ct.newhaven.orange1`, so its FLO is `d1.flo` with
no configuration. The round trip: at `LTN_BID_LEAD_S` before the hour the
FLO logs `Request from d1.isone.ct.newhaven.orange1 …` and `Answered … in
<n> s: <k> pairs from bruce`, and the LTN logs its bid.

**Things that bit:**
- A bid lead longer than the minutes left in the hour fires the request
  as soon as the LTN starts (`LTN_BID_LEAD_S=3500`), which saves waiting
  for :57.
- A layout whose FLO tuning is alice needs an operator hold (ops word
  axiom 6), under which the scada refuses dispatch, so that LTN never asks
  the FLO. Use a bruce layout.
- `gws` runs only from the scada repo root: its interpreter line is the
  relative `gw_spaceheat/venv/bin/python`.
- The sim scada binds 8000. Stop it before moving the web-backend API to
  8000 for a page check.
- `gridworks-ltn`'s `ci.sh` publishes on the same vhost, and its stand-in
  `latest.price` makes a running LTN drop its bid (OPS-671). Do not run
  that gate while the stack has a bid out.
- The market maker's price topic is `mm/latest-price`. A stand-in
  published on `mm/latest.price` is not heard.

## A production-shaped journal DB: `tsdb_tap`

`tsdb_tap` is a second database in the `gw-data-pg` container: the schema
at `gridworks-data` head, and the production journal DB's `g_nodes`,
`reading_channels`, `layouts` and recent `layout.lite` messages copied in
as `gw_analyst`. It has no readings until something writes them. It is
for running a reader or the journalkeeper as production code against the
production channel table without touching production: a report replayed
from a journal pull resolves through the same rows it did in prod, and the
live fleet stream from the tap broker journals into it. Built 2026-10-24;
rebuild it whenever the copied tables are suspect (a layout change in the
fleet, a migration in `gridworks-data`).

The production source is `DB_ANALYST_URL` in `experiments/.env`; the local
`gw_admin` password is in the journalkeeper's `.env` (`GJK_DB_URL`).
Analyst statements time out after a few seconds, so the pulls below stay
simple (no correlated subqueries).

**Build** (from the umbrella dir; `$A` is the analyst URL, `$PW` the local
`gw_admin` password):

    docker exec gw-data-pg psql -U postgres -d postgres -c "create database tsdb_tap owner gw_admin"
    docker exec gw-data-pg psql -U postgres -d tsdb_tap -c "create extension if not exists timescaledb"
    docker exec gw-data-pg psql -U postgres -d tsdb_tap -c "create schema gridworks authorization gw_admin"
    (cd gridworks-data && GW_DATA_DB_URL="postgresql+psycopg://gw_admin:$PW@localhost:5433/tsdb_tap" uv run alembic upgrade head)
    for t in g_nodes reading_channels layouts; do
      psql "$A" -c "\copy (select * from gridworks.$t) to '/tmp/$t.csv' with (format csv, header)"
      docker exec -i gw-data-pg psql -U gw_admin -d tsdb_tap -c "\copy gridworks.$t from stdin with (format csv, header)" < /tmp/$t.csv
    done
    # the layout history the resolver reads: every hw1 layout.lite since a date ...
    psql "$A" -c "\copy (select * from gridworks.messages where message_type_name='layout.lite' and from_alias like 'hw1.%' and timestamp >= '2026-10-15') to '/tmp/ll.csv' with (format csv, header)"
    docker exec -i gw-data-pg psql -U gw_admin -d tsdb_tap -c "\copy gridworks.messages from stdin with (format csv, header)" < /tmp/ll.csv
    # ... and each house's newest before it, so every house has a layout in force:
    psql "$A" -tAc "select from_alias, max(timestamp) from gridworks.messages where message_type_name='layout.lite' and from_alias like 'hw1.%' and timestamp < '2026-10-15' group by 1"
    # then one \copy of those (from_alias, timestamp) pairs with an IN list, same shape as above.

The migration's `channel_id` data step runs on an empty `reading_channels`,
so the order matters: migrate first, copy second. The copied tables were
1893 channel rows (1511 with a `channel_id`), 6 layouts, 25 GNodes and
152 layout messages on 2026-10-24.

**Point a service at it:** the service's own `.env`, database name
`tsdb_tap` in place of `tsdb` (`GJK_DB_URL` for the journalkeeper, the
web-backend's DB URL for the readers). `gw_admin` is fine for dev.

**Feed it.** Two ways:

- **Live, from the tap broker:** in the journalkeeper's `.env` set
  `GJK_RABBIT__URL` to `GWEXP_TAP__URL` from `experiments/.env` (the
  analytics tap as `gw.analyst`, read-only to the fleet) and
  `GJK_SERVICE_ALIAS=gw.analyst.journal`, so the auto-delete queue
  `gw.analyst.journal-F…` sits under the prefix that login may declare;
  then `uv run python run_journal_keeper.py`. The `amqps` URL needs no
  `tls` block (a public cert). About twelve reports an hour per house.
  Restore both lines after the run.
- **Replay, from a journal pull:** pull the reports of a window as csv
  (`\copy (select id, timestamp, from_alias, created_at, persisted_at,
  message_type_name, payload from gridworks.messages where
  message_type_name='report.event' and timestamp between … and …)`) and
  push each row through `SemaMessagePersistor.persist_message(from_alias,
  persisted_at, codec.from_dict(payload, auto_upgrade=False,
  mode="degraded"), live=True)`, the path a broker delivery takes after
  the envelope is opened. Timing each call is the per-report cost of a
  journalkeeper change; run the same csv under two checkouts (`git
  worktree add --detach <dir> <sha>`, `uv sync --all-extras` there, `uv
  run --project <dir> python <harness>`) for a comparison.

- **A house's readings for a window**, for the readers (the web-backend
  on `tsdb_tap`, the visualizer page): one `\copy` per hour keeps each
  pull under the analyst timeout (about 10k rows and 2 s an hour for one
  house):

      psql "$A" -c "\copy (select r.* from gridworks.readings r join gridworks.reading_channels rc on rc.id=r.channel_id where rc.terminal_asset_alias='hw1.isone.me.versant.keene.oak.ta' and r.timestamp >= '2026-10-23 05:00+00' and r.timestamp < '2026-10-23 05:59:59.999+00') to '/tmp/oak_05.csv' with (format csv, header)"
      docker exec -i gw-data-pg psql -U gw_admin -d tsdb_tap -c "\copy gridworks.readings from stdin with (format csv, header)" < /tmp/oak_05.csv

  As of 2026-10-24 it holds oak and spruce for 2026-10-23 04:00–08:00
  UTC, the night of the 013 eras, and since 2026-10-25 the live fleet
  stream of 20:21–21:00 UTC that day (five houses' reports and
  snapshots, one kmlt observation), journaled by the kind-enum branch
  through the renamed `reading_channels`.

**The web-backend on it.** The API reads users and readings from one
database, so `tsdb_tap` gets a dev admin: `devrun-admin` with the
`DEVRUN_API_PASSWORD` from `experiments/.env`, hashed with the backend's
own bcrypt, one `admin` role with a null `ta_g_node_id`:

    H=$(cd gridworks-web-backend && uv run python -c "import bcrypt,sys; print(bcrypt.hashpw(sys.argv[1].encode(), bcrypt.gensalt()).decode())" "$DEVRUN_API_PASSWORD")
    docker exec gw-data-pg psql -U gw_admin -d tsdb_tap -c "insert into gridworks.users (id, username, hashed_password, is_active, created_at, updated_at) values (gen_random_uuid(), 'devrun-admin', '$H', true, now(), now()); insert into gridworks.user_installation_roles (user_id, role, ta_g_node_id) select id, 'admin', null from gridworks.users where username='devrun-admin';"

Then `BACKEND_TSDB_URL` in the backend's `.env` names `tsdb_tap`,
`BACKEND_API_PORT=8001` (8000 is the scada's), `uv run python -m api`, and:

    TOK=$(curl -s -X POST localhost:8001/api/v2/sessions -d "username=devrun-admin" -d "password=$DEVRUN_API_PASSWORD" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")
    curl -s -o /tmp/bundle.json -w '%{http_code}\n' -H "Authorization: Bearer $TOK" "localhost:8001/api/v2/installations/hw1.isone.me.versant.keene.oak/synced.readings.bundle?start=2026-10-23T05:30:00Z&end=2026-10-23T06:10:00Z&channels=buffer-depth1,buffer-cold-pipe,buffer-hot-pipe,hp-lwt,dist-flow"

The eight windows of 2026-10-24 (house, UTC, answer on `main` that day):
oak 04:00–05:00 200; oak 05:30–06:10 500; oak 05:43–05:56 500; oak
04:00–08:00 500; spruce 04:00–04:50 200; spruce 05:45–07:00 200; spruce
05:10–06:00 500; spruce 06:30–07:25 500. The 500 is the bundle word's
`ChannelDefinitionBijection` axiom: the query groups by (name, unit, unit
type) and reaches thirty minutes before the window, so a window within
thirty minutes of a unit change gets two series of one name. Restore the
backend's `.env` after.

**The visualizer page on it.** The frontend dev server (`vite` from
`gridworks-web-frontend`) proxies `/api` to port 8000, so for a page check
run the api with `BACKEND_API_PORT=8000` for that run and
`BACKEND_PRICE_FORECAST_URL` set (`template.env`), then log in as
`devrun-admin` at `localhost:5173/gridworks-web-frontend/login/`. A
headless check with the installed Chrome needs only `playwright-core`
(`channel: 'chrome'`) in a scratch folder; the oak visualizer drew every
plot this way on 2026-10-25.

**The FLO re-run on it.** The visualizer's FLO view gains a re-run panel
when the backend it talks to mounts the route: install bruce beside the
API with `uv sync --group dev --group rerun` (optimal-flexibility `main`
as the lock pins it) and start the api with `BACKEND_FLO_RERUN=in-process`.
The panel edits the hour's bruce penalty tuning and draws bruce's answer
in place of the journaled plot; a solve takes about six seconds once the
tank shape's matrix is cached under `~/.config/bruce/graph_optimizer`,
and a shape never solved on this laptop needs
`CAN_COMPUTE_TRANSITION_MATRICES=true` once. bruce reads `flo.params` at
the version its snapshot vendors (002 on 2026-11-15); an older hour
answers 422 saying so. Checked 2026-11-15 on beech's 02:00Z hour of that
day from `tsdb_tap`: the unchanged re-run reproduced the journaled path,
and the stability penalty off changed it, at the API and on the page.
A page check beside another session's dev server: in dev mode the
browser calls the API at port 5173 whatever port vite took, so build a
preview instead, `VITE_GRIDWORKS_API_BASE_URL=http://localhost:<api port>
vite build --outDir <scratch>/dist` then `vite preview --outDir
<scratch>/dist --port 4173` (4173 is in the backend's CORS list; 5176 is
not), and drive it with `playwright-core` as above.

**Reset between runs**, keeping the copied tables and the layout history:

    docker exec gw-data-pg psql -U gw_admin -d tsdb_tap -c "truncate gridworks.readings; delete from gridworks.messages where message_type_name <> 'layout.lite'"

**Refresh the copied tables:** `truncate gridworks.readings,
gridworks.reading_channels, gridworks.layouts, gridworks.g_nodes` and
repeat the copies. `layout.lite` rows the live run journaled stay and are
part of the history.

**Things that bit:** `gridworks-data`'s own `.env` names a database that
does not exist, so its alembic runs need the URL override above. `psql`
cannot parse a `+psycopg2` URL; use the plain `postgresql://` form or
`docker exec`.

## A scada and its plant in containers

`2026-11-11-beech-sim-compose/compose.yaml` stands up a sim scada, the
sim plant it runs and the two brokers they meet on with `docker compose
up --build -d`, beside the laptop's standing stack: the four share one
network namespace and publish no port, so nothing collides with port
8000 or the standing broker. It builds from the sibling
`gridworks-scada` and `gridworks-terminalasset` checkouts as they stand,
so check both branches first. The scada image's one recipe is
`dev-sim/scada.Dockerfile`, and the house is the layout pair in
`dev-sim/beech1/`.

`dev-sim/` is the same idea grown to a whole `d1` world as one Pod for
`podman kube play`: four houses (the Beech twins and the Elm twins), the
FLO, price, the market maker, weather, the GNode registry, the journal
and the web app. It publishes 5173, 8100 and 5434
on the host (5433 is `gw-data-pg`'s). Its README has the run.

## Leaving it better

A session that uses this recipe and finds a step missing, a port
colliding or a readiness check absent fixes the smallest piece in the
repo that owns it and notes the item on OPS-614, which is the contract
every service is converging on.

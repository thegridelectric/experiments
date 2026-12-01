# dev-sim

What this is: the dev simulation as one Pod for `podman kube play`. Four
simulated houses, two Beech and two Elm (a scada, a plant and an LTN
each), run with the FLO, the price service, the market maker, the
weather service, the journal and the web app, all in universe `d1`, run
`d1__1`. It is a
standing stack and has no date. The record of its first runs is
`../2026-11-11-beech-sim-compose/`.

## Run

    ./run.sh
    ./stop.sh

`run.sh` builds the images and plays `pod.yaml`. It needs Podman, the
ISO-NE account in `./price.env` and `./mm.env` (gitignored; `pod.yaml`'s
header gives the names), and the bruce volume filled once per house
shape (`./fill-bruce.sh`; the command is in `pod.yaml`'s header).

`sources.txt` names the commit of every repo the pod is built from.
`fetch-sources.sh` clones each sibling checkout into `./.sources/` at
that commit, and the builds and the house generator read only
`./.sources/`, so a sibling's branch and working tree do not matter and
are not touched. Each image has its commit as the label `gw.source`. To
move a pin, change its line and run `./run.sh`; a change to the
`tlayouts` or `gridworks-scada` pin also needs `./gen_layout.sh`.

Three ports are published on the host: the web app on 5173
(`http://localhost:5173/gridworks-web-frontend/`, login `beech` /
`beech`), the realtime gateway on 8100, and the journal database on
5434. The page calls the host that served it. Everything else is on
the pod's localhost.

`stop.sh` drops the journal database with the pod. `./eventstore`, the
four events folders and the bruce volume stay.

## The houses

Each house is `d1.isone.me.versant.keene.<house>`:

| Folder | House | Shown as | Storage mode | Plant | Local broker | Events |
|---|---|---|---|---|---|---|
| `house/` | beech1 | Beech - All Tanks | `AllTanks` | `BeechPlant.fmu` | 1883 | `events/` |
| `house-buffer/` | beech2 | Beech - Buffer Only | `BufferOnly` | `BeechPlant.fmu` | 1884 | `events-buffer/` |
| `house-elm/` | elm1 | Elm - All Tanks | `AllTanks` | `ElmPlant.fmu` | 1886 | `events-elm/` |
| `house-elm-buffer/` | elm2 | Elm - Buffer Only | `BufferOnly` | `ElmPlant.fmu` | 1887 | `events-elm-buffer/` |

A pair is one plant in the two storage modes, so the two can be
compared: their operational params differ in `SeasonalStorageMode` and
the scada's alias, and nothing else. Beech has a Siegenthaler loop
(`gw.house0.layout`) and Elm has none (`gw.house0.no.sieg`). All four
LTNs bid into the one market maker, `d1.isone.me.versant.keene`, and
read the one weather bundle, so the houses share a market and a day.

`gen_layout.sh` builds them with tlayouts' `sim_gen.py`, with tlayouts
and the scada at their commits in `sources.txt`.

## Files

- `run.sh`: builds the images (cached layers; a later run rebuilds an
  image only when its files changed) and starts the pod.
- `build.sh`: the image builds, on their own.
- `package.sh`: zips the images this tree builds and the files another
  box needs to run the sim, without the sibling checkouts.
  `./package.sh --dry-run` lists them. The zip's `run.sh` loads those
  images, pulls Rabbit, Mosquitto, Postgres and Timescale, and plays
  the pod. It holds `price.env` and `mm.env`.
- `stop.sh`: stops the pod. The journal database goes with it.
  `./eventstore`, the four events folders and the bruce volume stay.
- `pod.yaml`: the stack as one Pod, for
  `podman kube play`: four scada+ta pairs (AllTanks beech1 and elm1,
  BufferOnly beech2 and elm2) and an LTN for each, the FLO they ask, the price
  service the LTNs read (`gwpf rabbit` and `gwpf api`, one image), the
  market maker they clear against (`gwmm rabbit`), the weather service
  they read (`gwwf rabbit` and `gwwf api`, its own Postgres on
  pod port 5436, dev records minted at each start), and the journal: the
  ear writing `./eventstore` (`ear listen --no-s3`), TimescaleDB
  published on host port 5434, the keeper, and the web app on host
  port 5173 (`http://localhost:5173/gridworks-web-frontend/`, login
  `beech` / `beech`). The container serves the production build, and
  the page calls the host that served it; the API and the realtime
  gateway stay on the pod. The
  FLO runs under
  memory and CPU limits.
- `price.Dockerfile`, `price.Dockerfile.dockerignore`: the price
  service's image, built with a `gridworks-price-forecast` checkout as
  its context. `./price.env` (gitignored) holds the ISO-NE account.
- `mm.Dockerfile`, `mm.Dockerfile.dockerignore`: the market maker's
  image, built with a `gridworks-marketmaker` checkout as its context.
  `./mm.env` (gitignored) holds the ISO-NE account. The house's
  operational params name this maker, `d1.isone.me.versant.keene`.
- `journal.Dockerfile`, `journal.Dockerfile.dockerignore`: the journal
  keeper's image, built with a `gridworks-journalkeeper` checkout as
  its context. `journal_boot.py` creates the dev roles and the
  `gridworks` tables before the keeper starts.
- `weather.Dockerfile`, `weather.Dockerfile.dockerignore`: the weather
  service's image, built from
  the `gridworks-weather-forecast` checkout.
  The scada and the LTN read `http://127.0.0.1:8531/d1-weather`.
- `ear.Dockerfile`, `ear.Dockerfile.dockerignore`: the ear's image,
  built from the `gridworks-ear` checkout.
  With `--no-s3` it writes each message under `./eventstore`.
- `web.Dockerfile`, `web.Dockerfile.dockerignore`: the web backend's
  image, built with a `gridworks-web-backend` checkout as its context.
  `python -m api` reads the journal; `python -m gateway` serves the
  realtime page.
- `frontend.Dockerfile`, `frontend.Dockerfile.dockerignore`: the web
  frontend's image, built with a `gridworks-web-frontend` checkout as
  its context. Vite proxies `/api` to the API in the pod. At start the
  container reads each house's GNode alias and `WeatherBundleName` from
  the four house folders into `VITE_HOUSE_WEATHER_BUNDLES`, so the
  weather panel draws the bundle that house's operational params name.
- `flo.Dockerfile`, `flo.Dockerfile.dockerignore`: the FLO's image, built
  with a `gridworks-flo` checkout as its context and the sibling
  `optimal-flexibility` as the `bruce` context.
- `flo_matrix.py`: fills the bruce volume with a house's transition
  matrices, one per seasonal storage mode, run once in the FLO's image.
  Beech's took 535 s (AllTanks) and 1105 s (BufferOnly) on one core,
  peaking at 452 MB.
- `fill-bruce.sh`: runs `flo_matrix.py` for `./house` and `./house-elm`.
  Elm's store and bruce tuning are Beech's, so its matrices are Beech's
  and its run loads them.
- `flo/g.node.gt.json`: the FLO's identity, `d1.flo` under the dev
  universe's GNodeId. Written by the generator.
- `sources.txt`, `fetch-sources.sh`: the commit of each repo the pod is
  built from, and the script that puts `./.sources/<repo>` at it.
- `scada.Dockerfile`, `scada.Dockerfile.dockerignore`: the scada's image,
  built with a `gridworks-scada` checkout as its context.
- `build-scada-arm64.sh`: the same image for linux/arm64. Needs the
  qemu-aarch64 binfmt; never run to completion here.
- `gen_layout.sh`: the houses, from `sim_gen.py` in the pinned tlayouts,
  run in the scada's environment. beech1 and elm1 are AllTanks; beech2
  and elm2 are BufferOnly. It sets each TerminalAsset's display name.
- `house/hardware-layout.json`, `house/operational-params.json`: the
  AllTanks generator output, a `gw.house0.layout` and a
  `gw.house0.operational.params`. Regenerating gives the same params
  and a layout that differs only in its component and ShNode ids.
- `house/ta-deed.json`: the AllTanks house's `ta.deed`, a simulated
  asset attested so the scada accepts dispatch. Written by the generator.
- `house/plant-overrides.json`: the plant's `--fmu-overrides`. Written by
  hand. Holds the outdoor temperature and `PZoneValve` (175 W).
- `house-buffer/`: the BufferOnly pair, `d1.isone.me.versant.keene.beech2`,
  the same plant overrides. Written by the generator.
- `house-elm/`, `house-elm-buffer/`: Elm's two pairs, each a
  `gw.house0.no.sieg` and a `gw.house0.no.sieg.operational.params`, with
  the same plant overrides. Written by the generator.
- `mosquitto-1884.conf`, `mosquitto-1886.conf`, `mosquitto-1887.conf`:
  the local brokers of beech2, elm1 and elm2, each on the port in its
  name. beech1's is Mosquitto's own no-auth config on 1883.

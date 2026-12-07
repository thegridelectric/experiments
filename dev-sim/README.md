# dev-sim

What this is: the dev simulation as one Pod for `podman kube play`. Four
simulated houses, two Beech and two Elm (a scada, a plant and an LTN
each), run with the FLO, the price service, the market maker, the
weather service, the GNode registry, the journal and the web app, all in
universe `d1`, run `d1__1`. It is a
standing stack and has no date. The record of its first runs is
`../archive/2026-11-11-beech-sim-compose/`.

## Run

    ./run.sh
    ./stop.sh

`run.sh` pulls the images `pod.yaml` names and plays it. It needs
Podman, the ISO-NE account in `./price.env` and `./mm.env` (gitignored;
`pod.yaml`'s header gives the names), and the bruce volume filled once
per house shape (`./fill-bruce.sh`).

Nothing is built here. Every service's repo publishes its image to
GHCR as `ghcr.io/thegridelectric/<package>:<YYYYMMDD>__<short sha>`,
the commit's UTC date and first seven hex, and `pod.yaml` names that
tag for each container, so a pin is one line and its commit is readable
off the tag. To move a pin, edit the tag and run `./run.sh`. The full
commit is inside the image as the label
`org.opencontainers.image.revision`.

`sources.txt` names the commit of the three repos `houses.sh` reads:
tlayouts, grid-node-registry and gridworks-scada. `fetch-sources.sh`
clones each sibling checkout into `./.sources/` at that commit, and
`houses.sh` reads only `./.sources/`, so a sibling's branch and working
tree do not matter and are not touched. The registry and scada lines
equal the commits their images were built from, and `run.sh` stops
when a tag and its line disagree. `run.sh` also stops when the
committed houses differ from what the pins give; a change to any of the
three needs `./houses.sh` and a read of its diff. A box that only plays
the pod needs none of this: the house folders are committed.

Three ports are published on the host: the web app on 5173
(`http://localhost:5173/gridworks-web-frontend/`, login `beech` /
`beech`), the realtime gateway on 8100, and the journal database on
5434. The page calls the host that served it. Everything else is on
the pod's localhost.

`stop.sh` drops the journal database and the registry's database with
the pod. `./eventstore`, the four events folders and the bruce volume
stay.

## The houses

Each house is `d1.isone.me.versant.keene.<house>`, and its folder is
named for it:

| Folder | Shown as | Storage mode | Plant | Local broker | Events |
|---|---|---|---|---|---|
| `beech1/` | beech-at | `AllTanks` | `BeechPlant.fmu` | 1883 | `events-beech1/` |
| `beech2/` | beech-buf | `BufferOnly` | `BeechPlant.fmu` | 1884 | `events-beech2/` |
| `elm1/` | elm-at | `AllTanks` | `ElmPlant.fmu` | 1886 | `events-elm1/` |
| `elm2/` | elm-buf | `BufferOnly` | `ElmPlant.fmu` | 1887 | `events-elm2/` |

A pair is twins: one spec, the real house's, simulated at two aliases.
Their layouts differ only in identity. The first runs `AllTanks` and
the second `BufferOnly`, so the two variants can be compared, and the
variant is only in the operational params. Beech has a Siegenthaler
loop (`gw.house0.layout`) and Elm has none (`gw.house0.no.sieg`). All
four LTNs bid into the one market maker, `d1.isone.me.versant.keene`,
and read the one weather bundle, so the houses share a market and a
day.

Nothing here makes a house. tlayouts writes all four at the commit in
`sources.txt`, with the GNodeIds the registry's dev seed issues.
`houses.sh` copies each layout byte for byte, sets the second twin's
storage mode by authoring its params again through the scada's class
for that word, writes each `ta.deed`, and copies the FLO's GNode from
the registry's export. The result is committed.

The names the web app shows are the DisplayNames of the TerminalAssets
in the registry's dev seed. The pod runs the registry, the keeper
writes `g_nodes` from its `g.node.forest`, and the web API reads
`g_nodes`.

## Files

- `run.sh`: checks the houses against `sources.txt`, pulls the images
  and starts the pod.
- `stop.sh`: stops the pod. The journal database and the registry's
  database go with it. `./eventstore`, the four events folders and the
  bruce volume stay.
- `pod.yaml`: the stack as one Pod, for `podman kube play`, every
  container at a published image: four scada+ta pairs (AllTanks beech1
  and elm1, BufferOnly beech2 and elm2) and an LTN for each, the FLO
  they ask, the price service the LTNs read (`gwpf rabbit` and `gwpf
  api`, one image), the market maker they clear against (`gwmm
  rabbit`), the weather service they read (`gwwf rabbit` and `gwwf
  api`, its own Postgres on pod port 5436, dev records minted at each
  start), the registry (`gnr rabbit` as `d1.gnr`, its own Postgres on
  pod port 5435, seeded with the dev universe at each start), and the
  journal: the ear writing `./eventstore` (`ear listen --no-s3`),
  TimescaleDB published on host port 5434, the keeper, and the web app
  on host port 5173 (`http://localhost:5173/gridworks-web-frontend/`,
  login `beech` / `beech`). The web container builds the production
  bundle inside the frontend's dev-server image and serves it with
  `vite preview`; the page calls the host that served it, and the API
  and the realtime gateway stay on the pod. The FLO runs under memory
  and CPU limits.
- `images.sh`: the image list and the FLO image, read from `pod.yaml`.
  Sourced by `run.sh` and `fill-bruce.sh`.
- `journal_boot.py`: creates the dev roles, the `gridworks` tables and
  the web login before the keeper starts, in the keeper's image.
- `flo_matrix.py`: builds the transition matrix a house's FLO requests
  key on (its storage mode, the tuning's layer count, its store) into the
  bruce volume, run once in the FLO's image. A BufferOnly house has 9
  layers and an AllTanks house 27, so the twins need two matrices.
- `fill-bruce.sh`: runs `flo_matrix.py` for every house folder here
  (one with an `operational-params.json`) in the FLO image `pod.yaml`
  names. Houses that share a store and bruce tuning share a matrix, and
  a run whose matrix is already in the volume loads it in a second. The
  27-layer matrix is hours on one core; one built elsewhere is copied
  into the volume under its own name.
- `flo/g.node.gt.json`: the FLO's identity, `d1.flo`, a copy of the
  registry's export. Written by `houses.sh`.
- `sources.txt`, `fetch-sources.sh`: the commit of each repo
  `houses.sh` reads, and the script that puts `./.sources/<repo>` at it.
- `houses.sh`, `twin_houses.py`: write the four house folders and
  `flo/` from the pinned tlayouts and registry, with the Python run in
  the scada's environment at its pin. `./houses.sh --check` fails when
  the committed folders differ from a fresh write.
- `beech1/`, `beech2/`: each house's `hardware-layout.json` (a
  `gw.house0.layout`), `operational-params.json` (a
  `gw.house0.operational.params`) and `ta-deed.json`, a simulated asset
  attested so the scada accepts dispatch.
- `elm1/`, `elm2/`: the same three files for Elm, a `gw.house0.no.sieg`
  and a `gw.house0.no.sieg.operational.params`.
- `plant-overrides.json`: every plant's `--fmu-overrides`. Written by
  hand. It has the outdoor temperature and `PZoneValve` (175 W).
- `mosquitto-1884.conf`, `mosquitto-1886.conf`, `mosquitto-1887.conf`:
  the local brokers of beech2, elm1 and elm2, each on the port in its
  name. beech1's is Mosquitto's own no-auth config on 1883.

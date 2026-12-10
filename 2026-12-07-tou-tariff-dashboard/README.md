# tou-tariff-dashboard, 2026-12-07

> What this is: the dashboard half of the residential TOU tariff
> experiment (OPS-729, OPS-726): the price plot's pink bands and prices
> over Thanksgiving 2026 at elm, drawn from the tariff the house's layout
> states. Verdict: PASS for the bands and the prices; the axis title is
> open. The logbook entry is the index record.

## Why

At 08:00 on Thanksgiving 2026 the Keene Road page showed a price of
negative $415/MWh (OPS-726): the price service priced the hour off-peak
and the dashboard, which knew no holidays, subtracted the weekday
on-peak premium anyway. The design puts the tariff, holidays included,
on one word, `residential.tou.tariff` 000, sent in `layout.lite` 015,
and every reader takes it from there. This run asks whether the
dashboard's reader does: no band and no negative hour on the holiday,
bands at 07-12 and 16-20 on the weekdays around it.

## Setup

Two stacks, both on the `jm/layout-lite-015` branches.

**The dev-sim pod** (`../dev-sim`, pins moved in this session): scada
`7c4a697`, web-frontend-dev `f41ac5a`, web-backend `69ce562`,
journalkeeper `829e721` (main, which reads 015), tlayouts `f17ac7d`
for the houses. The four sim scadas sent `layout.lite` 015 at boot,
the journal persisted them, and the house summaries route served all
four with the Versant tariff. The pod's journal had no
`gw.price.forecast` or `flo.params` yet (the LTN asks the FLO five
minutes before its first slot), so its price panel was empty and the
band check moved to the second stack.

**The laptop stack against `tsdb_tap`** (`../dev-stack-recipe.md` "A
production-shaped journal DB"): the branch web-backend api on port
8001 with its `.env` naming `tsdb_tap`, a `vite build` of the branch
frontend with `VITE_GRIDWORKS_API_BASE_URL=http://localhost:8001`
served by `vite preview` on 4173, driven headless with
`playwright-core` on the installed Chrome as `devrun-admin`. Into
`tsdb_tap`, from the production journal: every `latest.price` and
`gw.price.forecast` message and elm's `flo.*` messages with timestamps
in 2026-11-25 00:00Z to 2026-11-28 12:00Z (161 rows). Elm's layout was
set to 015: its newest journaled `layout.lite` (013, 2026-10-28) with
tlayouts' Versant instance as `Tariff` and `Version` 015, validated
through the scada snapshot's `LayoutLite`, written as a `layout.lite`
message and as elm's `gridworks.layouts` row.

## Found

Page `/visualizer/hw1.isone.me.versant.keene.elm/`, windows
2026-11-25 06:00 to 11-27 06:00 ET and 11-26 06:00 to 11-28 06:00 ET.

- **Wed Nov 25: PASS.** Exactly two bands, 07:00-12:00 and 16:00-20:00.
- **Thu Nov 26, Thanksgiving: PASS.** No band in either window.
- **Fri Nov 27: PASS.** Exactly two bands, 07:00-12:00 and 16:00-20:00;
  none on Sat Nov 28 before 06:00.
- **No negative hour: PASS.** Real-time 82.3 to 188.9 $/MWh, forecast
  95.6 to 108.8; at 08:00 on Nov 26 the forecast reads 108.31 and the
  real-time 101.80.
- **The axis title in the tariff's zone: OPEN.** No plot has a time
  axis title; the ticks read in local time. The branch sets a title
  only on the FLO horizon panels and only when asked
  (`src/visualizer/plot-configs.ts:552`). Either the price plot gets
  the title or the bar is restated as the tick zone.
- The first window drew only the real-time series; the second drew
  the day-ahead forecast too, 50 points each. Not a failed request;
  the forecast lookup takes the window's start hour.
- **The pod end to end: PASS.** Four houses, `layout.lite` 015
  journaled and served with the Versant tariff (10 holidays,
  `America/New_York`). After the price actor fix (below) and a pod
  restart at 22:28 ET, the actor announced its document 31 s after
  start, the journal took it, and the elm1 page, window 2026-12-07
  23:00 to 12-08 23:00 ET, drew exactly two bands on Tue Dec 8, 07:00
  to 12:00 and 16:00 to 20:00, a day-ahead forecast of 68.8 to 110.8
  $/MWh and 93.2 at 08:00 on-peak, no negative hour. No real-time
  series yet: the pod's market maker had cleared one hour.
- One console error per page load: `404 GET .../flo.rerun`, the
  re-run panel probing a route this api does not mount. Unrelated.

## Next

The price panel on the pod is done (see Found). What the run leaves is
the axis title question above, and the stack gap the price actor
showed: the pod has no readiness ordering, so any actor that
broadcasts once at boot can lose the message before the journal has
bound its queue. The price actor now waits for its channel and a
startup delay and sends the kept document once at start (gwpf
`5cb5a77`, `cdd0b4f`); the weather actor does the same (gwwf
`dddb712`). On 2026-12-09 the pod ran both: the price forecast was in
the journal 39 s after the pod started and the first weather forecasts
and observations 41 s after, each after its actor's 30 s delay.

The price actor finding, for the record: at 21:55 ET the four LTNs
asked the FLO and the journal took their `flo.params`, naming forecast
`4772fae0`, but the journal had no `gw.price.forecast` and the route
answered 404. The actor had built that document at 21:17:51.87 ET,
within a second of its start (the `price-data` volume is an emptyDir,
new with the pod), and broadcast it at once; the ear bound its queue
at 21:17:52 and the keeper later still, so rabbit had no queue for
the broadcast and dropped it. gwbase `send` is fire-and-forget, so
the actor's own log says "published". The hourly check then found the
document current and sent nothing.

## Timeline

- 21:10 ET session start; pins moved in `../dev-sim/pod.yaml` and
  `sources.txt`.
- 21:12 tlayouts branch had no `output/elm1-sim/`; main merged into
  `jm/layout-lite-015` (commit `0c7ff63`), sims regenerated with the
  scada venv's python, elm sims committed (`f17ac7d`). The regen also
  took elm's boiler out of service, as main's gen states.
- 21:18 pod up on the new pins; all four scadas sent 015 at 02:18Z and
  the journal persisted them.
- 21:20 pod page: login, every panel but price; price route 404
  (no journaled forecast).
- 21:23 `tsdb_tap` loaded with the Thanksgiving price rows and elm's
  015 layout; api on 8001, preview on 4173.
- 21:27 page check on the laptop stack: bands and prices as above.
- 21:58 pod price route 404; the journal has `flo.params` and no
  forecast. Cause found in the price actor's log and the ear's.
- 22:26 gwpf fix pushed (`5cb5a77`), image `20261208__5cb5a77`
  pinned in `../dev-sim/pod.yaml` with
  `GWPF_ANNOUNCE_STARTUP_DELAY_S=30`.
- 22:28 pod restarted; 22:29:18 the actor published and the journal
  took the forecast; 22:32 elm1 page captured, bands and prices as in
  Found.
- 2026-12-09 16:27 pod restarted on gwpf `20261208__cdd0b4f` and gwwf
  `20261209__dddb712`, both with a 30 s startup delay; journal
  `persisted_at` 16:28:29 for `gw.price.forecast` and 16:28:31 for
  three `gw.weather.forecast` and two `gw.weather.observation`, the
  ear having bound its queue at 16:27:54.

## Analysis notes

The prices on the plot are the page's flat series: the delivery
premium of each hour's period, read off the tariff, subtracted from
the price with delivery. The real-time series over Nov 25 to 27 is
the production MarketMaker's `latest.price`; the forecast is
`hw1.isone.price`'s. Elm's 015 layout is a constructed input, not a
message the house sent: everything but `Tariff` and `Version` is its
013 layout.

What is sema here and what is not: the verdict is a `gw.experiment.run`
instance; the constructed input is a validated `layout.lite` 015
instance; the price rows the page drew are `latest.price` and
`gw.price.forecast` instances in the store, re-pulled by the command
below and not committed. The observations the bar turns on (which hours
had a band, the 08:00 price) are not sema: they are Plotly's own state
read off the page, reduced by `read_plot.py` to typed rows. The word
that retires that is named in the script.

## Folder contents & experimental method

The price and FLO rows came from the immutable store (the production
journal DB, `DB_ANALYST_URL`), re-pullable by anyone. The screenshots
and plot data were GENERATED by this run's headless browser against
the laptop stack. The run touched no deployed service; the dev-sim
pod was stopped and restarted on the laptop.

- `evidence/check3-1-2026-11-25T0600-*.png`, `-full` and
  `-price-plot`: the page and its price panel, window Nov 25 06:00
  to Nov 27 06:00 ET. `evidence/check3-1-2026-11-25T0600.json`: the
  Plotly traces and band shapes of that render, read off the graph
  div. Generated.
- `evidence/check3-fri-1-2026-11-26T0600-*`: the same for Nov 26
  06:00 to Nov 28 06:00 ET. Generated.
- `evidence/check1-dec07-09-price-empty.png`: the pod page's empty
  price panel, 21:20 ET. Generated.
- `evidence/check4-pod-2026-12-07T2300-full.png` and `.json`: the pod
  page for elm1 after the restart, window Dec 7 23:00 to Dec 8 23:00
  ET, and its Plotly state. Generated by `capture_plot.mjs`.
- `evidence/hw1.isone.me.versant.keene.elm.scada-layout.lite-015.json`:
  the constructed elm layout loaded into `tsdb_tap` (see Setup).
- `evidence/houses.log`, `evidence/pod-start-tail.log`: the house
  regeneration and the pod start.
- `instances/hw1.isone.me.versant.keene.elm-thanksgiving-gw.experiment.run-001.json`:
  the run, from `emit_instances.py`.

Regenerate from scratch (umbrella dir; `$A` the analyst URL):

    psql "$A" -c "\copy (select id, timestamp, from_alias, created_at, persisted_at, message_type_name, payload from gridworks.messages where timestamp between '2026-11-25 00:00+00' and '2026-11-28 12:00+00' and (message_type_name in ('latest.price','gw.price.forecast') or (message_type_name like 'flo.%' and from_alias like '%elm%'))) to '/tmp/prices.csv' with (format csv, header)"
    docker exec -i gw-data-pg psql -U gw_admin -d tsdb_tap -c "\copy gridworks.messages (id, timestamp, from_alias, created_at, persisted_at, message_type_name, payload) from stdin with (format csv, header)" < /tmp/prices.csv
    # elm's layout as 015: insert evidence/hw1...layout.lite-015.json as a layout.lite message from hw1.isone.me.versant.keene.elm.scada and as the payload (version '015') of elm's gridworks.layouts row
    (cd gridworks-web-backend && uv run python -m api)          # .env: tsdb_tap, BACKEND_API_PORT=8001
    (cd gridworks-web-frontend && VITE_GRIDWORKS_API_BASE_URL=http://localhost:8001 npx vite build --outDir /tmp/dist && npx vite preview --outDir /tmp/dist --port 4173)
    (cd experiments/2026-12-07-tou-tariff-dashboard && uv run python emit_instances.py)

The display view of a captured render, one row per plotted hour with
each series' value and whether a band covers it, and the bands and the
08:00 hours printed:

    uv run python read_plot.py evidence/check3-1-2026-11-25T0600.json
    uv run python read_plot.py evidence/check3-fri-1-2026-11-26T0600.json

- `capture_plot.mjs`: the headless capture of a page's price panel,
  writing the state `read_plot.py` reads (usage in its header).
- `read_plot.py`: the typed reader of a captured render. Hand-coded:
  no sema word states the period an hour was rendered as; the word
  that retires it is a `tou.period.observation`.
- `evidence/PROVENANCE.md`: where each evidence file came from, with
  the sha256 of the constructed layout.

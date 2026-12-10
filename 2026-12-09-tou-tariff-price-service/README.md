# tou-tariff-price-service, 2026-12-09

> What this is: the price half of the residential TOU tariff experiment
> (OPS-729, toward OPS-726): the price service's forecast and the
> MarketMaker's cleared price, both reading delivery from the
> `residential.tou.tariff` word, against the tariff the pod's houses
> state and the page reads. Verdict: PASS. The logbook entry is the
> index record.

## Why

The price service and the MarketMaker each kept a hand copy of the
Versant A-1 sheet, and the dashboard kept a third that knew no
holidays; at 08:00 on Thanksgiving 2026 the page showed a negative
price (OPS-726). The design puts the tariff on one word and has every
reader take it from there. The dashboard half ran on 2026-12-07
(`../2026-12-07-tou-tariff-dashboard/`). This run asks whether the
other two readers do: the forecast's delivery for every hour of its
window and the maker's Delivery component at the top of the hour are
what the word's reading rule gives, the maker names the tariff by the
word's Alias, no hour is negative, and the tariff the page reads for
each house is the same text.

## Setup

The dev-sim pod (`../dev-sim`), restarted on two moved pins: gwpf
`20261209__6a98d76` and gwmm `20261209__06bff15`, the `jm/tariff-from-word`
branches of the price service and the MarketMaker, whose `tariff.py`
reads the registry's Versant instance from the snapshot's sample. The
rest of the pod as the 12-07 run left it: scada `7c4a697`, web-backend
`69ce562`, web-frontend-dev `f41ac5a`, journalkeeper `829e721`,
tlayouts `f17ac7d` for the four sim houses. The pod's journal is new
with the pod.

The check is `check_delivery.py`, run in the price service's own
environment so the reader under test prices each hour: for the
forecast, every hour's price, the word's delivery, the wholesale
remainder and the rung; for a cleared price, the Delivery component
against the word's delivery for the slot and TariffAlias against the
instance's Alias. The page's inputs were read off the pod's API with
the login the page uses: each house's summary (the layout and its
`Tariff`), elm1's forecast in force and the market's latest prices.

## Found

- **Forecast, 72 hours from Wed 12-09 18:00 ET: PASS.** Every hour's
  delivery is the word's for its rung and season: 588.532 on-peak
  (07:00-12:00 and 16:00-20:00 on the weekdays), 64.429 shoulder
  (12:00-16:00 on the weekdays, 07:00-20:00 on Saturday), 58.556
  off-peak. The wholesale remainder is 30.9 to 52.8 $/MWh on every
  hour; no hour is negative. The on-peak start at 07:00 Thursday and
  the end at 20:00 are read the same by the service and the word.
- **Cleared price, slot 18:00 ET: PASS.** Price 650.902, Delivery
  component 588.532, the word's on-peak winter price for that hour;
  TariffAlias `versant.a1.home.eco.bonus`, the instance's Alias. The
  wholesale part is 62.370, against the forecast's 47.770 for the same
  hour: the real-time price against the day-ahead.
- **The page reads the same text: PASS.** All four sim houses' summaries
  serve `layout.lite` 015 whose `Tariff` equals the registry sample
  byte for byte as a decoded word, as does the fleet fallback route;
  elm1's forecast in force is the journaled document (`efd4f6e8`), and
  the market's latest-prices route serves the 18:00 clearing with its
  Delivery component. The page's reading of that text was verified on
  12-07; with the text equal, the page, the service and the maker price
  every hour from one word.
- **The boot broadcast: PASS.** The actor announced its document 30 s
  after building it and the journal had it at 17:58:30, 35 s after the
  pod started.
- **The holiday clause is not live-testable this week.** No tariff
  holiday falls in a 72-hour forecast window before 12-25. The
  Thanksgiving hour is pinned by both readers' tests on the Versant
  instance (`tests/test_tariff.py` in each repo) and by the 12-07
  dashboard run against `tsdb_tap`.
- The page was not captured headless: the laptop has no npm, so the
  12-07 run's `capture_plot.mjs` could not be installed. The page's
  inputs were read off the API instead.

## Timeline

- 17:57:02 ET pins moved in `../dev-sim/pod.yaml`.
- 17:57:55 pod played on the new pins (`logs/pod-restart.log`).
- 17:57:58 the price actor built its forecast; 17:58:30 the journal
  persisted it.
- 17:59:29 first check on the forecast: PASS (`logs/check-1758.txt`).
- 18:00:00 the maker's `latest.price` for the 18:00 slot persisted.
- 18:00:15 check on both: PASS (`logs/check-1800.txt`).
- 18:02 the page's API routes read and compared.

## Analysis notes

The forecast's wholesale remainder is the day-ahead LMP for Keene Rd
(location 43790) as ISO-NE posted it for 12-09 and 12-10, repeated by
hour of day beyond the last posted day, so 12-11 and 12-12 repeat
12-10's hours. The cleared price's wholesale part is the real-time
five-minute LMP a few seconds before the hour.

What is sema here and what is not: the verdict is a `gw.experiment.run`
instance; the evidence rows are `gw.price.forecast`, `latest.price`,
`gw.house.summary` and `residential.tou.tariff` instances as the pod's
journal and API served them. The per-hour reconciliation
`check_delivery.py` prints is not sema; the word that retires it is a
`tariff.delivery.check`, named in the script.

## Folder contents & experimental method

The journal rows came from the pod's own journal database, new with
this pod start and dropped with it (`d` means delete), so they are not
re-pullable from any immutable store: `evidence/messages.json` is the
record. The API responses were GENERATED by this run's reads of the
pod's API. The run touched no deployed service; the dev-sim pod was
stopped and restarted on the laptop.

- `evidence/messages.json`: every `gw.price.forecast` and
  `latest.price` message in the pod's journal at 18:00:15 ET, with
  payloads, written by `pull.sh`.
- `evidence/api-summaries.json`: the pod API's house summaries, the
  four sim houses with `layout.lite` 015 and the Versant tariff.
- `evidence/api-tou-tariff-current.json`: the fleet fallback tariff
  route's response, equal to the registry sample.
- `evidence/api-elm1-price-forecast.json`: elm1's forecast in force at
  23:00Z, the journaled document.
- `evidence/api-keene-latest-prices.json`: the market's latest prices
  for 22:00Z to 23:00Z the next day, the 18:00 ET clearing.
- `logs/pod-restart.log`, `logs/check-1758.txt`, `logs/check-1800.txt`:
  the pod restart and the two check runs.
- `instances/d1.isone.me.versant.keene-one.tariff-gw.experiment.run-001.json`:
  the run, from `emit_instances.py`.
- `pull.sh`: the journal pull. `check_delivery.py`: the reconciliation,
  run in the price service's environment.

Regenerate from a running pod (this folder):

    ./pull.sh
    uv run --project ../../gridworks-price-forecast python check_delivery.py
    uv run python emit_instances.py

The display view is the check's own output, one row per forecast hour
and one per cleared price:

    uv run --project ../../gridworks-price-forecast python check_delivery.py | tee logs/check-<HHMM>.txt

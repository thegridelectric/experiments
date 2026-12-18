# Experiments logbook

Chronological index of GridWorks real-condition experiments — one line
per run, newest first. The CANONICAL record of each experiment (why,
setup, findings, data manifest, code-under-test commit) is the README in
its `<date>-<slug>/` folder; this file only orders and points.

Genres share the one namespace, marked in the slug tail: unmarked =
designed experiment (Why / Setup / Found / data manifest);
`-analysis` = observational study; `-postmortem` = incident
investigation (impact, timeline, contributing causes, action items —
leading with what went well). Queued experiments live in
`future/<slug>/` and sit at the top here as **queued** until their
first run dates them.

- **2026-12-18 · [maple-room-thermistor-noise](2026-12-18-maple-room-thermistor-noise/)** — maple's living-room thermistor flaps 1 °C on a still room; journal evidence points at mains pickup on the zone-1 run (zone 2 on the same board is quiet); experiments to separate the causes.
- **2026-12-17 · [alerter-glitch-witness](2026-12-17-alerter-glitch-witness/)**
  — PASS: against the dev broker and Opsgenie, a Critical glitch pages
  once under its own alias, a Warning and a repeat inside the dedupe
  window page nothing, a hand close stands through two listings and a
  tap restart, and the same summary pages again only after the window.
  No `gw.alert` row for a glitch. The bar before the alerts box takes
  `f652091` (OPS-791).
- **2026-12-11 · [maple-ecodan-shutdown-signature](2026-12-11-maple-ecodan-shutdown-signature/)**
  — every off-command at maple over the season, 962, binned by
  compressor run so far: a steady run stops within 6 s of the off; a
  run under six minutes old finishes a six-minute minimum, four cases
  11 to 19 minutes; a withdrawn call never starts the unit; eight
  run-ons opened at 06:58 or 15:58, the scada's own pre-peak call
  (OPS-785).
- **2026-12-13 · report-burst-drain-statement-count** (folder not kept;
  this line is the record) — the keeper's 305-reading `executemany` with
  `on_conflict_do_nothing` replayed against the local Postgres with
  `log_statement=all`, rolled back: the server saw 305 single-row
  statements; with `.values(dicts)` and the same conflict clause, one.
  A plain insert without the clause also batched to one. Table and the
  variants in the design (OPS-616).
- **2026-12-12 · journal-completeness-archive-leg** (folder not kept; this
  line is the record) — the systems monitor's archive sink against the real eventstore and
  journal, read-only, over the 12-07 hole: 145 reports in two hours, the
  archive whole in both windows, the journal missing exactly the 15:45
  to 16:00 UTC reports, told apart by the sink on each record; the
  eventstore key names the ear's clock, so a mismatch drills down by
  body; a scada's resend counts once (OPS-772).
- **2026-12-11 · [maple-ecodan-cop-analysis](2026-12-11-maple-ecodan-cop-analysis/)** —
  maple's Ecodan holds its leaving water at its own 60 °C target while
  the scada waits for a 145 °F return it cannot reach: 25.6 h at COP 0.15
  since 11-24. The season's COP against EWT collapses above 130 °F at
  every outdoor temperature; MaxEwtF goes to 130 (OPS-779).
- **2026-12-11 · [journal-completeness](2026-12-11-journal-completeness-edd/)**
  — the systems monitor's detector on a dev tap fed by the shovel, with
  the journalkeeper stopped for three minutes under three emitted scadas:
  six windows, 180 heard, 123 delivered equal to the journal's rows, the
  stop's two windows missing with every message named, 52 records out on
  `sysmonmic_tx` and heard on the tap; a stop's miss is final because the
  keeper's queue is auto-delete; PASS.
- **2026-12-09 · [tou-tariff-price-service](2026-12-09-tou-tariff-price-service/)**
  — the price service and the MarketMaker read the tariff word: on the
  dev-sim pod every forecast hour's delivery and the 18:00 clearing's
  Delivery component are the word's for the hour, the maker names the
  tariff by the instance's Alias, no negative hour, and the four houses'
  summaries serve the same tariff text the page reads; PASS.
- **2026-12-07 · [tou-tariff-dashboard](2026-12-07-tou-tariff-dashboard/)**
  — the dashboard reads the tariff word: no band and no negative hour on
  Thanksgiving, 07-12 and 16-20 on the weekdays; axis title open; the
  dev-sim pod serves four houses as `layout.lite` 015.
- **2026-11-20 · [spruce-gw108-revc-bench](2026-11-20-spruce-gw108-revc-bench/)** — first bench of the Gw108 Rev C on spruce, four windows, PASS each (OPS-701): every input, ADC and DAC at its stated pin, bus and address; three of four zones follow their thermostats and bring dist flow (upstairs thermostat suspected); the FCM end of the DB25 was on the Rev B pinout and nothing fed AUX 24 VAC, fixed on the bench, then Pump 2, Valve 1, Pump 3 and the heat pump dry contact each drive their load; the secondary pump reaches full speed near 8.5 V; CT1 reads the store pump; spruce rolled to `jm/gw108-revc` and every relay works under the scada and hp-boss. Open: store flow with the iso valve open and the charge valve closed.
- **2026-11-18 · [spruce-plant-seam-roll](2026-11-18-spruce-plant-seam-roll/)** — spruce rolled to `jm/plant-seam` (PR 630, device actors reach their hardware through a plant) for 45 minutes: clean boot, the fleet's one GPIO relay actuated twice under the pico cycler with the picos rebooting each time, every channel reporting, no device-path glitch. PR 630 merged as 2b2028f0 and the six houses, secondaries and LTNs rolled to it 19:58 to 20:04 ET with no traceback. Found on the way: the `code-update` posts quieted (#632), the relay pin's in-use warning dropped at setup.
- **2026-11-13 · [sieg-valve-calibration/beech](procedures/sieg-valve-calibration/runs/2026-11-13-beech/)** — first run of the Siegenthaler valve calibration procedure: three full traverses and two timed stops at beech through admin, pump only. Keep onset 13 s, keep complete 54 s, keep stop 75 s, meter lag 3.5 s, against maple's 26 / 56 / 94 s. The first attempt ran with the pump off (failsafe relay on the heat pump side); the driver now switches it.
- **2026-11-11 · [beech-sim-compose](archive/2026-11-11-beech-sim-compose/)** — a simulated Beech as one `docker compose` stack (OPS-40): a whole scada, `ta-plant` on `BeechPlant.fmu`, the dev rabbit and a mosquitto in one network namespace, nothing published to the host, 13 and a half hours across an on-peak evening and an off-peak night. PASS: the plant heard all 15 relays, all 50 plant-fed channels are in the scada's reports and all moved; local control held the heat pump off on peak, called it off peak, filled the buffer to 51.7 °C and charged the store in five periods. Two scada findings left as found: the Siegenthaler loop goes blind with the heat pump running, counting 120 s from an off hours earlier (the reason is in its log), and its valve-state `fsm.atomic.report`s fail the snapshot's Axiom 2.
- **2026-11-10 · [plant-loop](2026-11-10-plant-loop/)** — a whole scada fed by the plant (OPS-40): the no-sieg House0 fixture in a scratch home, `ta-plant` on the dev broker, ten minutes, `SimSensorActor` posting only what the plant link hands it. PASS: the scada outlived the window with no shutdown but its own stop, ten minutely reports, all 14 plant-fed channels in them and changing. The other 21 flux channels have no sensor yet (power meter, tank modules, BTU meters); no actuation is sent yet. The scada's tree was uncommitted when it ran and went in unchanged as `7a0488c3`. Re-run the same day with every device actor reading from the plant (scada tree `a75ee9a3`, uncommitted on `8f086541`): PASS, all 35 flux channels in the reports and changing, none unread, no pico missing, 55 actuations heard across the 11 relays. Run on orange, a `gw.house0.layout` with a sieg loop, 2026-11-11 (scada `a9bf33bf`): PASS, all 36 plant-fed channels changing, 63 actuations across 13 relays; found two of ten reports refused by Axiom 2 of `report.event`, a sieg-loop `fsm.atomic.report` with no event fields, also on `main` with no plant.
- **2026-11-10 · [plant-crossing](2026-11-10-plant-crossing/)** — the two sim plant words over the dev broker (OPS-40): a drifting `ta-plant` on the AMQP face, the scada's plant link and a witness on the MQTT face, the no-sieg House0 fixture. PASS: `sim.plant.flux` reaches the link with all 35 sensed channels and none extra, both repos agreeing on the set from the one layout file; `sim.plant.actuation` makes the return trip, and a relay position held before the link connected reaches the plant by restating. The existing wrapped `gw` grammar on `amq.topic` carries both, no topology change. The link alone, not a scada; plant restart not tried.
- **2026-11-05 · [flo-dev-harness](2026-11-05-flo-dev-harness/)** — the first FLO round trip on a laptop: sim scada, scada-repo LTN and `gridworks-flo` as `d1.flo` on the dev broker. Rung 1 PASS: request 13:50:56 ET, answer three seconds later, bid built from it. Three findings filed (OPS-669, OPS-670, OPS-671); the stand-up steps are `dev-stack-recipe.md` "A FLO round trip".
- **2026-11-03 · [hello-rabbit-ltn-trace](2026-11-03-hello-rabbit-ltn-trace/)** — first trace of a dev scada against the gwbase LTN on the dev broker, LTN taken away and brought back: the link activates on the LTN's ack of the scada's first ping and holds on the scada's minutely ack-required report; when the LTN leaves the scada's link falls to awaiting_peer 5 s after the unacked report, sends one ping, and its response.timeout event is persisted, not published; the LTN has no link state and says nothing on leaving. Two runs lost to laptop sleep (`caffeinate -i` does not hold it); put_layout.sh's params prompt reads its own here-string (OPS-614).
- **2026-10-28 · [realtime-units-elm-check](2026-10-28-realtime-units-elm-check/)**
  — the real-time page on `jm/realtime-units` shows elm's live snapshot
  in the units its `layout.lite` 013 declares (hp-ewt 128.6 F where
  the name-matched page gave 37.4 F), the pump table has elm's
  secondary pump, PASS. The journalkeeper ran ten minutes against prod
  from a shell that had sourced `experiments/.env`; no rows harmed,
  recipe note added.
- **2026-11-01 · [oaks-first-ltn](datasets/oaks-first-ltn/)** — dataset folder: how oak ran on the first field LTN, from the box log and the journal; six findings on the bid sweep, the store ceiling and the clearing rule; Found open on the sliding charge.
- **2026-10-22 · [stopgap-mm](2026-10-22-stopgap-mm/)** — the stopgap MarketMaker's `latest.price` path (OPS-615), twice: a dev rehearsal on the laptop broker (maker, MQTT witness, a dev LTN, the journal; the top-of-hour publish heard in 44 ms), then the first real hour on hw1 with the maker on its own box and cert, oak's LTN hearing it on the rjb topic 58 ms after the publish, and the journal row. PASS both; the design is Verified.
- **2026-10-22 · [spruce-roll-rehearsal](2026-10-22-spruce-roll-rehearsal/)** — first live roll of spruce to `jm/spruce-unlimbo` and back under the box service with `roll.sh`: PASS each way; the script now takes `ssh -n` and sets stored events aside at the roll, because an event one line wrote is never acked by the other line's LTN and flaps the link every five seconds (which is what the legacy "Rebooting detected" alert saw); the branch needs a branch LTN as its peer before it stays up.
- **2026-10-22 · [spruce-i2c-feedback-window](2026-10-22-spruce-i2c-feedback-window/)**
  — 11 minute spruce window of `aa3b0709`: twelve iso-valve actuations
  under admin, five expander 0x21 resets, four on the energize; each
  repaired with the relay confirmed back 1.15 s after the dispatch (the
  fifth, after a de-energize, 3.6 s on the relay's 2 s retry). PASS on
  the repair. The Criticals were unobservable: a glitch goes to the LTN
  only and the upstream link was refused all window; next window with
  `--ltn`. A first window the same morning drove nothing (the driver
  crashed on an import) and is not kept.
- **2026-10-21 · [disentangle-dev-run](2026-10-21-disentangle-dev-run/)**
  — PASS: cedar from the d1 registry and a dev PII store to
  `gw.house.summary` over the dev broker, 15/15 harness checks, gateway
  seed, not-reporting, dashboard by a person; the spruce-unlimbo scada's
  013 layout and `UnixMs` status are refused by the current snapshots.
- **2026-10-21 · [spruce-pump-on-power-window](2026-10-21-spruce-pump-on-power-window/)**
  — 11 minute spruce window of `a9acd401`: under admin the secondary
  pump followed hp-watch alone, closing 4 ms after the unit was sensed
  on and opening 5 ms after it was sensed off, the call relay moving
  nothing. PASS. The Samsung's wind-down below the off line took 4 min
  28 s with the pump running throughout.
- **2026-10-18 · spruce-upstairs-fancoil-window** —
  the owner asked for the upstairs fan coil; zone 3's thermostat has not
  called since 09-25 and nothing in our code holds it, so a six-hour
  field-support window of the unlimbo scada (`eb73e305`) was opened for
  the operator to call zone 3 from the admin panel. First boot refused:
  the scada wants the weather bundle word at 001, the facade serves 000;
  the stored record re-versioned through the twin booted it. PASS: two
  panel clicks drove the 0x20 zone 3 relay pair, 2.2 gpm of 125 F water
  reached the fan coil; round 1 inferred the fan did not run (return
  within 3 F). The Briza manual says 125 F water on a 67 F room is well
  past its heating threshold; a second window (11:20 to 12:46) with Matt
  at the unit: the fan IS on. Zone 3's thermostat set to 80 F raised no
  call: the fault is the thermostat or its wire. The hack now runs zone 3
  thermostatic at 68 F from its gw-temp and holds zone 5 off
  (`starter-scripts` `9824509`). Also found: an admin takeover froze
  local control's parked secondary loop (pump off, iso closed) under a
  running heat pump.
- **2026-10-17 · [oak-starts-heating](2026-10-17-oak-starts-heating/)**
  — three real-time dashboard screenshots of oak's first heating
  morning. Found: with the distribution pump faster than the primary
  (4.6 against 4.3 gpm), the view animates water out of the buffer
  bottom where it flows in.
- **2026-10-15 · [spruce-radiant-slab](datasets/spruce-radiant-slab/)** — dataset
  folder for the Knife's Edge slab question: what the journal holds for
  spruce and from when, two pulls (Sep 21 to 25, Oct 6 to 8), and a
  two-lump floor-and-room workbook fitted in two least-squares stages on
  Oct 7: G over C from the night free float, C from the living-room-only
  charge. Per zone, needing neither area nor thickness: living room G
  0.191 kW per °F of floor minus air and C 2.59 kWh per °F, RMS 0.42 °F
  over charge and float. The flow meter is on the hot side of a 108 °F
  mixing valve, so heat in is hot flow times the distribution drop.
- **2026-10-14 · [pico-power-cycling/reboot-storm](practices/pico-power-cycling/2026-10-14-reboot-storm/)**
  — analysis: bus reboots per house per day (journal DB, 09-01 to
  10-14) against the boxes' firmware upload history, then the
  mechanism from the journal's post times. The storm at maple, oak, fir
  and beech starts the day each house's tank picos received the
  2026-09-15 inline-net build (`cd8483c2`). Cause: the scada on `main`
  declares a tank pico missing after exactly its 60 s post period, and
  the new firmware posts from the main loop instead of the timer
  callback, so one post in five arrives ~1 s late; every reboot, old
  firmware included, fires at 60.0x s since one pico's last post.
  Folder `practices/pico-power-cycling/` now groups the pico runs (gap-analysis,
  link-census moved in).
- **2026-10-11 · [prod-broker-outage-drill](2026-10-11-prod-broker-outage-drill/)** —
  the prod broker (hw1-1) stopped on purpose, listeners down 9 min 20 s:
  PASS, the alerter's prober raised `BrokerUnreachable` on both doors
  3 min 36 s after the stop and resolved 17 s after startup, no `NoData`.
  AMQP clients were back within 30 s; the MQTT fleet waited 46–49 s
  after a broker that was already up and arrived in lockstep, which fits
  paho's default 1 s → 120 s reconnect backoff with every client in phase.
- **2026-10-09 · [nolan-local-control-windows](2026-10-09-nolan-local-control-windows/)** —
  first beta window of Nolan local control on spruce (scada `97ea5806`,
  dev broker, 15 min): the sema weather path provisions from the facade
  at first boot (bundle record, seasonal template, Live forecast) and
  Nolan boots Initializing → HpCallOff with the pump on the hp watch.
  Afternoon run 2 (spruce 25 min off-peak, beech 20 min Standby on both
  pis): the spruce call cycles on and off against the band with the pump
  following the heat pump both ways; beech holds the standby posture with
  the sieg loop at full send; verdicts under each run's Found.
- **2026-10-08 · [beech-missing-store-heat-analysis](2026-10-08-beech-missing-store-heat-analysis/)** —
  beech's store did not charge on the coldest night (2026-01-04/05):
  Local Control's buffer-full test compared the buffer with an uncapped
  forecast RSWT the heat pump could not reach and held it on the buffer
  for six hours. The rule had to be read from a guessed commit, since
  neither the running code nor the RSWT as used is in the store; OPS-7
  closes the first gap.
- **2026-10-07 · [alerter-broker-down](2026-10-07-alerter-broker-down/)** —
  FAIL: with the dev broker stopped for four minutes the prober raised
  `BrokerUnreachable` per door in 29 s and resolved both 6 s after the
  start, but the tap paged only once the broker was back (it connects
  before it reconciles) and `NoData` fired on reconnect (the detector
  loop skips every tick while the actor is not consuming, so the hold
  never ran). Two fixes with tests first, then re-run.
- **2026-10-07 · [alerter-to-opsgenie](2026-10-07-alerter-to-opsgenie/)** —
  PASS: a `gw.alert` `Firing` opens an Opsgenie alert aliased by its
  `AlertId` through the tap, the `Resolved` closes it, and a tap restart
  re-creates by reconcile (count 2, no second page). Two stale test words
  in the dev broker's durable tap queue paged and were closed by the same
  reconcile.
- **2026-10-06 · [dist-loop-experiments](datasets/dist-loop-experiments/)** —
  the whitepaper's claims against five houses' 2025–26 season from the
  journal DB. The steady-circulation emitter drop is not a constant
  20 °F: it rises with supply temperature at every house (beech 17 °F at
  130–140 °F supply, 25 °F at 160–170 °F) and maple stays under 15 °F up
  to 180 °F. Shorter heat calls return colder water at every house. At
  beech, a call from the idle upstairs zone during a steady downstairs
  call puts its loop's cold water through the return, the heat pump and
  the supply, back within five minutes of the call ending.
- **2026-09-30 · [alerter-to-alertmanager](archive/2026-09-30-alerter-to-alertmanager/)** —
  the alerter's `gw.alert` through the new tap into a local Alertmanager:
  a mocked spruce goes quiet, NoData fires and pages the receiver 35 s
  after the last report, resumes and the Resolved closes it; the alerter
  and tap restarted with the alert open re-page nothing and still
  resolve. PASS.
- **2026-09-28 · [sieg-keep-ratio-map](archive/2026-09-28-sieg-keep-ratio-map/)** —
  maple's valve mapped from 26 script-driven stops in two windows: keep
  onset 27 to 30 s, half point 38 s, keep complete 54 to 57 s from the
  send stop; a stop counted from the keep end lands 4 s further toward
  keep than its count; the store relay does not enter; the meters' lag
  in motion is about 1 s, the 4 s inferred earlier being that plus
  the keep-side offset.
- **2026-09-28 · [maple-ecodan-start-in-full-keep](archive/2026-09-28-maple-ecodan-start-in-full-keep/)** —
  four windows in a day, admin-driven; the closed starts fit the sieg
  loop at 0.8 gal of water, a 9.5 s turnover at 5 gpm, with the fitted
  volume growing with temperature (losses still to model). First window: the Ecodan called with the
  sieg loop at full keep and 69 F water at its inlet starts 3 min 52 s
  after the call and reaches 1.5 kW at 6 min, on the signature medians;
  the kept loop climbs 56 F in 4 min with 1.5 to 2.6 F of lift; the
  compressor runs 1 to 2.5 min past relay 6 opening (HpOff is the relay,
  the power is the run-down). The 07:15 report was lost to closing on the
  laptop clock.
- **2026-09-27 · [beta-field-windows](practices/beta-field-windows/)** — round five,
  maple, 11 min on `92b4e5d1`: basic-sieg 4d VERIFIED. The send-line pico
  keeps its `sieg-send` name, `sieg-send-flow` is an identity over it and
  `primary-flow` the sum; all 22 strip lines and 449 report readings hold
  primary = sieg + send within 0.01 gpm through a 110 s move to full send.
  Boot relay posture (4ci) holds; seven boot glitches, all known
  params-version / disabled-roster kinds.
- **2026-09-20 · [maple-starts-heating](archive/2026-09-20-maple-starts-heating/)** —
  field support bringing maple out of Standby into BufferOnly heating on
  scada `main`. With the sieg valve parked at full send the always-running
  primary pump cooled the buffer top 8 F in twelve minutes once the heat
  pump stopped; with SiegLoop restored the loop closes at heat pump off and
  the buffer holds. Also: SystemCold reports `Dormant` while backup keeps
  the heat pump on; a stopped hall flow reads 0.02 gpm, not 0; and a
  defrost profile from 67 spring defrosts (about two minutes under 100 W
  inside each, commanded on).
- **2026-09-19 · [spruce-pico-params](archive/2026-09-19-spruce-pico-params/)** —
  why some spruce picos reboot without posting params (OPS-552). Two power
  cycles of the pico rail with the starter API listener in the scada's
  place, winter hack left running. PASS: the boot-time params post is a
  race any pico can lose (3 of 8 posted in cycle 1, 5 of 8 in cycle 2, a
  different set each time); path, name and word are right whenever it is
  sent. The fix is firmware-side retry, or the scada noticing an unchecked
  pico.
- **2026-09-23 · [beta-field-windows](practices/beta-field-windows/)** —
  round four (`jm/spruce-unlimbo` `847d9ca9`), spruce and beech, first run
  on the axiom-table window pairs. PASS: both boot on the new layouts,
  announce `layout.lite` + `ta.deed`, snapshot every 30 s with all state
  machines, close on the bound and restore the plant services. Found: the
  four beech tank picos post `tank.module.params` 110 against a scada that
  accepts only 200 (one problem event per pico per minute); the store
  pipe channels (both houses) and beech's buffer pipe and well never read
  a value; beech's two Hubitat zone channels never populate; the
  UnknownChannels logger reports beech's declared-disabled channels.
- **2026-09-19 · [beta-field-windows](practices/beta-field-windows/)** —
  round three (`jm/spruce-unlimbo` `dfc35644`), beech and spruce, `--debug`.
  PASS on both new commits: the startup announcement sends `layout.lite`
  then the `ta.deed` (spruce) or a `no-ta-deed` Warning glitch (beech), once
  per run; four spruce picos send `pico-identity-matches` at DEBUG and the
  glitch reaches the broker. Found: a whitewire house derives no heat calls
  (the power meter never feeds the derived generator), a zone calling at
  boot is invisible until the 300 s GPIO capture boundary, five spruce
  picos reboot without posting params.
- **2026-09-18 · [beta-field-windows](practices/beta-field-windows/)** —
  the closing rung of correct-house0: the unlimbo scada (`jm/spruce-unlimbo`
  `cd34f5ef`) in a bounded window on spruce (Nolan layout) and beech (House0,
  ops Standby) against the tlayouts-generated pairs, read through the log and
  through the boxes' own reports. Both pairs boot with zero tracebacks and
  select the right control. Spruce closed early: the Nolan TOU-cooling logic
  took zones 1, 2 and 4 off their thermostats and shut the heat pump down
  while ServiceMode was Heating, so the winter hack stays spruce's plant
  controller. The silent spruce pico is floor1's, and one dead pico makes the
  cycler power-cycle the whole bank every 65 s. Beech Standby drove to a known
  off state at boot and the Krida port word agrees with the log; its picos
  never reported. Open: a full-send sieg move that ends in SteadyBlend.
- **2026-09-16 · [gwalert-no-data-page](archive/2026-09-16-gwalert-no-data-page/)** —
  the deployed spruce scada stopped for 15 min on the live fleet: gwalert
  pages Opsgenie 14.7 min after the stop, alert `2026-09-16-spruce-no_data`
  created and answered from the phone; fresh data seen 5 min after the
  restart. PASS. Motivated by 2026-09-15, when the evening spruce outage
  folded into the morning's open, acknowledged alert and paged nobody.
- **2026-09-15 · [alerter-no-data](archive/2026-09-15-alerter-no-data/)** — the
  broker alerter's NoData rule on the dev broker: a mocked house talks,
  goes quiet, resumes; the alerter is restarted with the alert open. Not
  yet run against `gw.alert`; the runbook and PASS bar are in the folder.

- **2026-09-12 · [beech-dist-010v-sweep](archive/2026-09-12-beech-dist-010v-sweep/)**
  — the house0-zero-ten-outputs witness. Beech 2026-09-13 (`jm/spruce-unlimbo`
  `e6d5b39b`, short plan): the GP8403 arm works on the deployed plant, all
  ten levels echoed and the dist pump's power followed the level (4 W at
  2 V, 14 W at 5 V, 39 W at 8 V, up and down), call released, deployed
  scada back unchanged. Two findings: 10 V is written as 0 V (the code
  rounds to 4096 and the 12-bit mask zeroes it; the old multiplexer
  topped at 4095; fix = clamp + a level-100 test), and `dist-flow` never
  arrived (the pico-cycler bounced vdc every 65 s for the fixture's sim
  tank picos, so the dist-btu pico never posted). Run 2 the same day on
  `6bfa2bf9` (the clamp): 10 V held, pump power 48 W. Dev rung 09-12 and
  the two 10-minute sim soaks 09-13 in the README.
- **2026-09-10 · [beech-krida-witness](archive/2026-09-10-beech-krida-witness/)**
  — krida-retirement rung 3 on real hardware: a 5-minute window scada (`jm/spruce-unlimbo` `1a7a41d1`, derived beech layout, dev broker only) on beech, admin takes zone1-down on the second Krida and makes a heat call, dist flow + pump power watched. Dev rung on the sim House0 fixture PASS (first admin exercise on a House0 tree); beech 2026-09-11 PASS nine of nine: relays 17+18 acked, read back and seen in the port word, dist pump ran under the call (flow 0 → 200) and stopped on release, deployed scada back unchanged. Pump power not witnessed (eGauge driver fault).
- **2026-09-10 · [pico-state-reported](archive/2026-09-10-pico-state-reported/)**
  — journalkeeper `3a8bc57` against the actual-spruce sim scada on the dev broker with an LTN peer: `<node>-pico-state` channels created from `layout.lite` 012, Alive → Flatlined readable in order, PASS; no cycler state channel exists to order against; the unlimbo line's `layout.lite` 013 is staging and outside the journal seed.
- **2026-09-08 to 09-09 · [five-v-boss-hold](archive/2026-09-08-five-v-boss-hold/)**
  — the 5 V hold through admin: dev-broker rung (three scada fixes) then `gwa watch spruce` on the real gw108, PASS both; three layout picos never posted; RebootPicos missing from the row.
- **2026-09-08 · [gw108-relay-stress / honeysuckle](archive/2026-08-23-gw108-relay-stress/2026-09-08-honeysuckle/)**
  — the 0x21 reset needs the house, not the board: the same B/F/A
  triplet on the bench gw108 with nothing on the relay contacts gave
  0/100, 0/30, 0/30 (spruce boards: 35/100 and 17/100 on B). Relay
  stress runs now live in one folder, harness at the top, a dated
  subfolder per run.
- **2026-09-08 · [gw108-relay-stress / spruce-board2](archive/2026-08-23-gw108-relay-stress/2026-09-08-spruce-board2/)**
  — the 0x21 reset on iso-relay switching follows the house, not the
  gw108: on the replaced board B2 reset 17/100 with no other coil on
  (08-23: 35/100, edge flipped energize → de-energize), 0/60 with two or
  more other coils on (F2, A2). Two-coil rule stands; the electrical
  question moves to the iso actuator / relay supply.
- **2026-09-08 · [spruce-admin-panel](archive/2026-09-08-spruce-admin-panel/)**
  — PASS: the real admin TUI drives the real spruce gw108 through the
  krida-retirement rung-1 command interfaces: three vdc power cycles
  (picos back in 7–9 s), secondary pump and iso valve each witnessed
  against secondary-flow, DAC speed against flow; one 0x21 expander
  reset survived; tank params POST rejected pending gridworks-pico #15;
  hp-boss does not handle its relay's ack (Open on the design).
- **2026-09-07 · [admin-reboots-picos](archive/2026-09-07-admin-reboots-picos/)**
  — PASS on the journal side: the real admin client, over dev rabbit,
  asks a local sim Nolan scada's pico-cycler to reboot the picos; the
  persisted reports carry the flatline rows before the self-provoked
  cycle, the Alive rows after, and the commanded cycle's full report
  under the dispatch's id. Found and fixed two scada defects (a sim GPIO
  relay never answered its boss; the cycler's 60 s reboot wait confirmed
  a later cycle) and one gap (admin gets no acknowledgement of the
  command, only snapshots). Run 4 on the fixes (`b095261c`): all three
  cycles confirm 20 s after their close, on the sim reboot.
- **2026-09-07 · [hp-boss-admin-drive](archive/2026-09-07-hp-boss-admin-drive/)**
  — PASS: the real admin client, over dev rabbit, turns the heat pump off
  and on through hp-boss on a local Nolan/SimGw108 scada; first run found
  hp-boss gated on a Krida-only ActuatorsReady.
- **2026-09-06 · [spruce-pump-speed-sweep](archive/2026-09-06-spruce-pump-speed-sweep/)**
  — phase two of the DAC rung on the real spruce secondary pump
  (Grundfos UPMS 20-78 F): iso valve open, pump on, sweep the 0-10V
  output linearly and in jumps, flow versus volts as the speed curve.
  Ran 2026-09-06, four runs: the curve is linear 3.5-8.5 V at 1.45
  gpm/V, maximum from 9 V, no path dependence in the band; the stop
  behaviour below 2.5 V is path dependent (runs at 0.7 V from below,
  stays stopped down to 0.7 V from above); run 2 lost flow to a
  flatlined pico under a dormant cycler, fixed by the scada hack
  `829038b2` and re-run as 2b.
  Driver built and rehearsed on the sim Nolan scada (34 levels echoed,
  four relays under admin). Found and fixed on the way: the spruce
  artifact could not boot (tlayouts hand-built the affine calibration
  at a version sema squashed on 08-13, outside the layout closure so no
  conformance check saw it); the word is now seeded into the tlayouts
  snapshot and rides the scada closure copy. Run pending.
- **2026-09-05 · [fis-gate-battery](archive/2026-09-05-fis-gate-battery/)** — the FIS
  connect gate run against a real 4.1.8 broker + rmqbot's gate overlay on the
  dev universe (`d1__1`), stand-up-fis step 8. Green on the fifth run: 26/26
  verdicts, 100-connect storm max 0.63 s. The first run found the blocking
  defect (the supersession kill trusted the broker's stats-backed management
  listing, so a young predecessor survived beside its successor); the fix
  is close-by-username plus a confirm on the tracking-backed by-username
  view, after `rabbitmqctl list_connections` deadlocked with the gate and
  `rabbitmqctl eval` cost an Erlang VM per confirm. One KNOWN-GAP (vhost
  path cannot see the claimed run once a lease exists) and one KNOWN-LIMIT
  (the kill is broker-wide for the identity) stay logged. 2026-09-08:
  revocation group added, 38/38 on the dev rig — a same-CN cert pair
  supersedes in turn (the replaced-pi flaw), then the CRL refuses the old
  serial at the handshake on 5671 and 8883 with no restart; found that
  `advanced.config` replaces `rabbitmq.conf`'s `ssl_options` outright, so
  the whole TLS block lives there.
- **queued · [pico-rejoin](future/pico-rejoin/)** — trace
  `wlan.status()` timing across power cycles. Why the spruce
  secondary pico's stereotyped 13–14 min post-shake silence — deployed
  firmware has no retry (one connect, wait forever), so the schedule
  lives in the driver/DHCP/router stack; baseline at home, then the
  sick pico onsite.
- **2026-09-07 → 09-10 · [gw108-ct-testing](archive/2026-09-07-gw108-ct-testing/)** —
  a gw108 CT input with nothing on it reads 94 % of the CT on a
  neighbouring input (spruce run 3, P0 against P3). Cause, from the
  RevB schematic: the four inputs' return node `1V65` is held by two
  100 kΩ resistors and no capacitor, so it wobbles at 60 Hz by half the
  CT's voltage and any shunted input reads the wobble. Fix: 10 µF from
  `1V65` to ground (Joe's CircuitLab agrees), checked on the bench
  before spruce. The README walks the circuit; the CTs only need to say
  on or off. `speed-ladder/`: the same CT across six pump drive levels,
  fold locked at every one, rms up 27-fold from minimum to maximum.
- **2026-09-05 · [dac-output-bench](archive/2026-09-05-dac-output-bench/)** —
  FAIL (2 of 3 claims not reached), two findings: `verify_eeprom`
  reprograms every boot on bytes that match the layout, and an admin
  dispatch the scada forwards never reaches `ZeroTenOutputer`
  (`_send_to` drops unrouted nodes silently). Isolation held; reproducer
  in place.
- **2026-08-27 · [ops-457-replay](archive/2026-08-27-ops-457-replay/)** — PASS: a real
  `gnr-ear` (local retry cache, dead S3 endpoint) witnessed a regenesis
  onto a scratch `hw1` registry; wiped and rebuilt with `gnr rebuild
  --capture-dir` from that capture alone — 25 applied, 27/27 forest
  checkpoints (change broadcasts + snapshots), validate-clean, equal to
  the old box's dump. Prod leg the same evening: a scratch registry
  rebuilt from B2 alone (`--seedstore --from 20260827`) equals Helsinki,
  25/25 new-epoch checkpoints (the 2 pre-epoch snapshots mismatch by
  construction).
- **2026-08-27 · [ops-457-regenesis](archive/2026-08-27-ops-457-regenesis/)** — PASS:
  registry regenesis from the B2 seed store's latest forest snapshots
  through `gnr create` (25/25 nodes, same GNodeIds, `create.cmd/001`, no
  position points), rehearsed on a scratch `hw1` registry and equal to
  the old box's dump field-for-field; idempotent on re-run. Then run for
  real against the Helsinki box at 20:32 UTC: 25/25, witnessed in B2 as
  the registry's second epoch (OPS-507).
- **2026-08-23 · [gw108-relay-stress / spruce](archive/2026-08-23-gw108-relay-stress/2026-08-23-spruce/)**
  — does relay switching on the gw108 0x21 expander provoke its POR reset,
  and does command spacing mitigate it? Runs A–F (charge valve off
  throughout, 1 s toggles, hack stopped): ENERGIZING the iso-valve relay
  with no other 0x21 coil energized resets the chip 33 times in 50 (B: 35
  resets / 100 toggles, 33 of them at iso→1); with one other coil on,
  2/30 (E); with two or more on, 0/90 (F, A); the secondary-pump relay
  toggling never resets it (C, D: 0/60). So the iso relay's energize is
  the transient and the chip survives it only with ≥ 2 other coils
  energized — which is exactly the hack's start sequence (clear all, iso
  first, alone) and why it resets at every start. Spacing is irrelevant;
  hardware evidence for Joe; software rule: never energize the iso relay
  with < 2 other 0x21 coils on. Cooling kept alive except ~1–2.5 min in
  the all-off runs.
- **2026-08-23 · [spruce-store-charge-valve](archive/2026-08-23-spruce-store-charge-valve/)**
  — which drive state OPENS the charge valve, and does the iso-closed
  charge circuit flow? NEITHER: legs D (de-energized) and E (energized),
  iso closed + pump on, both dead-head — flow 0, secondary temps /
  store-hot-pipe / tank1 all flat; guard ended each leg ~2.5 min. The
  polarity hypothesis is dead; the break is physical (wiring landed 08-20,
  actuator, or the store-branch return / check valve) — on-site checklist
  on GRI-11. Witnesses chosen independent of meter placement
  (secondary-lwt/ewt + store-hot-pipe). Originally run 2026-08-16 with the
  relay not wired to the valve — void; folder re-dated to the first real
  run, prior artifacts in git history.
- **2026-08-15 · [living-room-thermostat-deadband](archive/2026-08-15-living-room-thermostat-deadband/)**
  — analysis: a week of the living-room air temp (zone2-living-rm-gw-temp)
  vs the zone-5 fan-coil call, via Thomas's falling-edge method. Deadband is
  too tight to resolve at the room sensor — per-cycle swing ~0.09F, the stat
  short-cycled ~every 32 min holding ~71.5F (tighter than Thomas's 2F
  assumption; ~1.5F warmer than our replacement's 70F target). It STOPPED
  2026-08-11 19:18 ET (a long final call, then dead ~92 h); the room reached
  76F, +4.4F past its call point, with no call — the failure George reported.
- **2026-08-15 · [spruce-fancoil-dist-test](archive/2026-08-15-spruce-fancoil-dist-test/)**
  — incident probe: George's living-room (zone 5) fan-coil thermostat
  "wasn't working". Forced the zone-5 call at the scada relay (hack stopped,
  zone 3 held off, deployed scada left publishing). dist-flow jumped
  0.06 → 1.56 GPM within ~26 s and held — downstream (relay → Caleffi →
  valve → fan-coil) WORKS, so the fault is the wall thermostat / whitewire
  (matches the zone-5 opto reading idle). Open: dist-pump-pwr stayed ~0 W
  while flow rose — flow likely primary-loop-driven, or the pump is below
  the 5 W async threshold. Zones restored to thermostat, hack restarted.
- **2026-08-15 · [sim-boot-from-word](archive/2026-08-15-sim-boot-from-word/)**
  — PASS: a real ScadaApp booted on gw-dev-rabbit through the new
  word-native `HydronicLayout.from_word` (nolan pair), with `simulate_sensors`
  swapping 3 pico sensors → SimSensorActor + `sim.sensor.component.gt`
  (simulated by construction, decoding through the layout word's newly-widened
  Component union). 60 nodes, 59 channels, 35 non-null; NolanLocalControl
  resolved, sim sensors self-generated, relays no-op'd. Verifies from_word +
  the sema sim-in-union change end to end on a real broker (the owed EDD boot).
- **2026-08-15 · [gwsproto-sema-layover](archive/2026-08-15-gwsproto-sema-layover/)**
  — PASS: a fieldless, config-less `GwsprotoSemaType` base gives all 145
  gwsproto words `type_name_value()` with the discriminated union
  byte-identical and the suite green (193/1). Also pins WHY the sema
  runtime can't be adopted as-is: gwproto discovery keys on a field
  literally named `TypeName`, so sema's snake `type_name` + alias is
  invisible to it while still passing `sema validate`.
- **2026-08-12 · [dac-bus-bench](archive/2026-08-12-dac-bus-bench/)** — the DAC
  leg's bench rung on honeysuckle (scada `e551c2e1`): mux select +
  Multi-Write + bare EEPROM read all through the I2cBus single owner on
  the real TCA9548A/MCP4728, zero write failures. Boot #1 converged the
  bench EEPROM to the layout PowerOn values but needed 3 heartbeat
  passes — the chip's ~50 ms EEPROM write cycle returns stale reads, so
  the immediate re-verify failed; boot #2 verified clean first-pass
  (Multi-Write provably EEPROM-free). PASS with finding; settle fix +
  sim busy model landed same day.
- **2026-08-12 · [spruce-witness-window](archive/2026-08-12-spruce-witness-window/)**
  — first witnessed scada actuation on spruce (NolanLocalControl scripted
  witness, on-peak windows). #1 FAIL: a third ConfigList-walker bug spun
  the event loop (420k log lines, no snapshots, witness never ran); one
  generic shutdown event leaked to prod/S3 via a silently-discarded
  paths override — found, archived, deleted; no staging words escaped.
  #2 PASS after fixes: 6 pin-confirmed actuations, 0 glitches;
  dist response through the Caleffi box ≤29 s (off ~5 s);
  secondary-flow 7.46 GPM in seconds at the 65% EEPROM default
  (off ~4 s). Warm takeover witnessed ×2; holds never moved.
- **2026-08-11 · [gwwf-scheduler-witness](archive/2026-08-11-gwwf-scheduler-witness/)**
  — OPS-436 build step 3 witness: the record-driven scheduler ran a
  full scenario on gw-dev-rabbit at second-scale record schedules (no
  time mocking) — observation slots, a silent slot, an interpolated
  replay, per-channel forecasts on a non-uniform slice grid, and a
  fidelity-downgrade glitch, all decoded via the snapshot. PASS.
- **2026-08-11 · [nws-updatetime-probe](archive/2026-08-11-nws-updatetime-probe/)**
  — RUNNING: 5-min poll of the CAR/60,114 hourly product's stamps for
  a day or two, quantifying `updateTime` freshness at :30 (the gwwf
  forecast broadcast phase, OPS-436). First poll already showed
  `updateTime` ~7 h behind a fresh-looking `generatedAt`.
- **2026-08-11 · [gwwf-obs-roundtrip](archive/2026-08-11-gwwf-obs-roundtrip/)**
  — OPS-436 build step 1 witness: gwwf's publish path broadcast one
  `gw.weather.observation` on gw-dev-rabbit with radio channel =
  location alias; a slug-only tap received it and decoded byte-equal
  through the vendored staging snapshot. PASS. Pinned: the
  radio-channel tail keeps its dots (per-segment wildcards work).
  Bonus: boot validation rejects pre-0.5.x all-zeros dev GNodeIds.
- **2026-08-10 · [hp-snafu-and-pico-blackout-postmortem](archive/2026-08-10-hp-snafu-and-pico-blackout-postmortem/)**
  — all six layout picos flatlined ~17:04 ET and stayed zombie; root
  cause pinned to the GridWorks SSID's 2.4 GHz radio going off the air
  (the pi's own wlan0 lost the same network at 17:04:29; router still
  wired-reachable and beaconing 5 GHz; every wired channel healthy).
  5 VDC bus exonerated for this incident, its shared-rail coupling to
  the board's sick corner documented from the RevC schematic. Second
  thread OPEN: the Samsung ignored a readback-verified 20:00 cool call
  — ODU rose to normal standby on its own schedule 19:58–21:30, no
  pump, no compressor, the 07-29 soft-off shape. Recovery pending: a
  router power-cycle (owner call or site visit).
- **2026-08-10 · [ads-declared-rate](archive/2026-08-10-ads-declared-rate/)**
  — the unlimbo scada's reader→bus path at the LAYOUT-DECLARED ADS
  rate. Bench rung (08-10), both pairings PASS: gated reads 137 ms at
  8 SPS vs 75 ms at 16 SPS with the readback gate green throughout
  (the declared rate demonstrably reaches silicon), bus-path overhead
  ~12–13 ms — the 16 SPS @ 2 Hz fallback exactly at the sweep axiom's
  proposed 0.6 bound. Spruce window (08-11), PASS: real thermistors on
  the box, zero i2c errors, zero readback mismatches, all four zones
  publishing real temperatures, noise floors in the 8 SPS band
  (garage modestly above). The pre-promote gate for the hardware
  words is met. Window catches: unlimbo LocalControl's ScadaBlind
  path crashes on the Nolan layout (hard-coded House0
  store-pump-failsafe node), and the experiment env shared the
  deployed scada's event persister (archived + cleaned; future
  windows use their own paths name).
- **2026-08-06 · [ads-noise](archive/2026-08-06-ads-noise/)** — re-run,
  two windows. Run 1 invalidated: the gwspaceheat-restart watchdog
  fired 35 s into the window and restarted the scada under the
  harness — the two-masters-on-one-ADS signature (mux-swapped
  readbacks, paired ±100–150 mV cross-channel spikes, reads stretched
  4× by contention) is kept as a reference. Run 2 (watchdog stopped,
  pi-side failsafe): 0 errors, no spikes — **board healthy**; elevated
  sd vs 07-30 is real air movement (EMA output sd ≈ raw sd), zone3
  reads its fan-coil neighbor (heat-call archive corroborates: the
  window fell in the zone3 off-phase and its mean rose 0.25 °C — the
  post-call recovery ramp). Verdict revised: **8 SPS at 1 Hz is the
  choice** — ~40 % quieter electrically AND catches real drift;
  gated-read cost 16 ms ⇒ ~16 Hz 4-ch ceiling at 128 SPS. Archive canary
  (zone*-gw-microvolts): first spikes 07-26, three days pre-incident —
  canary datasets picked: 07-22 clean · 07-26 evening · run 2. Harness
  de-hacked: board facts from the box's layout (5k6 per the Gw108
  schematic, not the hardcoded 5.65), provenance in results. Folder
  carries the 07-30 first run's record too.
- **2026-08-05 · [registry-projection-rig](archive/2026-08-05-registry-projection-rig/)**
  — OPS-443's dev-universe experiment, all four legs PASS: gjk bootstrap
  via the read API (28/28 nodes), MarketMaker re-parent → projection
  re-alias + full ear slice capture (cmd/ack/forest, SendTimeMs →
  created_at), snapshot heals a corrupted row. Edge projection not
  wire-exercised (no seeded edge).
- **2026-08-05 · [pico-link-census](practices/pico-power-cycling/2026-08-05-link-census/)** —
  analysis, NEGATIVE result: MAC OUI cannot discriminate wired vs wifi
  picos (ethernet firmware sets no WIZnet MAC). Ground truth is each
  pico's comms_config.json; right fix is firmware self-report.
- **2026-08-03 · [pico-gap-analysis](practices/pico-power-cycling/2026-08-03-gap-analysis/)** —
  gaps + glitches + their Venn, 56 d: fir/oak/maple tied clean (router
  pick free to rest on other criteria); spruce's "flaky pico" is a
  FEEDBACK LOOP (permanent zombie → half-hourly VDC shakes → one
  slow-rejoining pico logs a dropout each shake); beech has an
  unexplained HOURLY disturbance. 08-10 semafied re-run CONFIRMED the
  loop via the floor2-removal discriminator: spruce gaps 104 → 17/day,
  secondary-BTU pico 21.4 → 3.7/day per channel, ~30 min spacing
  signature gone; residual is the pico's own slow rejoins (pico-rejoin
  thread). 08-15 wifi-herd-reduction re-run CONFIRMED the residual was
  congestion too: after removing 3 more wifi picos (fancoil/pipes1/
  floor1, 08-10 deploy), secondary-BTU gaps 14.0 → 2.25/day, mean gap
  duration ~halved, the 165-min outlier gone.
- **2026-07-30 · [spruce-no-cool-postmortem](archive/2026-07-30-spruce-no-cool-postmortem/)**
  — heat pump soft-OFF overnight + two gw108 chip failures (0x21
  expander per-start brownouts; dac3 i2c death).
- **2026-06-12 · [sim-plant-flux](archive/2026-06-12-sim-plant-flux/)** — PASS:
  SimulatedPlant emits flux async-gated (30 of 200 ticks), matching a
  reference filter.
- **2026-06-11 · [sim-time-bridge](archive/2026-06-11-sim-time-bridge/)** —
  VERIFIED (scoped): sim.timestep crosses AMQP→MQTT to scada-side
  listeners.
- **2026-06-11 · [sim-sensor](archive/2026-06-11-sim-sensor/)** — PASS: generic
  SimSensor publishes 20/20 expected channels, witnessed on a broker.
- **2026-06-11 · [stale-layout-migration](archive/2026-06-11-stale-layout-migration/)**
  — accidental sema teaching story: sema-typed migration = lookup;
  dangling names = archaeology.

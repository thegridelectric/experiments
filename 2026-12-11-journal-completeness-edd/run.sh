#!/usr/bin/env bash
# The journal-completeness EDD run (OPS-772), sped up: a second broker
# `gw-dev-tap` booted from rmqtap's committed definitions, the shovel from
# gw-dev-rabbit into it, the detector on it, three emitted scadas reporting
# every 10 s, and the dev journalkeeper stopped for three minutes in the
# middle. Needs gw-dev-rabbit and gw-data-pg up, and no journalkeeper running.
#
#     ./run.sh            (from anywhere; logs in ./logs; ~11 minutes)
set -euo pipefail
set -m

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(dirname "$(dirname "$HERE")")"
LOGS="$HERE/logs"
STATE="$HOME/.local/state/gridworks"
TAP_MGMT="http://smqPublic:smqPublic@localhost:15673/api"
mkdir -p "$LOGS"
stamp() { echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) $1" | tee -a "$LOGS/clock.txt"; }
: > "$LOGS/clock.txt"

for r in gridworks-base gridworks-shovel gridworks-systems-monitor gridworks-journalkeeper gridworks-infra; do
    echo "$r $(git -C "$ROOT/$r" branch --show-current) $(git -C "$ROOT/$r" rev-parse --short HEAD) $(git -C "$ROOT/$r" status --porcelain | wc -l | tr -d ' ') dirty"
done > "$LOGS/code-under-test.txt"

pgrep -fl run_journal_keeper && { echo "ABORT: a journalkeeper is already running"; exit 2; }
docker ps --format '{{.Names}}' | grep -qx gw-dev-rabbit || { echo "ABORT: gw-dev-rabbit is not up"; exit 2; }

# 1. The dev tap.
python3 "$HERE/make_tap_definitions.py" > "$HERE/tap/definitions.json"
docker rm -f gw-dev-tap >/dev/null 2>&1 || true
docker build -q -t gw-dev-tap:local "$HERE/tap" > "$LOGS/tap-build.txt"
docker run -d --name gw-dev-tap -p 5673:5672 -p 15673:15672 gw-dev-tap:local > /dev/null
# Wait on the server's own log line: a rabbitmqctl run before the server
# has written its Erlang cookie writes one as root, and the server then
# cannot read it and dies at boot.
for _ in $(seq 90); do
    docker logs gw-dev-tap 2>&1 | grep -q "Server startup complete" && break
    sleep 1
done
docker logs gw-dev-tap 2>&1 | grep -q "Server startup complete" || { echo "ABORT: gw-dev-tap did not start"; docker logs gw-dev-tap 2>&1 | tail -20; exit 2; }
docker exec gw-dev-tap rabbitmqctl add_user smqPublic smqPublic >/dev/null
docker exec gw-dev-tap rabbitmqctl set_user_tags smqPublic administrator >/dev/null
docker exec gw-dev-tap rabbitmqctl set_permissions -p d1__1 smqPublic '.*' '.*' '.*' >/dev/null
docker exec gw-dev-tap rabbitmqctl list_exchanges -p d1__1 > "$LOGS/tap-exchanges.txt"
# The debug queue hears the detector's records: the witness for the publish leg.
curl -sf -X POST -H 'content-type: application/json' \
    -d '{"routing_key":"rjb.#","arguments":{}}' \
    "$TAP_MGMT/bindings/d1__1/e/ear_tx/q/debug" >/dev/null
stamp "tap up"

PIDS=()
start() {  # name, dir, command...
    local name="$1" dir="$2"; shift 2
    ( cd "$ROOT/$dir" && exec "$@" ) > "$LOGS/$name.stdout" 2>&1 &
    PIDS+=("$!")
    echo "$!" > "$LOGS/$name.pid"
}
stop() { local pid; pid=$(cat "$LOGS/$1.pid"); kill -INT -- "-$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true; }
cleanup() { for p in "${PIDS[@]}"; do kill -INT -- "-$p" 2>/dev/null || true; done; }
trap cleanup EXIT

# 2. Shovel, detector, journalkeeper.
start shovel gridworks-shovel uv run --locked shovel listen
start sysmon gridworks-systems-monitor uv run --locked python -m gwsysmon
start jk gridworks-journalkeeper uv run --locked python run_journal_keeper.py
sleep 8
stamp "services up"

# 3. The stream, and the stop in the middle.
start emit gridworks-systems-monitor uv run --locked python "$HERE/emit_reports.py" --period-s 10 --count 60
stamp "emitting (60 rounds x 3 houses, 10 s)"
sleep 150
stamp "journalkeeper stopping"
stop jk
stamp "journalkeeper stopped"
sleep 180
start jk gridworks-journalkeeper uv run --locked python run_journal_keeper.py
stamp "journalkeeper restarted"
wait "$(cat "$LOGS/emit.pid")" 2>/dev/null || true
stamp "emitting done"
# Windows close 120 s + margin after the last report; the recheck for the
# miss runs every tick until the restart's rows are seen.
sleep 200
stamp "settling done"

# 4. Witnesses.
cp "$STATE/sysmon/log/d1.sysmon.log" "$LOGS/sysmon.log" 2>/dev/null || true
cp "$STATE/shovel/log/d1.shovel.log" "$LOGS/shovel.log" 2>/dev/null || true
curl -sf "$TAP_MGMT/queues/d1__1/debug" | python3 -c 'import json,sys; q=json.load(sys.stdin); print("debug queue messages:", q.get("messages"))' | tee -a "$LOGS/clock.txt"
grep -c "gw.delivery.completeness" "$LOGS/sysmon.log" | sed 's/^/records logged: /' | tee -a "$LOGS/clock.txt"

cleanup; trap - EXIT
stop jk; stop sysmon; stop shovel
docker rm -f gw-dev-tap > /dev/null
stamp "down"
echo "DONE $LOGS"

#!/usr/bin/env bash
# Pull the pod's journaled price rows into evidence/messages.json:
# every gw.price.forecast and latest.price message, with its payload,
# in persisted order. The pod's journal is the timescale container on
# host port 5434 (dev-sim/pod.yaml). Run from this folder.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
psql "postgresql://postgres:postgres@localhost:5434/tsdb" -At -c \
  "select json_agg(json_build_object('message_type_name', message_type_name, 'from_alias', from_alias, 'persisted_at', persisted_at, 'payload', payload) order by persisted_at) from gridworks.messages where message_type_name in ('gw.price.forecast','latest.price')" \
  > evidence/messages.json
echo "wrote evidence/messages.json: $(python3 -c "import json;print(len(json.load(open('evidence/messages.json'))))") rows"

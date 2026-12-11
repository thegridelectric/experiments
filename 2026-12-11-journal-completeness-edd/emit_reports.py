"""Three scadas' worth of `report.event`, published the way the broker sees
a scada's: a `gw`-wrapped body on `amq.topic` with the scada-to-LTN routing
key, which the dev broker fans into `ear_tx`. Stands in for sim scadas on a
sped-up cadence. Runs in the systems monitor's venv for gwbase and the
sample body:

    uv run --project ../gridworks-systems-monitor python emit_reports.py --period-s 10 --count 60
"""

# pyright: reportMissingImports=false
# gwbase is the systems monitor's dependency: this script runs in that venv.
import argparse
import json
import time
import uuid
from pathlib import Path

import pika
from gwbase.transport_encoding import TransportClass, WrappedRoutingEnvelope
from gwbase.wrapped import wrap_bytes

HERE = Path(__file__).resolve().parent
SAMPLE = (
    HERE.parents[1]
    / "gridworks-systems-monitor"
    / "src"
    / "gwsysmon"
    / "sema"
    / "samples"
    / "report.event.004.json"
)
BROKER = "amqp://smqPublic:smqPublic@localhost:5672/d1__1"
HOUSES = [
    "d1.isone.ct.newhaven.orange1.scada",
    "d1.isone.ct.newhaven.hazel1.scada",
    "d1.isone.me.versant.keene.cedar.scada",
]
TYPE_NAME = "report.event"


def one(src: str, created_ms: int) -> tuple[str, bytes]:
    payload = json.loads(SAMPLE.read_text())
    message_id = str(uuid.uuid4())
    payload["MessageId"] = payload["Report"]["Id"] = message_id
    payload["Src"] = payload["Report"]["FromGNodeAlias"] = src
    payload["TimeCreatedMs"] = payload["Report"]["MessageCreatedMs"] = created_ms
    key = WrappedRoutingEnvelope.from_classes(
        type_name=TYPE_NAME, from_alias=src, to_class=TransportClass.LeafTransactiveNode
    ).routing_key
    body = wrap_bytes(
        src=src,
        dst=src.removesuffix(".scada"),
        inner_type_name=TYPE_NAME,
        inner_payload_dict=payload,
        message_id=message_id,
    )
    return key, body


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--period-s", type=float, default=10.0)
    p.add_argument("--count", type=int, default=60, help="rounds; each round is one report per house")
    args = p.parse_args()
    conn = pika.BlockingConnection(pika.URLParameters(BROKER))
    ch = conn.channel()
    for n in range(args.count):
        now_ms = int(time.time() * 1000)
        for src in HOUSES:
            key, body = one(src, now_ms)
            ch.basic_publish(exchange="amq.topic", routing_key=key, body=body)
        print(f"{now_ms} round {n + 1}/{args.count}: {len(HOUSES)} reports", flush=True)
        time.sleep(args.period_s)
    conn.close()


if __name__ == "__main__":
    main()

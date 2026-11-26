#!/usr/bin/env bash
# Stop the sim pod. The journal database and the registry's database go
# with it. ./eventstore, each ./events-<house> and the bruce volume stay.
#
#     ./stop.sh
set -euxo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"

if podman pod exists beech-sim; then
    podman pod rm -f beech-sim
fi

if ! podman pod exists sim; then
    echo "sim is not running"
    exit 0
fi

podman kube down pod.yaml

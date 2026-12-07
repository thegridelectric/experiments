#!/usr/bin/env bash
# Fill the bruce volume with the transition matrix each house's FLO
# requests key on: its storage mode, the tuning's layer count and its
# store. Every folder here with an operational-params.json is a house.
# Houses that share a store and tuning share a matrix, and a matrix
# already in the volume is loaded in a second instead of built.
#
#     ./fill-bruce.sh
#
# Once per house shape or bruce tuning, before the pod starts. The FLO
# answers only plant shapes whose matrix is in the volume, and the volume
# stays across ./stop.sh. Runs flo_matrix.py in the FLO image pod.yaml
# names, pulled here. On one core the 9-layer BufferOnly matrix is
# minutes and the 27-layer AllTanks matrix is hours (461 actions at 24 to
# 70 s each); a matrix built elsewhere is copied into the volume under
# its own name. The output is each matrix as it is built or loaded.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=images.sh
source "$HERE/images.sh"
cd "$HERE"

podman pull "$FLO_IMAGE"
podman volume create --ignore "$BRUCE_VOLUME" >/dev/null
for ops in */operational-params.json; do
    house="${ops%/operational-params.json}"
    echo "== $house"
    podman run --rm --memory 8g --cpus 1 \
        -e CAN_COMPUTE_TRANSITION_MATRICES=true -e BRUCE_BASE_PATH=/bruce \
        -v "$BRUCE_VOLUME":/bruce:U -v "./$house":/house:ro,z \
        -v ./flo_matrix.py:/flo_matrix.py:ro,z \
        --entrypoint python "$FLO_IMAGE" \
        /flo_matrix.py /house
done

#!/usr/bin/env bash
# Fill the bruce volume with the transition matrices the FLO needs for
# the houses, one per seasonal storage mode. Twins have one store, so
# ./beech1 stands for the Beech pair and ./elm1 for the Elm pair. A
# matrix already in the volume is loaded, not rebuilt.
#
#     ./fill-bruce.sh
#
# Once per house shape or bruce tuning, before the pod starts. The FLO
# answers only plant shapes whose matrix is in the volume, and the volume
# stays across ./stop.sh. Runs flo_matrix.py in the FLO image pod.yaml
# names, pulled here. Takes tens of minutes on one core; the output is
# each matrix as it is built.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=images.sh
source "$HERE/images.sh"
cd "$HERE"

podman pull "$FLO_IMAGE"
podman volume create --ignore "$BRUCE_VOLUME" >/dev/null
for house in beech1 elm1; do
    podman run --rm --memory 8g --cpus 1 \
        -e CAN_COMPUTE_TRANSITION_MATRICES=true -e BRUCE_BASE_PATH=/bruce \
        -v "$BRUCE_VOLUME":/bruce:U -v "./$house":/house:ro,z \
        -v ./flo_matrix.py:/flo_matrix.py:ro,z \
        --entrypoint python "$FLO_IMAGE" \
        /flo_matrix.py /house
done

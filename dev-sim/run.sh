#!/usr/bin/env bash
# Start the sim pod from the images pod.yaml names.
#
#     ./run.sh
#
# Nothing is built here: every image is pulled from its registry at the
# tag pod.yaml states. Stop with ./stop.sh.
set -euxo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=images.sh
source "$HERE/images.sh"
cd "$HERE"

if podman pod exists sim; then
    echo "sim is already up. Stop it with ./stop.sh" >&2
    exit 1
fi

# The registry and the scada are pulled images that houses.sh also reads
# as source, at the commit sources.txt names: the tag's short sha must
# be that commit's.
for pair in "grid-node-registry gnr" "gridworks-scada scada"; do
    set -- $pair
    commit="$(awk -v repo="$1" '$1 == repo {print $2}' sources.txt)"
    tag="$(awk -v name="$2" '$1 == "image:" && $2 ~ ("/" name ":") {print $2}' pod.yaml | sort -u)"
    if [[ "$commit" != "${tag##*__}"* ]]; then
        echo "pod.yaml's $2 image $tag is not at sources.txt's $1 commit $commit" >&2
        exit 1
    fi
done
"$HERE/houses.sh" --check
for image in "${IMAGES[@]}"; do
    podman pull "$image"
done
# The podman service resolves a relative hostPath from its own working
# directory, which under `podman machine` is inside the VM, so the pod is
# played with this folder's absolute path in place of each "./".
sed "s|path: \./|path: $HERE/|" pod.yaml | podman kube play -

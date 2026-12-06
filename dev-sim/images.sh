# The images the pod runs, read from pod.yaml, the one place each tag is
# stated. Sourced by run.sh and fill-bruce.sh. HERE is the folder of the
# script that sources this.
IMAGES=()
while read -r image; do
    IMAGES+=("$image")
done < <(awk '$1 == "image:" {print $2}' "$HERE/pod.yaml" | sort -u)
FLO_IMAGE="$(awk '$1 == "image:" && $2 ~ /\/gwflo:/ {print $2}' "$HERE/pod.yaml" | sort -u)"
BRUCE_VOLUME=sim-bruce

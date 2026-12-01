#!/usr/bin/env bash
# The simulated Beech and Elm layout pairs, under the names a scada
# reads: hardware-layout.json and operational-params.json.
#
#     ./gen_layout.sh
#
# tlayouts' sim_gen.py builds each house from the real house's spec, at
# the commit sources.txt names, run in the environment of the scada at
# its commit there. Writes four folders, and each house's ta.deed from
# the terminal asset in its layout:
#
#     ./house             beech1  AllTanks    Beech - All Tanks
#     ./house-buffer      beech2  BufferOnly  Beech - Buffer Only
#     ./house-elm         elm1    AllTanks    Elm - All Tanks
#     ./house-elm-buffer  elm2    BufferOnly  Elm - Buffer Only
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
SRC="$HERE/.sources"

# The houses need the tlayouts and scada pins. The other lines in
# sources.txt are the images, and fetch-sources.sh checks those out
# for a build.
checkout_pin() {
    local repo="$1"
    local commit sibling dest
    commit="$(awk -v r="$repo" '$1 == r { print $2 }' "$HERE/sources.txt")"
    sibling="$ROOT/$repo"
    dest="$SRC/$repo"
    if [[ ! -d "$sibling/.git" ]]; then
        echo "no sibling checkout $sibling" >&2
        exit 1
    fi
    if ! git -C "$sibling" cat-file -e "$commit^{commit}" 2>/dev/null; then
        echo "$repo: the sibling checkout does not have $commit; git fetch there" >&2
        exit 1
    fi
    mkdir -p "$SRC"
    if [[ ! -d "$dest/.git" ]]; then
        git clone --quiet --no-checkout "$sibling" "$dest"
    fi
    if [[ "$(git -C "$dest" rev-parse HEAD 2>/dev/null || true)" == "$commit" ]] \
        && [[ -z "$(git -C "$dest" status --porcelain)" ]]; then
        return
    fi
    git -C "$dest" fetch --quiet "$sibling" \
        '+refs/heads/*:refs/remotes/sibling-heads/*' \
        '+refs/remotes/*:refs/remotes/sibling/*'
    git -C "$dest" checkout --quiet --detach "$commit"
    echo "$repo at ${commit:0:8}"
}

checkout_pin tlayouts
checkout_pin gridworks-scada
TREE="$SRC/tlayouts"
SCADA_REPO="$SRC/gridworks-scada"

for house in beech1 beech2 elm1 elm2; do
    (cd "$SCADA_REPO" && uv run --locked python "$TREE/sim_gen.py" "$house")
done

# A family names its pair for its layout word: Beech's is gw.house0.layout
# and Elm's is gw.house0.no.sieg.
install_house() {
    local name="$1"
    local layout="$2"
    local params="$3"
    local dest="$4"
    local display="$5"
    local mode="$6"
    local src="$TREE/output/${name}-sim"
    mkdir -p "$dest"
    cp "$src/$layout" "$dest/hardware-layout.json"
    cp "$src/$params" "$dest/operational-params.json"
    python3 - "$dest" "$display" "$mode" << 'PY'
import json
import sys
from pathlib import Path

dest = Path(sys.argv[1])
layout = json.loads((dest / "hardware-layout.json").read_text())
ta = next(g for g in layout["GNodes"] if g["GNodeClass"] == "TerminalAsset")
ta["DisplayName"] = sys.argv[2]
(dest / "hardware-layout.json").write_text(json.dumps(layout, indent=2) + "\n")
params = json.loads((dest / "operational-params.json").read_text())
params["FamilyParams"]["SeasonalStorageMode"] = sys.argv[3]
(dest / "operational-params.json").write_text(json.dumps(params, indent=2) + "\n")
deed = {
    "TaId": ta["GNodeId"],
    "TaAlias": ta["Alias"],
    "ValidationState": "ValidatedSimulatedAsset",
    "ValidatorAlias": "d1.validator.gridworks",
    "IssuedS": 1794852000,
    "TypeName": "ta.deed",
    "Version": "000",
}
(dest / "ta-deed.json").write_text(json.dumps(deed, indent=2) + "\n")
PY
}

BEECH_PAIR=(gw.house0.layout.json gw.house0.operational.params.json)
ELM_PAIR=(gw.house0.no.sieg.json gw.house0.no.sieg.operational.params.json)
install_house beech1 "${BEECH_PAIR[@]}" "$HERE/house" "Beech - All Tanks" AllTanks
install_house beech2 "${BEECH_PAIR[@]}" "$HERE/house-buffer" "Beech - Buffer Only" BufferOnly
install_house elm1 "${ELM_PAIR[@]}" "$HERE/house-elm" "Elm - All Tanks" AllTanks
install_house elm2 "${ELM_PAIR[@]}" "$HERE/house-elm-buffer" "Elm - Buffer Only" BufferOnly
for twin in house-buffer house-elm house-elm-buffer; do
    cp "$HERE/house/plant-overrides.json" "$HERE/$twin/plant-overrides.json"
done
git -C "$TREE" checkout --quiet -- output

#!/bin/sh
set -eu
root=$(CDPATH= cd -- "${1:-build}" && pwd -P)
repo=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
cd "$repo"
image=$(python3 -B -m soso.build.toolchain browser)
reader_test() {
  docker run --rm --network none --shm-size=512m --read-only --cap-drop ALL --security-opt no-new-privileges \
    --tmpfs /tmp:exec -v "$repo/tests:/source/tests:ro" -v "$repo/soso:/source/soso:ro" \
    -v "$repo/shared/print-lab:/source/shared/print-lab:ro" \
    -v "$root/site:/artifacts/site:ro" -v "$root/candidates:/artifacts/candidates:ro" \
    "$image" "$@"
}
reader_test tests/browser_catalog.py
reader_test tests/browser_readers.py /artifacts

#!/bin/sh
# Remove only named, generated outputs. Unknown and private folders are retained.
set -eu
repo=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
. "$repo/scripts/project-lock.sh"

case "${DRY_RUN:-0}" in
    1) dry=true ;;
    0) dry=false; lock_project ;;
    *) echo 'Use DRY_RUN=1 to preview cleanup.' >&2; exit 2 ;;
esac

python3 -B "$repo/soso/build/cleanup.py"

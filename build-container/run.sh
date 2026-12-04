#!/bin/sh
set -eu
if [ "$#" -lt 2 ] || [ "$#" -gt 4 ]; then
  echo 'Usage: run.sh SOURCE_DIRECTORY NEW_OUTPUT_DIRECTORY [IMAGE [PREVIOUS_CANDIDATES]]' >&2
  exit 2
fi
source=$(CDPATH= cd -- "$1" && pwd -P)
output=$2
image=${3:-soso-builder:development}
prior=${4:-}
command -v docker >/dev/null || { echo 'Docker is not available; nothing was installed.' >&2; exit 1; }
# Claim the final directory atomically; never reuse an existing path or link.
if ! mkdir -- "$output" 2>/dev/null; then
  echo 'Output must be a new directory with an existing parent; approved files will not be replaced.' >&2
  exit 2
fi
output=$(CDPATH= cd -- "$output" && pwd -P)
identity=$(sh "$(dirname "$0")/image-identity.sh" "$image")
image_id=${identity%% *}
platform_id=${identity#* }
if [ -n "${SOSO_IDENTITY_OUT:-}" ]; then printf '%s\n' "$identity" >"$SOSO_IDENTITY_OUT"; fi
set --
if [ -n "$prior" ]; then
  prior=$(CDPATH= cd -- "$prior" && pwd -P)
  set -- --mount "type=bind,src=$prior,dst=/previous-candidates,readonly" --env MANUAL_PREVIOUS_CANDIDATES=/previous-candidates
fi
archive=$(dirname -- "$(dirname -- "$output")")/.product-cache
if [ "${SOSO_REBUILD_ALL:-0}" != 1 ] && [ -d "$archive" ] && [ ! -L "$archive" ]; then
  set -- "$@" --mount "type=bind,src=$archive,dst=/edition-cache,readonly" --env MANUAL_ARCHIVE=/edition-cache
fi
# The disposable stage holds source originals and both generations of PDF assets.
work_mode=${SOSO_BUILD_WORK_DISK:-auto}
if [ "$work_mode" = auto ]; then
  # Full catalogs exceed the 4 GiB tmpfs. Reserve tmpfs for one isolated edition.
  case "${SOSO_BUILD_EVENTS:-}" in
    ""|*" "*) work_mode=1 ;;
    *) case "${SOSO_BUILD_YEAR:-}" in
       ???? ) work_mode=0 ;;
       *) work_mode=1 ;;
       esac ;;
  esac
fi
case "$work_mode" in 0|1) ;; *) echo "Expected SOSO_BUILD_WORK_DISK=auto, 0 or 1" >&2; exit 2;; esac
if [ "$work_mode" = 1 ]; then
  scratch=$(mktemp -d "$(dirname -- "$output")/.soso-work.XXXXXXXX")
  trap 'rm -rf -- "$scratch"' EXIT
  trap 'exit 130' INT
  trap 'exit 143' TERM
  set -- "$@" --mount "type=bind,src=$scratch,dst=/work"
else
  set -- "$@" --tmpfs /work:rw,nosuid,nodev,size=4g,mode=1777
fi
docker run --rm --network none --read-only \
  --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges \
  --tmpfs /tmp:rw,nosuid,nodev,size=512m \
  --mount "type=bind,src=$source,dst=/source,readonly" \
  --mount "type=bind,src=$output,dst=/output" \
  "$@" \
  --env SOSO_DOCUMENT --env SOSO_KEEP_LOGS --env SOSO_BUILD_YEAR --env SOSO_EXAM_ONLY --env SOSO_BUILD_EVENTS --env SOSO_BUILD_DIVISION \
  --env "SOSO_BUILD_JOBS=${SOSO_BUILD_JOBS:-3}" \
  --env "MANUAL_BUILDER_IMAGE=$image" --env "MANUAL_BUILDER_IMAGE_ID=$image_id" \
  --env "MANUAL_BUILDER_PLATFORM_ID=$platform_id" "$image_id"

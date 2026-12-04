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
image_details=$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")
image_id=${image_details%% *}
platform=${DOCKER_DEFAULT_PLATFORM:-${image_details#* }}
# BuildKit attestations can change the image index without changing the builder.
if ! platform_id=$(docker image inspect --platform "$platform" --format '{{.Id}}' "$image_id" 2>/dev/null); then
  # Retry a transient lookup failure before falling back for older Docker clients.
  platform_id=$(docker image inspect --platform "$platform" --format '{{.Id}}' "$image_id" 2>/dev/null) || platform_id=$image_id
fi
# Docker can return the index for a lookup by ID while resolving the tagged
# reference to its platform manifest. Keep running the original pinned image.
if [ "$platform_id" = "$image_id" ] && [ "$image" != "$image_id" ]; then
  if tagged_platform=$(docker image inspect --platform "$platform" --format '{{.Id}}' "$image" 2>/dev/null) &&
     tagged_id=$(docker image inspect --format '{{.Id}}' "$image" 2>/dev/null) &&
     [ "$tagged_id" = "$image_id" ]; then
    platform_id=$tagged_platform
  fi
fi
set --
if [ -n "$prior" ]; then
  prior=$(CDPATH= cd -- "$prior" && pwd -P)
  set -- --mount "type=bind,src=$prior,dst=/previous-candidates,readonly" --env MANUAL_PREVIOUS_CANDIDATES=/previous-candidates
fi
# The disposable stage holds source originals and both generations of PDF assets.
if [ "${SOSO_BUILD_WORK_DISK:-0}" = 1 ]; then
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
  --env SOSO_BUILD_YEAR \
  --env "SOSO_BUILD_JOBS=${SOSO_BUILD_JOBS:-3}" \
  --env "MANUAL_BUILDER_IMAGE=$image" --env "MANUAL_BUILDER_IMAGE_ID=$image_id" \
  --env "MANUAL_BUILDER_PLATFORM_ID=$platform_id" "$image_id"

#!/bin/sh
set -eu
image=$1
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
printf '%s %s\n' "$image_id" "$platform_id"

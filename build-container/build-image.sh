#!/bin/sh
set -eu
usage() { echo 'Usage: build-image.sh [development|locked]' >&2; exit 2; }
[ "$#" -le 1 ] || usage
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
mode=${1:-development}
base=${BASE_IMAGE:-python:3.12-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016}
snapshot=${DEBIAN_SNAPSHOT:-}
tag=${IMAGE_TAG:-soso-builder:development}
case "$mode" in
  development) ;;
  locked)
    [ -n "${BASE_IMAGE:-}" ] || { echo 'Locked builds require BASE_IMAGE with an exact sha256 digest.' >&2; exit 2; }
    printf '%s\n' "$base" | grep -Eq '@sha256:[0-9a-f]{64}$' ||
      { echo 'Locked builds require BASE_IMAGE with an exact sha256 digest.' >&2; exit 2; }
    printf '%s\n' "$snapshot" | grep -Eq '^[0-9]{8}T[0-9]{6}Z$' || { echo 'Locked builds require DEBIAN_SNAPSHOT=YYYYMMDDTHHMMSSZ.' >&2; exit 2; }
    ;;
  *) usage ;;
esac
command -v docker >/dev/null || { echo 'Docker is not available; nothing was installed.' >&2; exit 1; }
docker build --build-arg "BASE_IMAGE=$base" --build-arg "DEBIAN_SNAPSHOT=$snapshot" --tag "$tag" "$here"
printf '\nBuilt image identity (record this with the release):\n'
docker image inspect --format '{{.Id}}' "$tag"

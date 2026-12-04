#!/bin/sh
# Build the PDFs and readers, then export the Pages artifact.
set -eu
repo=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
. "$repo/scripts/project-lock.sh"
lock_project
output=${BUILD_DIR:-"$repo/build"}
# A trailing slash must not bypass the symlink check.
while [ "$output" != / ] && [ "${output%/}" != "$output" ]; do output=${output%/}; done
image=${IMAGE_TAG:-soso-builder:development}
fail() { printf '%s\n' "$*" >&2; exit 2; }
python3 -B "$repo/soso/build/ownership.py" check "$output" || exit 2
output=$(CDPATH= cd -- "$output" && pwd -P)
# Failed attempts retain logs without disturbing the last good outputs.
stage="$output/.next"
cd "$repo"
python3 -B -m soso.build.attempt prepare "$output"
work=$(mktemp -d "$output/.inputs.XXXXXXXX")
trap 'rm -rf -- "$work"; python3 -B "$repo/soso/build/ownership.py" release "$$"' EXIT
source="$work/source"
python3 -B -m soso.build.snapshot "$source"
export SOSO_IDENTITY_OUT="$work/identity"
monitor_space() {
    phase=$1
    shift
    SOSO_MEASURE_PHASE=$phase python3 -B "$repo/scripts/monitor_build.py" "$output" "$@"
}
printf 'Preparing the Docker document builder (%s).\n' "$image"
monitor_space image "$source/build-container/build-image.sh" development
prior=
if [ "${SOSO_REBUILD_ALL:-0}" != 1 ] && [ -d "$output/candidates" ]; then
    prior="$output/candidates"
fi
printf 'Compiling candidates in %s.\n' "$stage/candidates"
monitor_space compile "$source/build-container/run.sh" "$source" "$stage/candidates" "$image" "$prior"
# Freeze the encoder image as well as the compiler image.
read -r export_image encoder < "$work/identity"
set --
prior_site=
if [ "${SOSO_REBUILD_ALL:-0}" != 1 ] && [ -d "$output/site" ] && [ -f "$output/site-export.json" ]; then
    set -- --mount "type=bind,src=$output/site,dst=/previous/site,readonly" \
        --mount "type=bind,src=$output/site-export.json,dst=/previous/site-export.json,readonly"
    prior_site=/previous/site
fi
printf '\nExporting the Pages site (this runs even when all events are reused)...\n'
monitor_space export docker run --rm --network none --read-only \
    --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges \
    --mount "type=bind,src=$source/build-container,dst=/scripts,readonly" \
    --mount "type=bind,src=$source/soso,dst=/source/soso,readonly" \
    --mount "type=bind,src=$stage,dst=/output" \
    "$@" --env "SOSO_EXPORTER_IMAGE_ID=$encoder" \
    --entrypoint python "$export_image" /scripts/export_site.py /output/candidates /output/site ${prior_site:+"$prior_site"}

# Check all staged products before moving any of the last good build aside.
[ -d "$stage/candidates" ] && [ -d "$stage/site" ] && [ -f "$stage/site-export.json" ] ||
    fail "Incomplete build output: $stage"
# Local builds resolve cached originals on the host. CI reads only tracked public fields.
(
    cd "$repo"
    set -- --stage "$stage"
    if [ "${GITHUB_ACTIONS:-}" = true ] || [ "${SOSO_PUBLIC:-0}" = 1 ]; then
        set -- "$@" --public
    fi
    python3 -B -m soso.assets.library_site "$@"
)
monitor_space verify docker run --rm --network none --read-only \
    --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges \
    --mount "type=bind,src=$source/soso,dst=/source/soso,readonly" \
    --mount "type=bind,src=$stage,dst=/output,readonly" \
    --workdir /source --entrypoint python "$export_image" -B -m soso verify --root /output --links

python3 -B -m soso.build.attempt complete "$output"
if [ "${SOSO_STAGE_ONLY:-0}" = 1 ]; then exit 0; fi
printf '\nPages site: %s/site\n' "$output"

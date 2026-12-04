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
marker='.soso-build-output'
identity='SOSO generated build output v1'

fail() { printf '%s\n' "$*" >&2; exit 2; }
[ ! -L "$output" ] || fail "Refusing symlink build directory: $output"
if [ -e "$output" ]; then
    [ -d "$output" ] || fail "Not a build directory: $output"
    [ ! -L "$output/$marker" ] || fail "Refusing symlink build marker: $output/$marker"
    if [ ! -f "$output/$marker" ] || [ "$(cat "$output/$marker")" != "$identity" ]; then
        [ "$output" = "$repo/build" ] && [ ! -e "$output/$marker" ] ||
            fail "Refusing unmarked build directory: $output"
        # Direct-output tools may have created build/ before the first Pages build.
        for name in .next .previous candidates site site-export.json; do
            [ ! -e "$output/$name" ] && [ ! -L "$output/$name" ] ||
                fail "Refusing unmarked build output: $output/$name"
        done
        printf '%s\n' "$identity" > "$output/$marker"
    fi
else
    mkdir -p -- "$output"
    printf '%s\n' "$identity" > "$output/$marker"
fi
output=$(CDPATH= cd -- "$output" && pwd -P)
for name in .lock .previous; do
    [ ! -e "$output/$name" ] && [ ! -L "$output/$name" ] ||
        fail "Resolve $output/$name before rebuilding."
done
for name in .next candidates site site-export.json; do
    [ ! -L "$output/$name" ] || fail "Refusing symlink inside build output: $output/$name"
done

# Failed attempts retain logs without disturbing the last good outputs.
stage="$output/.next"
rm -rf -- "$stage"
mkdir -- "$stage"
printf 'Preparing the Docker document builder (%s).\n' "$image"
"$repo/build-container/build-image.sh" development
prior=
if [ "${SOSO_REBUILD_ALL:-0}" != 1 ] && [ -d "$output/candidates" ]; then
    prior="$output/candidates"
fi
printf 'Compiling candidates in %s.\n' "$stage/candidates"
"$repo/build-container/run.sh" "$repo" "$stage/candidates" "$image" "$prior"
# Freeze the encoder image as well as the compiler image.
export_image=$(docker image inspect --format '{{.Id}}' "$image")
set --
prior_site=
if [ "${SOSO_REBUILD_ALL:-0}" != 1 ] && [ -d "$output/site" ] && [ -f "$output/site-export.json" ]; then
    set -- --mount "type=bind,src=$output/site,dst=/previous/site,readonly" \
        --mount "type=bind,src=$output/site-export.json,dst=/previous/site-export.json,readonly"
    prior_site=/previous/site
fi
printf '\nExporting the Pages site (this runs even when all events are reused)...\n'
docker run --rm --network none --read-only \
    --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges \
    --mount "type=bind,src=$repo/build-container,dst=/scripts,readonly" \
    --mount "type=bind,src=$stage,dst=/output" \
    "$@" --env "SOSO_EXPORTER_IMAGE_ID=$export_image" \
    --entrypoint python "$export_image" /scripts/export_site.py /output/candidates /output/site ${prior_site:+"$prior_site"}

# Check all staged products before moving any of the last good build aside.
[ -d "$stage/candidates" ] && [ -d "$stage/site" ] && [ -f "$stage/site-export.json" ] ||
    fail "Incomplete build output: $stage"
previous="$output/.previous"
mkdir -- "$previous"
for name in candidates site site-export.json; do
    if [ -e "$output/$name" ]; then mv -- "$output/$name" "$previous/$name"; fi
    mv -- "$stage/$name" "$output/$name"
done
rmdir -- "$stage"
rm -rf -- "$previous"
printf '\nPages site: %s/site\n' "$output"

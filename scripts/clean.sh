#!/bin/sh
# Local build products and the repo's own Python environment are disposable.
set -eu
repo=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
. "$repo/scripts/project-lock.sh"

case "${DRY_RUN:-0}" in
    1) dry=true ;;
    0) dry=false; lock_project ;;
    *) echo 'Use DRY_RUN=1 to preview cleanup.' >&2; exit 2 ;;
esac

# Check both paths up front; never follow symlinks or remove an unrelated .venv.
for path in "$repo/build" "$repo/.venv"; do
    if [ -L "$path" ] || { [ -e "$path" ] && [ ! -d "$path" ]; }; then
        printf 'Refusing to clean unexpected path: %s\n' "$path" >&2
        exit 2
    fi
done
venv="$repo/.venv"
if [ -d "$venv" ] && { [ ! -f "$venv/pyvenv.cfg" ] || [ -L "$venv/pyvenv.cfg" ]; }; then
    echo 'Refusing to remove .venv without a virtual environment marker.' >&2
    exit 2
fi
for name in .lock .previous; do
    path="$repo/build/$name"
    if [ -e "$path" ] || [ -L "$path" ]; then
        printf 'Resolve %s before cleaning.\n' "$path" >&2
        exit 2
    fi
done

# Old checkouts may still contain a pre-migration archive, not a build product.
for archive in "$repo"/build/retired-downloaded-masters-*; do
    if [ -e "$archive" ] || [ -L "$archive" ]; then
        printf 'Move the retired asset archive out of build/ first: %s\n' "$archive" >&2
        exit 2
    fi
done

found=false
for name in build .venv; do
    path="$repo/$name"
    [ -d "$path" ] || continue
    found=true
    if "$dry"; then
        printf 'Would remove %s\n' "$name"
    else
        rm -rf -- "$path"
        printf 'Removed %s\n' "$name"
    fi
done
if ! "$found"; then echo 'Nothing to clean.'; fi

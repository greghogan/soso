#!/bin/sh
# Same release checks and offline browser environment for GitHub and GitLab.
set -eu
cd "$(dirname "$0")/.."
root=${BUILD_DIR:-build}
exec python3 -B -m soso.build.verification "$root"

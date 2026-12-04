#!/bin/sh
# The tools are pinned in Browser.Dockerfile and run without network access.
set -eu
cd "$(dirname "$0")/.."
image=$(python3 -B -m soso.build.toolchain browser)
run_quality() {
  tool=$1
  shift
  docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
    --tmpfs /tmp:exec -v "$PWD/soso:/source/soso:ro" \
    -v "$PWD/build-container:/source/build-container:ro" -v "$PWD/tests:/source/tests:ro" \
    --entrypoint "$tool" "$image" "$@"
}
run_quality ruff check --no-cache --select F821,F811,F823,F631,F634,F701,F706 soso build-container tests --output-format concise
run_quality mypy --check-untyped-defs --ignore-missing-imports --follow-imports=silent --cache-dir=/tmp/types soso/build/installation.py soso/build/cache.py soso/site/identity.py soso/site/markup.py soso/assets/generated.py soso/assets/local_cache.py soso/guides/model.py soso/digests.py soso/build/dependencies.py soso/build/cleanup.py soso/build/finishing.py soso/build/products.py soso/build/release.py soso/site/seasons.py soso/assets/resources.py soso/assets/retention.py soso/assets/promotion.py soso/site/workshop.py soso/build/plan.py soso/build/files.py soso/build/ownership.py soso/build/document.py soso/guides/forms.py soso/guides/sources.py soso/site/navigation.py soso/assets/inventory.py

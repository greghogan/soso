#!/bin/sh
# Check sources and models; optionally check a generated candidate tree and exporter.
set -eu
repo=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
. "$repo/scripts/project-lock.sh"
lock_project
if [ -n "${CANDIDATES:-}" ]; then
  candidates=$(CDPATH= cd -- "$CANDIDATES" && pwd -P)
  if [ ! -f "$candidates/build-report.json" ]; then
    echo 'CANDIDATES must point to a completed build candidates directory.' >&2
    exit 2
  fi
fi
cd "$repo"
command -v python3 >/dev/null || { echo 'Tests require Python 3.' >&2; exit 1; }
command -v uv >/dev/null || { echo 'Storage tests require uv.' >&2; exit 1; }
command -v node >/dev/null || { echo 'Tests require Node.js.' >&2; exit 1; }
unset SO_PROJECT_ROOT
export PYTHONUNBUFFERED=1
run_check() {
  python3 scripts/run_check.py "$@"
}
run_check 'source standards' python3 build-container/test_source.py
run_check 'builder tests' python3 -m unittest discover -s build-container -p 'test_*.py'
# The source checker, generated candidates and locked asset environment have dedicated suites.
set --
for module in tests/test_*.py; do
  case "$module" in
    tests/test_asset_*|tests/test_catalog.py|tests/test_standalone.py|tests/test_manual_standard.py|tests/test_math_notation.py) continue ;;
  esac
  name=${module#tests/}
  set -- "$@" "tests.${name%.py}"
done
run_check 'event and resource tests' python3 -m unittest "$@"
run_check 'asset storage and encrypted cache tests' uv run --locked --group test python -m unittest discover -s tests -t . -p 'test_asset_*.py'
run_check 'reader state tests' node tests/reader_state_test.cjs soso/site/standalone
for test_script in events/*/*/source/interactives/test-*.cjs; do
  if [ -n "${SOSO_TEST_EDITIONS:-}" ]; then
    case " $SOSO_TEST_EDITIONS " in
      *" ${test_script%%/source/*} "*) ;;
      *) continue ;;
    esac
  fi
  run_check "${test_script#events/}" node "$test_script"
done
if [ -n "${CANDIDATES:-}" ]; then
  run_check 'generated catalog and offline guide tests' \
    env SO_PROJECT_ROOT="$candidates" python3 -m unittest -v tests.test_catalog tests.test_standalone
  run_check 'compiled citation checks' docker run --rm --network none --read-only \
    --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges \
    --mount "type=bind,src=$repo,dst=/source,readonly" \
    --mount "type=bind,src=$candidates,dst=/candidates,readonly" \
    --entrypoint python "${IMAGE_TAG:-soso-builder:development}" \
    /source/build-container/check_citations.py /candidates
  run_check 'export regression tests' docker run --rm --network none --read-only \
    --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges \
    --tmpfs /tmp:rw,nosuid,nodev,size=512m \
    --mount "type=bind,src=$repo,dst=/source,readonly" \
    --entrypoint python "${IMAGE_TAG:-soso-builder:development}" \
    /source/build-container/check_asset_export.py
fi

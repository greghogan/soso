.PHONY: all check clean sync-assets
export BUILD_DIR CANDIDATES DRY_RUN

all:
	./scripts/build.sh

check:
	./scripts/check.sh

clean:
	./scripts/clean.sh

sync-assets:
	./scripts/asset_sync.py

.PHONY: all check clean clean-assets sync-assets
export BUILD_DIR CANDIDATES DRY_RUN

all:
	./scripts/build.sh

check:
	./scripts/check.sh

clean:
	./scripts/clean.sh

clean-assets:
	@case "$${DRY_RUN:-0}" in \
	    0) ./scripts/soso clean --asset-cache ;; \
	    1) ./scripts/soso clean --asset-cache --dry-run ;; \
	    *) echo "Use DRY_RUN=1 to preview cleanup." >&2; exit 2 ;; \
	esac

sync-assets:
	./scripts/soso assets sync

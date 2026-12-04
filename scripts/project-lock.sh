# Sourced by the Make helpers. Keep the lock outside build/ and .venv/.
lock_project() {
    lock="$repo/.soso-build.lock"
    if ! mkdir -- "$lock" 2>/dev/null; then
        printf 'Another build, check, or cleanup is running (or left a stale lock): %s\n' "$lock" >&2
        exit 2
    fi
    trap 'rmdir -- "$lock"' EXIT
    trap 'exit 130' INT
    trap 'exit 143' TERM
}

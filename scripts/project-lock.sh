# Use the same owner record and diagnostics as the Python CLI.
lock_project() {
    python3 -B "$repo/soso/build/ownership.py" acquire "$$" "${0##*/}" || exit 2
    trap 'python3 -B "$repo/soso/build/ownership.py" release "$$"' EXIT
    trap 'exit 130' INT
    trap 'exit 143' TERM
}

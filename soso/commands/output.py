"""Human and machine output for CLI commands."""

import json, sys


def failure(action, exc):
    print(
        json.dumps(
            dict(
                action=action, status="failed", error=str(exc), kind=type(exc).__name__
            )
        ),
        file=sys.stderr,
    )
    return 2


def display(data, as_json):
    if as_json:
        print(json.dumps(data, indent=2))
    else:
        for key, value in data.items():
            print(
                key.replace("_", " ").capitalize(),
                " ",
                ", ".join(map(str, value)) if isinstance(value, list) else value,
            )

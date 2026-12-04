#!/usr/bin/env python3
"""Compare public release files against the deployment, with bounded propagation retries."""

import argparse, hashlib, json, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen


def verify(base, rows, attempts=4):
    parsed = urlsplit(base)
    if (
        (
            parsed.scheme != "https"
            and not (
                parsed.scheme == "http"
                and parsed.hostname in {"localhost", "127.0.0.1"}
            )
        )
        or not parsed.hostname
        or parsed.username
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError("Expected the public site root")

    def one(row):
        name = row["path"]
        if (
            Path(name).is_absolute()
            or ".." in Path(name).parts
            or Path(name).as_posix() != name
        ):
            raise ValueError("Unsafe release path")
        url = base.rstrip("/") + "/" + quote(name)
        try:
            with urlopen(
                Request(
                    url,
                    headers={
                        "Accept-Encoding": "identity",
                        "Cache-Control": "no-cache",
                    },
                ),
                timeout=25,
            ) as response:
                result = hashlib.sha256(response.read(row["bytes"] + 1)).hexdigest()
            return result == row["sha256"]
        except OSError:
            return False

    if not rows or "index.html" not in {r["path"] for r in rows}:
        raise ValueError("Missing release inventory")
    pending = rows
    for delay in range(attempts):
        if delay:
            time.sleep(5 * delay)
        with ThreadPoolExecutor(6) as executor:
            pending = [
                item for item, ok in zip(pending, executor.map(one, pending)) if not ok
            ]
        if not pending:
            return dict(status="passed", files=len(rows), attempts=delay + 1)
    raise ValueError(
        f"Deployment differs at {len(pending)} files including {[r['path'] for r in pending[:6]]}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--url", required=True)
    args = parser.parse_args()
    print(json.dumps(verify(args.url, json.loads(args.manifest.read_text())["files"])))

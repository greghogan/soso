"""The registry describes edition edges. Unknown product inputs are shared."""

from pathlib import Path
import json
from fnmatch import fnmatchcase


def rules(root):
    name = "manifests/product-inputs.json"
    path = root / name
    if not path.is_file():
        path = Path(__file__).resolve().parents[2] / name
    data = json.loads(path.read_text())
    if data["schema"] != 1:
        raise ValueError("Unknown product input schema")
    return data


def matches(name, patterns):
    return any(fnmatchcase(name, pattern) for pattern in patterns)


def expand(entries):
    graph = {e["path"]: e.get("build_dependencies", ()) for e in entries}

    def visit(node, stack):
        if node in stack:
            raise ValueError("Circular build dependency " + " -> ".join((*stack, node)))
        for path in graph.get(node, ()):
            yield path
            yield from visit(path, (*stack, node))

    for entry in entries:
        if "build_dependencies" in entry:
            entry["build_dependencies"] = list(dict.fromkeys(visit(entry["path"], ())))


def consumers(policy, path, slug):
    return all(
        slug in users
        for prefix, users in policy["shared_consumers"].items()
        if path.startswith(prefix)
    )

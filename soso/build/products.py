"""Product inputs and independent, verified PDF reuse for configured guides."""

import hashlib
import json
from .dependencies import matches, rules
from pathlib import Path
from soso.build.files import copy


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def is_exam(command):
    return command[0] == "source/exam-reference/build.py" or (
        command[0].startswith("@root/")
        and command[0].endswith("/source/exam-reference/build.py")
    )


def signature_map(stage, event, payload):
    # Unknown files remain dependencies. Only remove inputs known to be independent.
    config = stage / event["path"] / "source/guide-config.json"
    names = {}
    if config.is_file():
        names = {
            kind: event["path"] + "/source/" + name
            for kind, name, *_ in json.loads(config.read_text())["guides"]
        }
    files = dict(payload["shared"] + payload["files"])
    common = {k: v for k, v in payload.items() if k not in ("shared", "files")}

    policy = rules(stage)
    common["rules"] = policy

    by_path = {value: key for key, value in names.items()}

    def uses_guide(path, kind):
        if path not in by_path:
            return True
        allowed = policy.get(kind + "_guide_inputs", {}).get(event.get("slug"), [])
        return "*" in allowed or by_path[path] in allowed

    def relevant(path, kind):
        if kind == "web":
            return not matches(path, policy["print_only"] + policy["exam_only"])
        if matches(path, policy["web_only"]):
            return False
        if kind == "exam":
            return not path.startswith("soso/guides/") and uses_guide(path, kind)
        if matches(path, policy["exam_only"]):
            return False
        return path not in names.values() or path == names.get(kind)

    result = {
        kind: digest([common, {p: v for p, v in files.items() if relevant(p, kind)}])
        for kind in [
            "web",
            *(k for k, doc in event.get("documents", {}).items() if "pdf" in doc),
        ]
    }

    # Sheets and diagrams have separate TeX and drawing sources. HTML and
    # exam-only edits never invalidate these intermediate products.
    def component(path, value, kind):
        if path not in by_path:
            return value
        if kind == "diagrams":
            return value if uses_guide(path, kind) else None
        source = stage / path
        if source.is_file():
            rows = json.loads(source.read_text())
            if isinstance(rows, list) and all(isinstance(row, dict) for row in rows):
                return digest(
                    [(row.get("chapter"), row.get("worksheet")) for row in rows]
                )
        return value

    for kind in ("worksheets", "diagrams"):
        result[kind] = digest(
            [
                common,
                {
                    p: component(p, v, kind)
                    for p, v in files.items()
                    if not matches(p, policy["web_only"] + policy["exam_only"])
                    and (kind != "diagrams" or not matches(p, policy["print_only"]))
                },
            ]
        )
    return result


def product_decisions(root, event, keys, old, files, hash_file):
    """One decision procedure for dry runs, diagnostics and actual restoration."""
    base = event["path"]
    previous = old.get(base, {}).get("products", {})
    for kind, doc in event.get("documents", {}).items():
        if "pdf" not in doc:
            continue
        name = base + "/" + doc["pdf"]
        original = root / name if root else None
        record = files.get(name, {})
        reason = None
        if not previous.get(kind):
            reason = "no previous product"
        elif previous[kind] != keys.get(kind):
            reason = "inputs changed"
        elif kind == "exam" and not any(map(is_exam, event["build"])):
            reason = "shared exam compiler"
        elif kind != "exam" and not any(
            cmd[0] in rules(Path(__file__).resolve().parents[2])["guide_builders"]
            for cmd in event["build"]
        ):
            reason = "shared guide compiler"
        elif (
            not original
            or not original.is_file()
            or original.is_symlink()
            or not original.resolve().is_relative_to(root.resolve())
        ):
            reason = "missing or unsafe output"
        elif original.stat().st_size != record.get("bytes") or hash_file(
            original
        ) != record.get("sha256"):
            reason = "changed output"
        yield kind, name, reason


def restore_products(root, stage, event, keys, old, files, hash_file):
    hits = []
    for kind, name, reason in product_decisions(
        root, event, keys or {}, old, files, hash_file
    ):
        if reason is None:
            dest = stage / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            copy(root / name, dest)
            hits.append(kind)
    return hits

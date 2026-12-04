import json
import re
from urllib.parse import urlsplit, unquote

LICENSE_FILES = (
    "LICENSE.md",
    "NOTICE",
    "LICENSES/Apache-2.0.txt",
    "LICENSES/CC-BY-4.0.txt",
    "THIRD_PARTY_NOTICES.txt",
)
from soso.build.files import copy as copy_product
from soso.digests import digest as sha


def check_web_dependencies(stage):
    missing = []
    from soso.site.pages import Page

    for web in [stage] + list(stage.glob("events/*/*/web")):
        pages = (
            list(stage.glob("index.html")) + list(stage.glob("events/*/*/index.html"))
            if web == stage
            else web.rglob("*")
        )
        for path in pages:
            if not path.is_file() or path.suffix not in (".html", ".css", ".js"):
                continue
            source = path.read_text()
            links = []
            if path.suffix == ".html":
                parser = Page()
                parser.feed(source)
                parser.close()
                links.extend(parser.links)
            links.extend(re.findall(r"url\([\"\']?([^\)\"\']+)", source))
            if path.suffix == ".js":
                links.extend(
                    re.findall(r"(?:from\s+|import\s*)[\"\'](\.[^\"\']+)", source)
                )
            for link in links:
                parts = urlsplit(link)
                if parts.scheme or parts.netloc or not parts.path:
                    continue
                target = (path.parent / unquote(parts.path)).resolve()
                if not target.exists():
                    missing.append(f"{path.relative_to(stage)} -> {link}")
    if missing:
        raise RuntimeError("Missing local web dependencies: " + "; ".join(missing))
    return {
        "missing_local_dependencies": [],
        "scope": "HTML src/href/srcset, CSS url(), static relative JS imports; not browser execution",
    }


def web_manifests(stage):
    for web in stage.glob("events/*/*/web"):
        values = {
            str(p.relative_to(web)): sha(p)
            for p in sorted(web.rglob("*"))
            if p.is_file() and p.name != "MANIFEST.json"
        }
        (web / "MANIFEST.json").write_text(json.dumps(values, indent=2) + "\n")


def copy_licenses(source, destination):
    """Preserve scoped licensing and third-party exceptions verbatim; never relicense."""
    for name in LICENSE_FILES:
        path = source / name
        if (
            not path.is_file()
            or path.is_symlink()
            or not path.resolve().is_relative_to(source.resolve())
        ):
            raise FileNotFoundError(f"Missing or unsafe required license file: {name}")
    for name in LICENSE_FILES:
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        copy_product(source / name, target)


def promote_candidates(stage, event, reused=()):
    """Place newly built candidates without duplicating bytes in the disposable stage."""
    base = stage / event["path"]
    for source, target in event.get("promote", {}).items():
        if "exam" in reused and target == event["documents"]["exam"]["pdf"]:
            continue
        (base / source).replace(base / target)


def retain_tex_logs(stage, logs):
    """Keep compiler diagnostics even when compilation fails."""
    problems = []
    for source in stage.rglob("*.log"):
        if "build" not in source.parts:
            continue
        relative = source.relative_to(stage)
        dest = logs / "tex" / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        copy_product(source, dest)
        for line in source.read_text(errors="replace").splitlines():
            if "Missing character:" in line or re.search(
                r"(?:mapping|font).*?(?:not found|cannot be found|not loadable)",
                line,
                re.I,
            ):
                problems.append({"path": str(relative), "warning": line})
    return problems

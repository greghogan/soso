from pathlib import Path
import posixpath, re
from urllib.parse import quote, unquote
from soso.digests import digest as file_hash

IMAGE_EXTENSIONS = {".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif"}
IMAGE_URL = re.compile(
    r"""(?<=[\x22'\s(,])(?P<path>[^\s\x22'()?,#<>:]+\.(?:svg|png|jpe?g|webp|gif))(?=[?#\x22')\s,]|$)""",
    re.IGNORECASE,
)


def rewrite_image_links(dest, paths, changes):
    if not changes:
        return
    for rel in paths:
        if (
            rel.suffix not in {".html", ".css", ".js", ".json"}
            or rel.name == "MANIFEST.json"
            or rel.name.endswith("-standalone.html")
        ):
            continue
        path = dest / rel
        text = path.read_text()

        def replace(match):
            old = match["path"]
            if old.startswith("/"):
                return old
            target = Path(
                posixpath.normpath(posixpath.join(rel.parent.as_posix(), unquote(old)))
            )
            if target not in changes:
                return old
            new = posixpath.relpath(changes[target].as_posix(), rel.parent.as_posix())
            return (
                "./" if old.startswith("./") and not new.startswith("../") else ""
            ) + quote(new, safe="/")

        updated = IMAGE_URL.sub(replace, text)
        if updated != text:
            path.write_text(updated)


def share_images(dest, paths):
    """Install one descriptive, content-addressed URL per final image."""
    groups = {}
    for rel in paths:
        suffix = rel.suffix.lower()
        if suffix in IMAGE_EXTENSIONS:
            digest = file_hash(dest / rel)
            groups.setdefault((digest, suffix), []).append(rel)
    changes = {}
    removed = 0
    for (digest, suffix), sources in sorted(groups.items()):
        names = [
            re.sub(r"[^a-z0-9]+", "-", rel.stem.lower()).strip("-") for rel in sources
        ]
        name = min(n for n in names if n) if any(names) else "image"
        shared = Path("shared/images") / f"{name[:80]}.{digest}{suffix}"
        target = dest / shared
        if target.exists():
            raise ValueError(f"Shared image would overwrite {shared}")
        target.parent.mkdir(parents=True, exist_ok=True)
        (dest / sources[0]).replace(target)
        for rel in sources[1:]:
            path = dest / rel
            removed += path.stat().st_size
            path.unlink()
        changes.update(dict.fromkeys(sources, shared))
    paths[:] = list(dict.fromkeys(changes.get(rel, rel) for rel in paths))
    return changes, removed

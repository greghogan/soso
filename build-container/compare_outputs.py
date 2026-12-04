"""Compare two complete PDF inventories. Images are local review evidence only."""

import argparse
from collections import Counter, defaultdict
import difflib
import hashlib
from html import escape
import json, re
from pathlib import Path
from tempfile import TemporaryDirectory
import fitz
from PIL import Image, ImageChops


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def targets(doc):
    result = defaultdict(list)
    for key, value in doc.resolve_names().items():
        if not key.startswith(("page.", "section*.", "Doc-Start", "figure.", "table.")):
            result[value.get("page")].append(key)
    return result


def pairing(a, b, left, right):
    # Prefer stable lesson destinations, then align unlabelled runs by text.
    one, two = targets(a), targets(b)
    dest = {key: i for i, keys in two.items() for key in keys}
    pairs = {}
    used = set()
    for i in range(len(a)):
        hits = Counter(dest[k] for k in one[i] if k in dest and dest[k] not in used)
        if hits:
            j = hits.most_common(1)[0][0]
            pairs[i] = j
            used.add(j)
    old = [i for i in range(len(a)) if i not in pairs]
    new = [j for j in range(len(b)) if j not in used]
    matcher = difflib.SequenceMatcher(
        None, [left[i] for i in old], [right[j] for j in new], autojunk=False
    )
    for _, i, k, j, l in matcher.get_opcodes():
        pairs.update(zip(old[i:k], new[j:l]))
    return pairs


def links(page):
    return [
        {k: str(v) for k, v in row.items() if k not in ("xref", "id")}
        for row in page.get_links()
    ]


def compare(approved, candidate, images=None):
    with fitz.open(approved) as a, fitz.open(candidate) as b:
        old = [p.get_text() for p in a]
        new = [p.get_text() for p in b]
        pairs = pairing(a, b, old, new)
        raster_only = []
        delta = {key: [] for key in ("text", "pixels", "links", "size", "fonts")}
        for i, j in sorted(pairs.items()):
            first, last = a[i], b[j]
            if old[i] != new[j]:
                delta["text"].append(j + 1)
            if links(first) != links(last):
                delta["links"].append(j + 1)
            if first.rect != last.rect:
                delta["size"].append(j + 1)
            if sorted(
                re.sub(r"^[A-Z]{6}\+", "", f[3]) for f in first.get_fonts()
            ) != sorted(re.sub(r"^[A-Z]{6}\+", "", f[3]) for f in last.get_fonts()):
                delta["fonts"].append(j + 1)
            pa, pb = [p.get_pixmap(dpi=144, alpha=False) for p in (first, last)]
            if pa.irect != pb.irect or pa.samples != pb.samples:
                delta["pixels"].append(j + 1)
                if pa.irect==pb.irect:
                    level=fitz.TOOLS.show_aa_level()["graphics"]
                    try:
                        fitz.TOOLS.set_aa_level(0)
                        if first.get_pixmap(dpi=144,alpha=False).samples==last.get_pixmap(dpi=144,alpha=False).samples:
                            raster_only.append(j+1)
                    finally:
                        fitz.TOOLS.set_aa_level(level)
                if images:
                    images.mkdir(parents=True, exist_ok=True)
                    pa.save(images / f"{j + 1}-before.png")
                    pb.save(images / f"{j + 1}-after.png")
                    if pa.irect == pb.irect:
                        first, last = [
                            Image.frombytes("RGB", (p.width, p.height), p.samples)
                            for p in (pa, pb)
                        ]
                        ImageChops.difference(first, last).save(
                            images / f"{j + 1}-difference.png"
                        )
        if images:
            for label,doc,matched in (("removed",a,set(pairs)),("added",b,set(pairs.values()))):
                for number in sorted(set(range(len(doc)))-matched):
                    images.mkdir(parents=True,exist_ok=True)
                    doc[number].get_pixmap(dpi=144).save(images/f"{number+1}-{label}.png")
        return dict(
            equal_without_antialiasing=raster_only,
            approved_pages=len(a),
            candidate_pages=len(b),
            approved_sha256=sha(approved),
            candidate_sha256=sha(candidate),
            visual_text_identical=len(a) == len(b) == len(pairs)
            and not delta["text"]
            and not delta["pixels"]
            and all(i == j for i, j in pairs.items()),
            added_pages=[j + 1 for j in range(len(b)) if j not in pairs.values()],
            removed_pages=[i + 1 for i in range(len(a)) if i not in pairs],
            moved_pages=[[i + 1, j + 1] for i, j in pairs.items() if i != j],
            bookmarks_changed=a.get_toc() != b.get_toc(),
            destinations_changed=targets(a) != targets(b),
            changes=delta,
        )


def inventory(root):
    return {p.relative_to(root) for p in (root / "events").rglob("*.pdf")}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for flag in ("approved-source", "candidates", "report"):
        p.add_argument("--" + flag, type=Path, required=True)
    args = p.parse_args()
    before, after = inventory(args.approved_source), inventory(args.candidates)
    if not before or not after:
        raise ValueError("Expected two edition inventories under events/")
    out = {}
    report = args.report
    report.parent.mkdir(parents=True, exist_ok=True)
    # Every report gets a fresh image directory. Old results can never mix.
    folder_root=report.parent/"page-review"
    if folder_root.is_symlink():
        raise ValueError("Refusing linked comparison directory")
    if folder_root.exists() and not (folder_root/".generated").is_file():
        raise ValueError("Choose a clean comparison directory or preserve the old review separately")
    with TemporaryDirectory(dir=report.parent) as temp:
        ready=Path(temp)/"page-review"
        ready.mkdir()
        (ready/".generated").touch()
        write_review(args,ready,before,after,report,out)
        if folder_root.exists():
            folder_root.rename(Path(temp)/"prior")
        ready.rename(folder_root)


def write_review(args,ready,before,after,report,out):
    rows = [
        '<!doctype html><meta charset="utf-8"><title>PDF review</title><style>body{font:16px system-ui}img{width:32%}</style><h1>PDF review</h1>'
    ]
    for rel in sorted(before | after):
        folder = ready / rel
        if rel in before and rel in after:
            item = compare(args.approved_source / rel, args.candidates / rel, folder)
        else:
            label, source = (
                ("added", args.candidates)
                if rel in after
                else ("removed", args.approved_source)
            )
            with fitz.open(source / rel) as pdf:
                item = {"document": label, "pages": len(pdf),("candidate_sha256" if label=="added" else "approved_sha256"):sha(source/rel)}
                folder.mkdir(parents=True, exist_ok=True)
                for page in pdf:
                    page.get_pixmap(dpi=144).save(
                        folder / f"{page.number + 1}-{label}.png"
                    )
        out[str(rel)] = item
        rows.append(
            "<h2>"
            + escape(str(rel))
            + "</h2><pre>"
            + escape(json.dumps(item, indent=2))
            + "</pre>"
        )
        for image in sorted(folder.glob("*.png")):
            url = escape(image.relative_to(ready.parent).as_posix())
            rows.append(
                f'<a href="{url}"><img loading="lazy" src="{url}" alt="{image.name}"></a>'
            )
        print(
            rel, item.get("changes", {}).get("pixels", item.get("document")), flush=True
        )
    changed=[path for path,r in out.items() if r.get("document") or not r.get("visual_text_identical") or any(r["changes"].values()) or r["bookmarks_changed"] or r["destinations_changed"]]
    rows.insert(1, f"<p>{len(changed)} of {len(out)} documents need review.</p><ul>"+ "".join(f"<li>{escape(name)}</li>" for name in changed)+"</ul>")
    report.write_text(json.dumps(out, indent=2) + "\n")
    report.with_suffix(".html").write_text("\n".join(rows))


if __name__ == "__main__":
    main()

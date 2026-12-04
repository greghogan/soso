"""Resolve the same verified edition and product choices for dry runs and compilation."""

from dataclasses import dataclass
import json
from .cache import snapshots


@dataclass
class Decision:
    event: dict
    origins: list
    hits: list
    reasons: dict
    cached: dict


@dataclass
class BuildPlan:
    keys: dict
    products: dict
    files: dict
    decisions: list[Decision]

    @classmethod
    def resolve(cls, cache, repo, events, image, previous, archive=None, force=False):
        products: dict = {}
        keys = (
            cache.input_keys(repo, events, image, products)
            if image and not force
            else {}
        )
        old, files = cache.previous_outputs(previous)
        decisions = []
        archives = {}
        by_base: dict[str, list] = {}
        if archive and not force and archive.is_dir() and not archive.is_symlink():
            for entry in sorted(
                archive.iterdir(), key=lambda p: p.lstat().st_mtime_ns, reverse=True
            ):
                if not list(snapshots(archive, "", entry.name)):
                    continue
                # The small report is a hint only. Verify the inventory lazily once
                # a matching edition actually needs a product from this archive.
                report = entry / "build-report.json"
                if report.is_symlink():
                    continue
                try:
                    if report.is_file():
                        entries = json.loads(report.read_text())["event_builds"]
                    else:
                        archives[entry] = cache.previous_outputs(entry)
                        entries = archives[entry][0]
                    for base, record in entries.items():
                        if base not in products or not isinstance(record, dict):
                            continue
                        hints = record.get("products", {})
                        if not hints or any(
                            products[base].get(k) == v for k, v in hints.items()
                        ):
                            by_base.setdefault(base, []).append(entry)
                except (OSError, ValueError, KeyError, TypeError, AttributeError):
                    continue
        for event in events:
            base = event["path"]
            key = keys.get(base)
            signatures = products.get(base, {})
            origin, paths, hits, reasons, record = cache.decide(
                previous, event, key, signatures, old, files, None if force else archive
            )
            sources = [(origin, paths)] if paths else []
            # Product keys may recur independently across several source revisions.
            if reasons and archive and signatures and archive.is_dir() and not force:
                for entry in by_base.get(base, ()):
                    if entry not in archives:
                        archives[entry] = cache.previous_outputs(entry)
                    prior, index = archives[entry]
                    if base not in prior:
                        continue
                    _, verified, available, _, _ = cache.decide(
                        entry, event, key, signatures, prior, index
                    )
                    restored: set[str] = set()
                    for kind in available:
                        if kind in hits or (kind == "web" and event.get("site_assets")):
                            continue
                        doc = event.get("documents", {}).get(kind, {})
                        fileset = (
                            [base + "/" + doc["pdf"]]
                            if "pdf" in doc
                            else prior[base].get("intermediates", {}).get(kind, [])
                        )
                        if fileset and set(fileset) <= set(verified):
                            restored.update(fileset)
                            hits.append(kind)
                            reasons.pop(kind, None)
                    if restored:
                        sources.append((entry, restored))
                    if not reasons:
                        break
            decisions.append(Decision(event, sources, hits, reasons, record))
        return cls(keys, products, files, decisions)

    def copies(self):
        for item in self.decisions:
            for root, paths in item.origins:
                yield root, item.event, paths

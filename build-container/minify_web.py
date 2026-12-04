"""Minify published CSS and JavaScript without changing paths or bundling."""

from pathlib import Path
import subprocess
from collections.abc import Iterable


def minify_web_assets(root: Path, paths: Iterable[Path]) -> int:
    """Shrink staged web files, retaining legal comments and reader-facing names."""
    optimized: dict[tuple[str, bytes], bytes] = {}
    count = 0
    for rel in paths:
        if rel.suffix not in {'.css', '.js'}:
            continue
        path = root / rel
        source = path.read_bytes()
        key = (rel.suffix, source)
        if key not in optimized:
            try:
                result = subprocess.run(
                    ['esbuild', f'--loader={rel.suffix[1:]}',
                     '--minify-whitespace', '--minify-syntax',
                     '--legal-comments=inline'],
                    input=source, capture_output=True, check=True,
                )
            except FileNotFoundError as exc:
                raise RuntimeError('esbuild is required for the site export; rebuild the Docker builder') from exc
            except subprocess.CalledProcessError as exc:
                raise ValueError(f"Cannot minify {rel}: {exc.stderr.decode(errors='replace').strip()}") from exc
            optimized[key] = result.stdout
        smaller = optimized[key]
        if len(smaller) < len(source):
            path.write_bytes(smaller)
            count += 1
    return count

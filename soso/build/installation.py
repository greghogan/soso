"""Restore an interrupted installation without guessing about older, unmarked backups."""

from contextlib import contextmanager
import os, shutil, subprocess, sys
from pathlib import Path


PRODUCTS = ("candidates", "site", "site-export.json")


@contextmanager
def lock(repo, operation=None):
    from .ownership import acquire, release
    acquire(repo, os.getpid(), operation or " ".join(sys.argv[:2]))
    try:
        yield
    finally:
        release(repo, os.getpid())


def recover(root, move=Path.rename):
    stage = root / ".next"
    backup = root / ".previous"
    journal = backup / "installing"
    committed = backup / "committed"
    if committed.exists() and not journal.exists():
        if (
            any(p.is_symlink() for p in (root, backup, stage, committed))
            or stage.exists()
        ):
            raise ValueError("Unexpected committed install state")
        names = tuple(committed.read_text().splitlines())
        if (
            names not in (PRODUCTS, PRODUCTS[1:])
            or any(not (root / n).exists() or (root / n).is_symlink() for n in names)
            or any(p.name not in (*names, "committed") for p in backup.iterdir())
        ):
            raise ValueError("Incomplete committed installation")
        discard_backup(backup)
        return
    if (
        any(p.is_symlink() for p in (root, backup, stage, journal))
        or not journal.is_file()
    ):
        raise ValueError(
            "Expected a marked, interrupted installation. Existing files were left alone."
        )
    items = tuple(journal.read_text().splitlines())
    if items not in (PRODUCTS, PRODUCTS[1:]):
        raise ValueError("Unrecognized install record")
    if any(p.name not in (*items, "installing") for p in backup.iterdir()):
        raise ValueError("Unexpected files in interrupted installation")
    moves = []
    for name in items:
        candidate, live, prior = stage / name, root / name, backup / name
        if any(p.is_symlink() for p in (candidate, live, prior)):
            raise ValueError("Unexpected linked product")
        if not candidate.exists():
            if not live.exists():
                raise ValueError("Incomplete installation. Inspect " + str(backup))
            moves.append((live, candidate))
        elif live.exists() and prior.exists():
            raise ValueError("Ambiguous installation. Inspect " + str(backup))
        if prior.exists():
            moves.append((prior, live))
    stage.mkdir(exist_ok=True)
    for src, dst in moves:
        move(src, dst)
    journal.unlink()
    backup.rmdir()


def discard_backup(previous):
    # Keep the commit record until old products have actually been removed.
    for p in previous.iterdir():
        if p.name != "committed":
            if p.is_dir() and not p.is_symlink():
                shutil.rmtree(p)
            else:
                p.unlink()
    (previous / "committed").unlink()
    previous.rmdir()


def install(root, products=PRODUCTS, move=Path.rename):
    stage = root / ".next"
    previous = root / ".previous"
    if (
        products not in (PRODUCTS, PRODUCTS[1:])
        or root.is_symlink()
        or stage.is_symlink()
    ):
        raise ValueError("Unsafe install request")
    if any(
        (root / n).is_symlink() or (stage / n).is_symlink() or not (stage / n).exists()
        for n in products
    ):
        raise ValueError("Missing or linked installation product")
    if {p.name for p in stage.iterdir()} != set(products):
        raise ValueError("Unexpected files in installation stage")
    limit = int(os.environ.get("SOSO_PRODUCT_CACHE_MIB", "512"))
    if limit < 0:
        raise ValueError("Invalid product cache budget")
    previous.mkdir()
    marker = previous / "installing"
    marker.write_text("".join(n + "\n" for n in products))
    try:
        for name in products:
            if (root / name).exists():
                move(root / name, previous / name)
            move(stage / name, root / name)
        stage.rmdir()
        marker.replace(previous / "committed")
    except BaseException:
        try:
            recover(root, move)
        except Exception as exc:
            raise RuntimeError(
                f"Could not finish rollback. Inspect {previous} and {stage}"
            ) from exc
        raise
    if products == PRODUCTS:
        from .cache import remember

        try:
            remember(
                previous / "candidates",
                root / "candidates",
                root / ".product-cache",
                limit * 2**20,
            )
        except (ValueError, TypeError, KeyError, OSError) as exc:
            print(f"Could not retain superseded products: {exc}", file=sys.stderr)
    discard_backup(previous)


def install_site(root):
    install(root, PRODUCTS[1:])


def move_product(source, destination):
    subprocess.run(["mv", "--", source, destination], check=True)


if __name__ == "__main__":
    try:
        install(Path(sys.argv[1]), move=move_product)
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)
    except (RuntimeError, OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        sys.exit(2)

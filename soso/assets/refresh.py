"""Refresh a verified local release, retaining the site until the replacement passes."""

import shutil
from soso.build.files import copy
from .library_site import install
from ..build.installation import install_site, lock
from ..site.verify import check_export, links


def refresh(repo, public):
    build = repo / "build"
    root = build / "public" if public else build
    with lock(repo):
        if build.is_symlink() or root.is_symlink() or (root / ".previous").exists():
            raise ValueError(
                "Unsafe or interrupted build. Check recovery before refreshing."
            )
        if public and root.exists() and not (root / ".library-preview").is_file():
            raise ValueError("Unrecognized public preview folder")
        check_export(build)
        root.mkdir(exist_ok=True)
        if public:
            (root / ".library-preview").touch()
        stage = root / ".next"
        stage.mkdir()
        try:
            shutil.copytree(build / "site", stage / "site", copy_function=copy)
            copy(build / "site-export.json", stage / "site-export.json")
            install(repo, stage, public)
            check_export(stage)
            links(stage / "site")
        except BaseException:
            shutil.rmtree(stage)
            raise
        install_site(root)
    print(root / "site/assets/index.html")

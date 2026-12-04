from functools import lru_cache
from pathlib import Path
from string import Template


@lru_cache(maxsize=None)
def template(name):
    return Template((Path(__file__).parent / "templates" / name).read_text())

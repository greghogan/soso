"""Render one edition from the registry without setting process environment."""

import argparse
from .render import SHARED, renderer
from soso.site.event_registry import load


def main():
    parser = argparse.ArgumentParser(prog="python -m soso.guides")
    parser.add_argument("command", choices=["render"])
    parser.add_argument("slug")
    parser.add_argument("year", type=int)
    args, flags = parser.parse_known_args()
    root = SHARED.parent
    for event in load(root):
        if (event["slug"], int(event["year"])) == (args.slug, args.year):
            return renderer(root / event["path"]).main(flags)
    parser.error("Unknown edition")


if __name__ == "__main__":
    main()

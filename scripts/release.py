"""Select a CLI release tag from the repository's Git tags."""

import argparse
import re
import sys
from collections.abc import Iterable

NUMBER = r"(?:0|[1-9][0-9]*)"
STABLE = re.compile(rf"v({NUMBER})\.({NUMBER})\.({NUMBER})")
BETA = re.compile(rf"{STABLE.pattern}-beta\.([1-9][0-9]*)")
BUMPS = ("major", "minor", "patch")


def plan_release(
    tags: Iterable[str], channel: str, bump: str, promote: str = ""
) -> tuple[str, str]:
    """Return the last stable tag and the tag to publish."""
    tags = set(tags)
    versions = [
        tuple(map(int, match.groups()))
        for tag in tags
        if (match := STABLE.fullmatch(tag))
    ]
    if not versions:
        raise ValueError("No stable vX.Y.Z tag found")

    latest = max(versions)
    previous = "v" + ".".join(map(str, latest))
    index = BUMPS.index(bump)
    version = [*latest[:index], latest[index] + 1] + [0] * (2 - index)
    target = "v" + ".".join(map(str, version))
    betas = {
        tag: tuple(map(int, match.groups()))
        for tag in tags
        if (match := BETA.fullmatch(tag))
    }

    if promote and (
        channel != "stable"
        or promote not in betas
        or betas[promote][:3] != tuple(version)
    ):
        raise ValueError(
            f"Promotion requires an existing {target}-beta.N tag and stable channel"
        )

    if channel == "beta":
        last = max(betas.values(), default=(0, 0, 0, 0))
        if last[:3] > tuple(version):
            raise ValueError("The selected bump would downgrade the beta channel")
        number = last[3] + 1 if last[:3] == tuple(version) else 1
        target += f"-beta.{number}"
    return previous, target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("channel", choices=["stable", "beta"])
    parser.add_argument("bump", choices=BUMPS)
    parser.add_argument("--promote", default="")
    args = parser.parse_args()
    try:
        previous, tag = plan_release(
            sys.stdin.read().splitlines(), args.channel, args.bump, args.promote
        )
    except ValueError as exc:
        parser.error(str(exc))

    print(f"previous={previous}")
    print(f"tag={tag}")
    print(f"version={tag[1:]}")


if __name__ == "__main__":
    main()

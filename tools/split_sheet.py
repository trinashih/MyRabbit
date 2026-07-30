"""Reserved CLI for a future, explicit sprite-sheet splitting milestone."""

from __future__ import annotations

import argparse


def main() -> None:
    """Explain why sheet splitting is not part of milestone 1."""
    argparse.ArgumentParser(description=__doc__).parse_args()
    raise SystemExit(
        "Automatic asset splitting is planned for a future milestone and is not "
        "implemented yet."
    )


if __name__ == "__main__":
    main()

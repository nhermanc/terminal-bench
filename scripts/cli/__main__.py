"""Allow running scripts.cli as a module."""

from scripts.cli.create_task import main

if __name__ == "__main__":
    raise SystemExit(main())

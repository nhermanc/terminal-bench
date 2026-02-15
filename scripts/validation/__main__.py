"""Allow running scripts.validation as a module."""

from scripts.validation.validate_task import main

if __name__ == "__main__":
    raise SystemExit(main())

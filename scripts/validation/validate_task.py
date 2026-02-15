#!/usr/bin/env python3
"""Validator for Terminal-Bench task structure.

This module validates that a task directory contains all required files
and that they conform to the Harbor task format specification.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import tomli


@dataclass
class ValidationResult:
    """Result of validating a task."""

    task_path: Path
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        """Return True if no errors were found."""
        return len(self.errors) == 0

    def add_error(self, message: str) -> None:
        """Add an error message."""
        self.errors.append(message)

    def add_warning(self, message: str) -> None:
        """Add a warning message."""
        self.warnings.append(message)


# Required files in a task directory
REQUIRED_FILES = [
    "task.toml",
    "instruction.md",
    "environment/Dockerfile",
    "solution/solve.sh",
    "tests/test.sh",
    "tests/test_outputs.py",
]

# Required fields in task.toml
REQUIRED_TOML_FIELDS = {
    "version": str,
    "metadata.author_name": str,
    "metadata.difficulty": str,
    "metadata.category": str,
    "verifier.timeout_sec": (int, float),
    "agent.timeout_sec": (int, float),
    "environment.build_timeout_sec": (int, float),
}

VALID_DIFFICULTIES = ["easy", "medium", "hard", "expert"]


def get_nested_value(data: dict, key_path: str) -> tuple[bool, object]:
    """Get a nested value from a dict using dot notation.

    Args:
        data: Dictionary to search
        key_path: Dot-separated path (e.g., "metadata.author_name")

    Returns:
        Tuple of (found, value)
    """
    keys = key_path.split(".")
    current = data
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return False, None
        current = current[key]
    return True, current


def validate_task_toml(task_path: Path, result: ValidationResult) -> dict | None:
    """Validate task.toml file.

    Args:
        task_path: Path to task directory
        result: ValidationResult to add errors to

    Returns:
        Parsed TOML data if valid, None otherwise
    """
    toml_path = task_path / "task.toml"

    if not toml_path.exists():
        result.add_error(f"Missing required file: task.toml")
        return None

    try:
        with open(toml_path, "rb") as f:
            data = tomli.load(f)
    except tomli.TOMLDecodeError as e:
        result.add_error(f"Invalid TOML in task.toml: {e}")
        return None

    # Check required fields
    for field_path, expected_type in REQUIRED_TOML_FIELDS.items():
        found, value = get_nested_value(data, field_path)
        if not found:
            result.add_error(
                f"Missing required field in task.toml: {field_path}. "
                f"Add this field to your task.toml file."
            )
        elif not isinstance(value, expected_type):
            result.add_error(
                f"Invalid type for {field_path} in task.toml: "
                f"expected {expected_type.__name__}, got {type(value).__name__}"
            )

    # Validate difficulty value
    found, difficulty = get_nested_value(data, "metadata.difficulty")
    if found and difficulty not in VALID_DIFFICULTIES:
        result.add_error(
            f"Invalid difficulty '{difficulty}' in task.toml. "
            f"Valid options: {', '.join(VALID_DIFFICULTIES)}"
        )

    return data


def validate_dockerfile(task_path: Path, result: ValidationResult) -> None:
    """Validate environment/Dockerfile.

    Args:
        task_path: Path to task directory
        result: ValidationResult to add errors to
    """
    dockerfile_path = task_path / "environment" / "Dockerfile"

    if not dockerfile_path.exists():
        result.add_error("Missing required file: environment/Dockerfile")
        return

    content = dockerfile_path.read_text()

    # Check for FROM instruction
    if not re.search(r"^\s*FROM\s+", content, re.MULTILINE | re.IGNORECASE):
        result.add_error(
            "Dockerfile must have a FROM instruction. "
            "Add a base image like: FROM python:3.12-slim-bookworm"
        )

    # Warn about :latest tags
    if re.search(r"FROM\s+\S+:latest", content, re.IGNORECASE):
        result.add_warning(
            "Dockerfile uses :latest tag. Consider using a specific version tag "
            "for reproducibility (e.g., python:3.12-slim-bookworm instead of python:latest)"
        )


def validate_solve_sh(task_path: Path, result: ValidationResult) -> None:
    """Validate solution/solve.sh.

    Args:
        task_path: Path to task directory
        result: ValidationResult to add errors to
    """
    solve_path = task_path / "solution" / "solve.sh"

    if not solve_path.exists():
        result.add_error("Missing required file: solution/solve.sh")
        return

    content = solve_path.read_text()

    # Check for shebang
    if not content.startswith("#!/"):
        result.add_error(
            "solve.sh must start with a shebang (e.g., #!/bin/bash). "
            "Add '#!/bin/bash' as the first line."
        )

    # Check for set -e (recommended)
    if "set -e" not in content:
        result.add_warning(
            "solve.sh does not have 'set -e'. Consider adding it to exit on errors."
        )


def validate_test_sh(task_path: Path, result: ValidationResult) -> None:
    """Validate tests/test.sh.

    Args:
        task_path: Path to task directory
        result: ValidationResult to add errors to
    """
    test_sh_path = task_path / "tests" / "test.sh"

    if not test_sh_path.exists():
        result.add_error("Missing required file: tests/test.sh")
        return

    content = test_sh_path.read_text()

    # Check for shebang
    if not content.startswith("#!/"):
        result.add_error(
            "test.sh must start with a shebang (e.g., #!/bin/bash). "
            "Add '#!/bin/bash' as the first line."
        )

    # Check that it writes to reward.txt
    if "/logs/verifier/reward.txt" not in content:
        result.add_error(
            "test.sh must write to /logs/verifier/reward.txt. "
            "Add: echo 1 > /logs/verifier/reward.txt (for pass) or "
            "echo 0 > /logs/verifier/reward.txt (for fail)"
        )


def validate_test_outputs_py(task_path: Path, result: ValidationResult) -> None:
    """Validate tests/test_outputs.py.

    Args:
        task_path: Path to task directory
        result: ValidationResult to add errors to
    """
    test_py_path = task_path / "tests" / "test_outputs.py"

    if not test_py_path.exists():
        result.add_error("Missing required file: tests/test_outputs.py")
        return

    content = test_py_path.read_text()

    # Check for at least one test function
    if not re.search(r"def\s+test_", content):
        result.add_error(
            "tests/test_outputs.py must have at least one test function "
            "(function name starting with 'test_'). "
            "Add a function like: def test_task_completion():"
        )


def validate_instruction_md(task_path: Path, result: ValidationResult) -> None:
    """Validate instruction.md.

    Args:
        task_path: Path to task directory
        result: ValidationResult to add errors to
    """
    instruction_path = task_path / "instruction.md"

    if not instruction_path.exists():
        result.add_error("Missing required file: instruction.md")
        return

    content = instruction_path.read_text()

    # Check minimum content length
    if len(content.strip()) < 50:
        result.add_warning(
            "instruction.md seems too short. "
            "Add a clear description of the task for the AI agent."
        )

    # Check for TODO placeholders
    if "TODO" in content or "[Describe" in content:
        result.add_warning(
            "instruction.md contains placeholder text (TODO or [Describe...]). "
            "Replace with actual task instructions."
        )


def validate_task(task_path: Path) -> ValidationResult:
    """Validate a complete task directory.

    Args:
        task_path: Path to the task directory

    Returns:
        ValidationResult with all errors and warnings
    """
    result = ValidationResult(task_path=task_path)

    if not task_path.exists():
        result.add_error(f"Task directory does not exist: {task_path}")
        return result

    if not task_path.is_dir():
        result.add_error(f"Path is not a directory: {task_path}")
        return result

    # Check for required directories
    for subdir in ["environment", "solution", "tests"]:
        if not (task_path / subdir).is_dir():
            result.add_error(f"Missing required directory: {subdir}/")

    # Validate each file type
    validate_task_toml(task_path, result)
    validate_instruction_md(task_path, result)
    validate_dockerfile(task_path, result)
    validate_solve_sh(task_path, result)
    validate_test_sh(task_path, result)
    validate_test_outputs_py(task_path, result)

    return result


def main(argv: list[str] | None = None) -> int:
    """Main entry point for the validator CLI.

    Args:
        argv: Command line arguments (defaults to sys.argv[1:])

    Returns:
        Exit code (0 for valid, 1 for invalid, 2 for usage error)
    """
    parser = argparse.ArgumentParser(
        prog="validate_task",
        description="Validate a Terminal-Bench task directory structure.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s ./tasks/hello-world
  %(prog)s ./tasks/2026-01-09-user-my-task --strict
        """,
    )

    parser.add_argument(
        "task_path",
        type=Path,
        help="Path to the task directory to validate",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings as errors",
    )
    parser.add_argument(
        "--quiet",
        "-q",
        action="store_true",
        help="Only output errors, not warnings",
    )

    args = parser.parse_args(argv)

    result = validate_task(args.task_path)

    # Print results
    if result.errors:
        print(f"ERRORS ({len(result.errors)}):", file=sys.stderr)
        for error in result.errors:
            print(f"  ✗ {error}", file=sys.stderr)

    if result.warnings and not args.quiet:
        print(f"\nWARNINGS ({len(result.warnings)}):")
        for warning in result.warnings:
            print(f"  ⚠ {warning}")

    # Determine exit status
    if result.errors:
        print(f"\n✗ Task validation FAILED with {len(result.errors)} error(s)")
        return 1

    if args.strict and result.warnings:
        print(f"\n✗ Task validation FAILED with {len(result.warnings)} warning(s) (strict mode)")
        return 1

    print(f"\n✓ Task validation PASSED: {args.task_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

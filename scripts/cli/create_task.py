#!/usr/bin/env python3
"""CLI tool for scaffolding new Terminal-Bench tasks.

This module provides a command-line interface for creating new task directories
with all required Harbor files in the correct structure.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import NamedTuple

# Task categories supported by Terminal-Bench
VALID_CATEGORIES = [
    "software_engineering",
    "data_science",
    "devops",
    "security",
    "debugging",
    "refactoring",
    "testing",
    "documentation",
    "other",
]

# Difficulty levels
VALID_DIFFICULTIES = ["easy", "medium", "hard", "expert"]


class TaskConfig(NamedTuple):
    """Configuration for a new task."""

    name: str
    category: str
    difficulty: str
    author: str
    author_email: str
    description: str


def get_task_toml_template(config: TaskConfig) -> str:
    """Generate task.toml content from config.

    Args:
        config: Task configuration

    Returns:
        String content for task.toml
    """
    # Default time estimates based on difficulty
    time_estimates = {
        "easy": (15.0, 60.0),
        "medium": (30.0, 120.0),
        "hard": (60.0, 240.0),
        "expert": (120.0, 480.0),
    }
    expert_time, junior_time = time_estimates.get(config.difficulty, (30.0, 120.0))

    return f'''version = "1.0"

[metadata]
author_name = "{config.author}"
author_email = "{config.author_email}"
difficulty = "{config.difficulty}"
category = "{config.category}"
tags = []
expert_time_estimate_min = {expert_time}
junior_time_estimate_min = {junior_time}

[verifier]
timeout_sec = 300.0

[agent]
timeout_sec = 600.0

[environment]
build_timeout_sec = 300.0
cpus = 1
memory = "2G"
storage = "10G"
'''


def get_instruction_template(config: TaskConfig) -> str:
    """Generate instruction.md content from config.

    Args:
        config: Task configuration

    Returns:
        String content for instruction.md
    """
    return f"""# {config.name.replace("-", " ").title()}

{config.description}

## Requirements

1. [Describe the first requirement]
2. [Describe the second requirement]
3. [Add more requirements as needed]

## Expected Output

[Describe what the successful completion looks like]

## Constraints

- [List any constraints or limitations]
- [E.g., time limits, resource limits, specific tools to use]

## Hints

- [Optional hints for the agent]
"""


def get_dockerfile_template() -> str:
    """Generate Dockerfile content.

    Returns:
        String content for Dockerfile
    """
    return """FROM python:3.12-slim-bookworm

# Install common utilities
RUN apt-get update && apt-get install -y --no-install-recommends \\
    curl \\
    git \\
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy task files (if any additional files needed)
# COPY . /app/

# Default command
CMD ["/bin/bash"]
"""


def get_solve_sh_template(config: TaskConfig) -> str:
    """Generate solve.sh content from config.

    Args:
        config: Task configuration

    Returns:
        String content for solve.sh
    """
    return f"""#!/bin/bash
set -e

# Oracle solution for: {config.name}
# This script demonstrates the reference solution that passes all tests.

echo "Executing oracle solution for {config.name}..."

# TODO: Implement the reference solution here
# The solution should complete the task described in instruction.md
# and pass all tests in tests/test_outputs.py

# Example:
# echo "Hello, World!" > /app/output.txt

echo "Oracle solution complete."
"""


def get_test_sh_template() -> str:
    """Generate test.sh content.

    Returns:
        String content for test.sh
    """
    return """#!/bin/bash
set -e

# Install curl if not present
if ! command -v curl &> /dev/null; then
    apt-get update && apt-get install -y curl
fi

# Install uv
curl -LsSf https://astral.sh/uv/0.9.5/install.sh | sh
source $HOME/.local/bin/env

# Run pytest with CTRF output
uvx \\
  -p 3.12 \\
  -w pytest==8.4.1 \\
  -w pytest-json-ctrf==0.3.5 \\
  pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA

# Write reward based on test result
if [ $? -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
"""


def get_test_outputs_template(config: TaskConfig) -> str:
    """Generate test_outputs.py content from config.

    Args:
        config: Task configuration

    Returns:
        String content for test_outputs.py
    """
    return f'''"""Tests for {config.name} task.

These tests verify that the task has been completed correctly.
"""

from pathlib import Path


def test_task_completion():
    """Test that the task was completed successfully.

    TODO: Replace this with actual assertions for your task.
    """
    # Example: Check that an expected output file exists
    # output_path = Path("/app/output.txt")
    # assert output_path.exists(), "Output file was not created"

    # Example: Check file contents
    # content = output_path.read_text()
    # assert "expected content" in content, "Output does not contain expected content"

    # Placeholder assertion - replace with actual tests
    assert True, "TODO: Implement actual task verification tests"


def test_requirements_met():
    """Test that all requirements from instruction.md are met.

    TODO: Add assertions for each requirement in your task.
    """
    # Add specific assertions for each requirement
    pass
'''


def create_task_directory(
    base_path: Path,
    config: TaskConfig,
) -> Path:
    """Create a new task directory with all required files.

    Args:
        base_path: Base path for tasks directory
        config: Task configuration

    Returns:
        Path to created task directory
    """
    # Generate directory name with date and author
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    dir_name = f"{today}-{config.author}-{config.name}"
    task_dir = base_path / dir_name

    # Create directory structure
    task_dir.mkdir(parents=True, exist_ok=False)
    (task_dir / "environment").mkdir()
    (task_dir / "solution").mkdir()
    (task_dir / "tests").mkdir()

    # Write all required files
    (task_dir / "task.toml").write_text(get_task_toml_template(config))
    (task_dir / "instruction.md").write_text(get_instruction_template(config))
    (task_dir / "environment" / "Dockerfile").write_text(get_dockerfile_template())

    solve_sh = task_dir / "solution" / "solve.sh"
    solve_sh.write_text(get_solve_sh_template(config))
    solve_sh.chmod(0o755)

    test_sh = task_dir / "tests" / "test.sh"
    test_sh.write_text(get_test_sh_template())
    test_sh.chmod(0o755)

    (task_dir / "tests" / "test_outputs.py").write_text(get_test_outputs_template(config))

    return task_dir


def main(argv: list[str] | None = None) -> int:
    """Main entry point for the CLI.

    Args:
        argv: Command line arguments (defaults to sys.argv[1:])

    Returns:
        Exit code (0 for success, non-zero for error)
    """
    parser = argparse.ArgumentParser(
        prog="create_task",
        description="Create a new Terminal-Bench task with all required files.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --name my-task --category software_engineering --difficulty medium --author yourname
  %(prog)s -n debug-issue -c debugging -d hard -a johndoe -e john@example.com
        """,
    )

    parser.add_argument(
        "-n",
        "--name",
        required=True,
        help="Task name (kebab-case, e.g., 'fix-memory-leak')",
    )
    parser.add_argument(
        "-c",
        "--category",
        required=True,
        choices=VALID_CATEGORIES,
        help=f"Task category. Valid options: {', '.join(VALID_CATEGORIES)}",
    )
    parser.add_argument(
        "-d",
        "--difficulty",
        required=True,
        choices=VALID_DIFFICULTIES,
        help=f"Task difficulty. Valid options: {', '.join(VALID_DIFFICULTIES)}",
    )
    parser.add_argument(
        "-a",
        "--author",
        required=True,
        help="Author username (no spaces)",
    )
    parser.add_argument(
        "-e",
        "--author-email",
        default="",
        help="Author email address (optional)",
    )
    parser.add_argument(
        "--description",
        default="TODO: Add task description",
        help="Brief task description",
    )
    parser.add_argument(
        "--tasks-dir",
        type=Path,
        default=None,
        help="Path to tasks directory (default: ./tasks)",
    )

    args = parser.parse_args(argv)

    # Validate task name (kebab-case)
    if not args.name.replace("-", "").isalnum():
        print(
            f"Error: Task name '{args.name}' must be kebab-case "
            "(lowercase letters, numbers, and hyphens only)",
            file=sys.stderr,
        )
        return 1

    # Validate author (no spaces)
    if " " in args.author:
        print(
            f"Error: Author '{args.author}' must not contain spaces",
            file=sys.stderr,
        )
        return 1

    # Determine tasks directory
    if args.tasks_dir:
        tasks_dir = args.tasks_dir
    else:
        # Find project root by looking for pyproject.toml
        current = Path.cwd()
        while current != current.parent:
            if (current / "pyproject.toml").exists():
                tasks_dir = current / "tasks"
                break
            current = current.parent
        else:
            tasks_dir = Path.cwd() / "tasks"

    if not tasks_dir.exists():
        print(f"Error: Tasks directory '{tasks_dir}' does not exist", file=sys.stderr)
        return 1

    config = TaskConfig(
        name=args.name,
        category=args.category,
        difficulty=args.difficulty,
        author=args.author,
        author_email=args.author_email,
        description=args.description,
    )

    try:
        task_path = create_task_directory(tasks_dir, config)
        print(f"Created task directory: {task_path}")
        print("\nFiles created:")
        for f in sorted(task_path.rglob("*")):
            if f.is_file():
                print(f"  - {f.relative_to(task_path)}")
        print(f"\nNext steps:")
        print(f"  1. Edit {task_path / 'instruction.md'} with your task description")
        print(f"  2. Update {task_path / 'environment' / 'Dockerfile'} with dependencies")
        print(f"  3. Implement {task_path / 'solution' / 'solve.sh'} with reference solution")
        print(f"  4. Write tests in {task_path / 'tests' / 'test_outputs.py'}")
        print(f"  5. Validate: uv run python -m scripts.validation.validate_task {task_path}")
        return 0
    except FileExistsError:
        print(f"Error: Task directory already exists for this date/author/name", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error creating task: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

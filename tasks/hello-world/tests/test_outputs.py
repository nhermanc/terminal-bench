"""Tests for hello-world task.

These tests verify that the hello.txt file was created with the correct content.
"""

from pathlib import Path


EXPECTED_CONTENT = """Hello, Terminal-Bench!
This is a test file created by the AI agent.
The quick brown fox jumps over the lazy dog."""


def test_file_exists():
    """Test that hello.txt file exists at the correct location."""
    hello_path = Path("/app/hello.txt")
    assert hello_path.exists(), (
        f"File /app/hello.txt does not exist. "
        f"Create the file at exactly this path."
    )


def test_file_is_regular_file():
    """Test that hello.txt is a regular file, not a directory or symlink."""
    hello_path = Path("/app/hello.txt")
    assert hello_path.is_file(), (
        f"/app/hello.txt exists but is not a regular file. "
        f"It should be a plain text file."
    )


def test_file_content_exact():
    """Test that hello.txt contains exactly the expected content."""
    hello_path = Path("/app/hello.txt")
    actual_content = hello_path.read_text()

    assert actual_content == EXPECTED_CONTENT, (
        f"File content does not match expected content.\n"
        f"Expected:\n{repr(EXPECTED_CONTENT)}\n"
        f"Got:\n{repr(actual_content)}"
    )


def test_file_line_count():
    """Test that hello.txt has exactly 3 lines."""
    hello_path = Path("/app/hello.txt")
    content = hello_path.read_text()
    lines = content.split('\n')

    assert len(lines) == 3, (
        f"File should have exactly 3 lines, but has {len(lines)} lines. "
        f"Check for extra newlines or missing content."
    )


def test_first_line():
    """Test that the first line is correct."""
    hello_path = Path("/app/hello.txt")
    content = hello_path.read_text()
    lines = content.split('\n')

    expected_first = "Hello, Terminal-Bench!"
    assert lines[0] == expected_first, (
        f"First line is incorrect.\n"
        f"Expected: {repr(expected_first)}\n"
        f"Got: {repr(lines[0])}"
    )


def test_no_trailing_newline():
    """Test that there is no trailing newline after the last line."""
    hello_path = Path("/app/hello.txt")
    content = hello_path.read_text()

    assert not content.endswith('\n'), (
        "File should not end with a trailing newline. "
        "Use printf instead of echo to avoid adding a trailing newline."
    )
